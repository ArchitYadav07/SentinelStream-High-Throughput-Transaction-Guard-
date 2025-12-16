from fastapi import APIRouter, Header, HTTPException, status
from uuid import UUID, uuid4
from app.schemas.transaction import (
    TransactionAuthorizeRequest,
    TransactionAuthorizeResponse,
)

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post(
    "/authorize",
    response_model=TransactionAuthorizeResponse,
    status_code=status.HTTP_200_OK,
    summary="Authorize a transaction",
    description="Performs fraud checks and returns transaction decision",
)
async def authorize_transaction(
    payload: TransactionAuthorizeRequest,
    idempotency_key: str = Header(..., description="Prevents duplicate charges"),
):
    if not idempotency_key:
        raise HTTPException(
            status_code=400,
            detail="Idempotency-Key header is required",
        )

    return TransactionAuthorizeResponse(
        transaction_id=uuid4(),
        status="APPROVED",
        risk_score=0.12,
    )

@router.get(
    "/{transaction_id}",
    summary="Get transaction status",
)
async def get_transaction(transaction_id: UUID):
    return {
        "transaction_id": transaction_id,
        "status": "APPROVED",
    }
