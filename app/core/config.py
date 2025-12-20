from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Event Management Platform"
    # CHANGED: Now using SQLite
    DATABASE_URL: str = "sqlite+aiosqlite:///./event.db"
    SECRET_KEY: str = "change_this_to_a_secure_key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"

settings = Settings()