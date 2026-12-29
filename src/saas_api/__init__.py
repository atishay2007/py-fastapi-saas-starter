"""Production-ready multi-tenant SaaS API on FastAPI."""

from saas_api.config import Settings
from saas_api.main import create_app

__all__ = ["Settings", "create_app"]
