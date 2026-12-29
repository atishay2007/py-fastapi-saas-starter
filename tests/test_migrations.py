"""Verify Alembic migrations upgrade cleanly from scratch on SQLite or Postgres."""

from __future__ import annotations

import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from saas_api.db import build_engine


def test_alembic_upgrade_head(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    db_url = os.getenv("TEST_DATABASE_URL") or f"sqlite:///{tmp_path / 'alembic_test.db'}"
    monkeypatch.setenv("SAAS_DATABASE_URL", db_url)

    repo_root = Path(__file__).resolve().parent.parent
    cfg = Config(str(repo_root / "alembic.ini"))
    cfg.set_main_option("script_location", str(repo_root / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(cfg, "head")

    engine = build_engine(db_url)
    tables = set(inspect(engine).get_table_names())
    assert {"tenants", "users", "projects", "audit_logs"}.issubset(tables)
