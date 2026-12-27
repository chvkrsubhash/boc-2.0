from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./boc.db"
    secret_key: str = "development-only-change-this"
    access_token_minutes: int = 60
    frontend_origin: str = "http://localhost:3000"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
if settings.app_env != "development" and settings.secret_key == "development-only-change-this":
    raise RuntimeError("Set SECRET_KEY before deployment.")
