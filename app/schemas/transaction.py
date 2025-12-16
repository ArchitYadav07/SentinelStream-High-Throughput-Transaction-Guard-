from pydantic import BaseModel, Field
from uuid import UUID
from enum import Enum

class TransactionStatus(str, Enum):
    approved = "APPROVED"
    declined = "DECLINED"
    pending = "PENDING"

class TransactionAuthorizeRequest(BaseModel):
    user_id: UUID
    amount: float = Field(gt=0)
    currency: str = Field(
    json_schema_extra={"example": "USD"})
    merchant_id: str
    location: str

class TransactionAuthorizeResponse(BaseModel):
    transaction_id: UUID
    status: TransactionStatus
    risk_score: float = Field(ge=0.0, le=1.0)
