from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "LoanWise Document MCP"
    ENVIRONMENT: str = "development"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DB_HOST: str
    DB_PORT: int = 5432
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "ap-southeast-2"
    S3_BUCKET_NAME: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


# BaseSettings loads these required values from the environment or .env file.
settings = Settings()  # pyright: ignore[reportCallIssue]
