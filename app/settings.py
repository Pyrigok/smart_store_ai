from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    OPENAI_API_KEY: str
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str = ""
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SENTRY_DSN: str = ""
    OTEL_SERVICE_NAME: str = "smart-store-ai"
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4317"

    @property
    def sqlalchemy_postgres_url(self) -> str:
        password = (
            f":{self.POSTGRES_PASSWORD}"
            if self.POSTGRES_PASSWORD
            else ""
        )

        return (
            f"postgresql+psycopg://"
            f"{self.POSTGRES_USER}"
            f"{password}@"
            f"{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

    @property
    def postgres_url(self) -> str:
        password = (
            f":{self.POSTGRES_PASSWORD}"
            if self.POSTGRES_PASSWORD
            else ""
        )

        return (
            f"postgresql://"
            f"{self.POSTGRES_USER}"
            f"{password}@"
            f"{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

settings = Settings()
