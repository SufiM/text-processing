from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Text Processing Service"
    secret_key: str = "CHANGE_ME_IN_PRODUCTION_SUPER_SECRET"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    database_url: str = "sqlite+aiosqlite:///./jobs.db"

    demo_username: str = "test"
    demo_password: str = "test"

    worker_concurrency: int = 4
    queue_max_size: int = 1000

    log_level: str = "INFO"


settings = Settings()
