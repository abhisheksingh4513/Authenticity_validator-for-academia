from pydantic_settings import BaseSettings
from pydantic import AnyUrl, ConfigDict
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
from functools import lru_cache
from typing import Optional

class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"  # Ignore extra environment variables
    )
    
    ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str  # Accepts either async form (postgresql+asyncpg://) or plain postgresql:// and will be normalized

    # AWS S3 Configuration
    AWS_REGION: Optional[str] = None
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    S3_ENDPOINT: Optional[str] = None  # if using AWS leave empty
    S3_BUCKET_NAME: str = "auth-validator-certificates"

    PERSIST_FILES: bool = False

    JWT_SECRET: str = "change-me"  # placeholder

    OCR_LANG: str = "eng"

    @property
    def normalized_database_url(self) -> str:
        """Ensure URL uses asyncpg driver when user supplies a plain Postgres URL.
        This lets users paste Neon / RDS URLs without remembering the '+asyncpg' suffix.
        """
        url = self.DATABASE_URL
        needs_async = url.startswith("postgresql://") and "+asyncpg" not in url
        if needs_async:
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        # Remove unsupported asyncpg query params like sslmode, channel_binding
        try:
            parsed = urlparse(url)
            if parsed.query:
                params = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k not in {"sslmode", "channel_binding"}]
                new_query = urlencode(params)
                url = urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, new_query, parsed.fragment))
        except Exception:
            pass
        return url

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
