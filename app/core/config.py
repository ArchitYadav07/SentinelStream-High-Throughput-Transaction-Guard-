# app/core/config.py

from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SentinelStream"
    ENV: str = "development"

settings = Settings()
