# app/main.py

from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import transactions, webhooks, rules , health

app = FastAPI(
    title=settings.APP_NAME,
    description="High-throughput real-time fraud detection engine",
    version="1.0.0"
)


app.include_router(transactions.router)
app.include_router(webhooks.router)
app.include_router(rules.router)
app.include_router(health.router)
