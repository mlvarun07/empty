from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "InternPilot AI"
    SECRET_KEY: str = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET"
    ACCESS_TOKEN_MINUTES: int = 30
    DATABASE_URL: str = "sqlite:///./internpilot.db"
    FRONTEND_ORIGIN: str = "http://localhost:5173"
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_MB: int = 5
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
