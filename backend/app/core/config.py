import re

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "resq"
    app_env: str = "development"
    log_level: str = "info"

    database_url: str

    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    cors_origins: str | None = None
    trusted_hosts: str | None = None

    auth_cookie_domain: str | None = None
    auth_cookie_path: str = "/"

    # Voqalize agent configuration
    # Obtain these from the Voqalize MCP server (create_agent_credentials):
    #   https://app.voqalize.com/mcp/ (OAuth sign-in required)
    voqalize_agent_id: str = ""
    voqalize_agent_secret: str = ""
    voqalize_model: str = "gpt-6.1-terra"
    # Publicly reachable WSS URL of the voice WebSocket route.
    # Set only after deploying behind TLS. Example:
    #   VOQALIZE_BRAIN_URL=wss://api.resq.example.com/api/v1/voice/voice
    voqalize_brain_url: str = ""

    # Model provider (server-side only — never in frontend)
    # Required by RESQBrain (OpenAIBrain) for model inference.
    openai_api_key: str = ""

    @property
    def auth_cookie_secure(self) -> bool:
        return self.app_env.strip().lower() in {"prod", "production"}

    @field_validator("auth_cookie_path")
    @classmethod
    def validate_auth_cookie_path(cls, value: str) -> str:
        if not value.startswith("/"):
            raise ValueError("AUTH_COOKIE_PATH must start with '/'")
        return value

    @field_validator("auth_cookie_domain", mode="before")
    @classmethod
    def normalize_auth_cookie_domain(cls, value: object) -> str | None:
        if value is None or not str(value).strip():
            return None
        domain = str(value).strip()
        valid_domain = re.fullmatch(
            r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?|"
            r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?)",
            domain,
        )
        if not valid_domain or ".." in domain:
            raise ValueError("AUTH_COOKIE_DOMAIN must be a hostname without a path")
        return domain


def escape_alembic_config_value(value: str) -> str:
    """Escape ConfigParser interpolation markers before Alembic stores a URL."""
    return value.replace("%", "%%")


settings = Settings()
