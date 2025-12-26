from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from typing import List, Optional

# ==========================
#    TRANSACTION SCHEMAS
# ==========================

class TransactionCreateModel(BaseModel):
    amount: float
    status: Optional[str] = "pending"

    model_config = ConfigDict(from_attributes=True)

class TransactionModel(BaseModel):
    txn_id: str
    user_id: int
    amount: float
    status: str
    fraud_score: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# ==========================
#       USER SCHEMAS
# ==========================

class UserCreateModel(BaseModel):
    username: str
    email: EmailStr 
    password: str 

    model_config = ConfigDict(from_attributes=True)

class UserModel(BaseModel):
    id: int
    username: str
    email: EmailStr
    # FIX: Renamed from 'notes' to 'transactions' to match your database relationship
    # and changed type to List[TransactionModel]
    transactions: List[TransactionModel] = [] 

    model_config = ConfigDict(from_attributes=True)