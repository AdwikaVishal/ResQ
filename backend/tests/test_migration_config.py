from alembic.config import Config

from app.core.config import escape_alembic_config_value


def test_alembic_config_preserves_percent_encoded_database_password():
    url = "postgresql+psycopg://resq:p%40ss%25word@db.example/resq"
    config = Config()
    config.set_main_option("sqlalchemy.url", escape_alembic_config_value(url))

    assert config.get_main_option("sqlalchemy.url") == url


def test_alembic_url_uses_psycopg3_driver():
    url = "postgresql+psycopg://user:pass@db.example/resq"
    config = Config()
    config.set_main_option("sqlalchemy.url", escape_alembic_config_value(url))

    assert config.get_main_option("sqlalchemy.url").startswith("postgresql+psycopg://")
