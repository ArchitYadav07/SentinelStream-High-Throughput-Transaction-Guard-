from fastapi import APIRouter

router = APIRouter(prefix="/rules", tags=["Rules"])

@router.get(
    "",
    summary="Fetch fraud rules",
)
async def get_rules():
    return [
        {
            "rule_id": 1,
            "condition": "amount > 5000 AND location != home",
            "action": "FLAG",
        }
    ]
