from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENAI_API_KEY: str

    class Config:
        env_file = ".env"

    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str = ""
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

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
