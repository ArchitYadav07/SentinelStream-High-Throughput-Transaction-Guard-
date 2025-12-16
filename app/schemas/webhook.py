from pydantic import BaseModel
from uuid import UUID

class WebhookStatusPayload(BaseModel):
    transaction_id: UUID
    status: str
