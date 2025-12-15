# app/main.py

from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import router

app = FastAPI(
    title=settings.APP_NAME,
    description="High-throughput real-time fraud detection engine",
    version="1.0.0"
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "SentinelStream API Running"}

