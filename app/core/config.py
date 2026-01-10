from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    # 1. Project Info
    PROJECT_NAME: str = "SentinelStream Fraud Guard"
    DEBUG: bool = False
    
    # 2. JWT Security
    SECRET_KEY: str  # Required (will raise error if not in .env)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 3. Redis & Celery
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 4. Email / SMTP
    SMTP_USER: str
    SMTP_PASS: str
    SMTP_HOST: str = "smtp.mailtrap.io"
    SMTP_PORT: int = 2525

    # 5. ML Model Paths
    MODEL_PATH: str = "models/fraud_model.joblib"

    # Pydantic configuration to load the .env file
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

@lru_cache()
def get_settings():
    """Returns a cached instance of settings to save memory."""
    return Settings()

settings = get_settings()

