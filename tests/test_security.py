"""Unit tests for password hashing, JWT creation, and sliding-window rate limiting."""

from __future__ import annotations

import jwt
import pytest

from saas_api.config import Settings
from saas_api.rate_limit import SlidingWindowLimiter
from saas_api.security import create_token, decode_token, hash_password, verify_password


def test_scrypt_password_hash_and_verify() -> None:
    hashed = hash_password("SuperSecret123!")
    assert hashed.startswith("scrypt$")
    assert verify_password("SuperSecret123!", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_jwt_access_and_refresh_type_separation() -> None:
    settings = Settings(jwt_secret_key="test-secret-key-at-least-32-chars-long")
    access = create_token(
        subject="u1",
        tenant_id="t1",
        role="owner",
        token_type="access",
        settings=settings,
        expires_minutes=15,
    )
    claims = decode_token(access, settings, expected_type="access")
    assert claims["sub"] == "u1"
    assert claims["tid"] == "t1"
    with pytest.raises(jwt.InvalidTokenError):
        decode_token(access, settings, expected_type="refresh")


def test_sliding_window_rate_limiter() -> None:
    limiter = SlidingWindowLimiter(max_requests=2, window_seconds=10)
    assert limiter.check("client-1", now=100.0)[0] is True
    assert limiter.check("client-1", now=101.0)[0] is True
    allowed, remaining, retry_after = limiter.check("client-1", now=102.0)
    assert allowed is False
    assert remaining == 0
    assert retry_after >= 1
    # After window expires, requests are allowed again
    assert limiter.check("client-1", now=111.0)[0] is True
