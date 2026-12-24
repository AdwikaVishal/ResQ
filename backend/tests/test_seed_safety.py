import pytest

from app.core.config import settings
from scripts import seed


def test_seed_refuses_production_before_touching_database(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "production")

    with pytest.raises(RuntimeError, match="disabled in production"):
        seed.seed(object())


def test_seed_remains_available_in_development(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "development")

    seed._refuse_production()
