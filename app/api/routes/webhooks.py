from fastapi import APIRouter
from app.schemas.webhook import WebhookStatusPayload

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])

@router.post(
    "/status",
    summary="Receive transaction status updates",
)
async def webhook_status(payload: WebhookStatusPayload):
    return {"message": "Webhook received"}
