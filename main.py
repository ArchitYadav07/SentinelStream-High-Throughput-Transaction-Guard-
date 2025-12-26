from fastapi import FastAPI, HTTPException
from sqlalchemy.ext.asyncio import async_sessionmaker
from app.crud import CRUD
from app.db import engine
from app.schemas import UserModel, UserCreateModel, TransactionModel, TransactionCreateModel
from http import HTTPStatus
from typing import List
from app.models import User, Transaction
import uuid
import random
import json
import redis.asyncio as redis
import orjson

app = FastAPI(
    title="Sentinel-Stream API", 
    description="Real-time transaction management with full Redis Caching.", 
    docs_url="/"
)

# Database & Redis Initialization
session = async_sessionmaker(bind=engine, expire_on_commit=False)
db = CRUD()
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

# ==========================
#       USER ENDPOINTS
# ==========================

@app.post("/users", response_model=UserModel, status_code=HTTPStatus.CREATED)
async def register_user(user_data: UserCreateModel):
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=user_data.password
    )
    user = await db.create_user(session, new_user)
    # FIX: New user added, invalidate the global list
    await redis_client.delete("all_users")
    return user

@app.get("/users", response_model=List[UserModel])
async def get_all_users():
    cache_key = "all_users"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    users = await db.get_all_users(session)
    if users:
        users_data = [UserModel.model_validate(u).model_dump() for u in users]
        await redis_client.setex(cache_key, 60, json.dumps(users_data))
    return users

@app.get("/users/{user_id}", response_model=UserModel)
async def get_user_with_their_transaction(user_id: int):
    cache_key = f"user_profile:{user_id}"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    user = await db.get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await redis_client.setex(cache_key, 600, UserModel.model_validate(user).model_dump_json())
    return user

@app.patch("/users/{user_id}", response_model=UserModel)
async def update_user_info(user_id: int, data: dict):
    updated_user = await db.update_user(session, user_id, data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # FIX: Invalidate both the profile AND the global list
    await redis_client.delete(f"user_profile:{user_id}")
    await redis_client.delete("all_users")
    return updated_user

@app.delete("/users/{user_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_user(user_id: int):
    success = await db.delete_user(session, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    
    # FIX: Clear all related caches
    await redis_client.delete(f"user_profile:{user_id}")
    await redis_client.delete("all_users")
    return None

# ==========================
#     TRANSACTION ENDPOINTS
# ==========================

@app.post("/transactions/{user_id}", response_model=TransactionModel, status_code=HTTPStatus.CREATED, tags=["Transactions"])
async def create_transaction(user_id: int, txn_data: TransactionCreateModel):
    simulated_score = round(random.uniform(0.0, 1.0), 2)
    final_status = "flagged" if simulated_score > 0.8 else txn_data.status

    new_txn = Transaction(
        txn_id=str(uuid.uuid4()), 
        user_id=user_id,
        amount=txn_data.amount,
        status=final_status,
        fraud_score=simulated_score
    )
    
    created_txn = await db.add_transaction(session, new_txn)

    # Invalidate Cache
    await redis_client.delete("all_transactions")
    await redis_client.delete(f"user_profile:{user_id}")
    return created_txn

@app.get("/transactions", response_model=List[TransactionModel], tags=["Transactions"])
async def get_all_transactions():
    cache_key = "all_transactions"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    txns = await db.get_all_transactions(session)
    if txns:
        txns_data = [TransactionModel.model_validate(t).model_dump() for t in txns]
        await redis_client.setex(cache_key, 60, json.dumps(txns_data))
    return txns

@app.get("/transactions/{txn_id}", response_model=TransactionModel, tags=["Transactions"])
async def get_transaction_by_id(txn_id: str):
    cache_key = f"txn:{txn_id}"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    txn = await db.get_transaction_by_id(session, txn_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    await redis_client.setex(cache_key, 600, TransactionModel.model_validate(txn).model_dump_json())
    return txn

@app.patch("/transactions/{txn_id}", response_model=TransactionModel, tags=["Transactions"])
async def update_transaction_status(txn_id: str, data: dict):
    updated_txn = await db.update_transaction(session, txn_id, data=data)
    if not updated_txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # FIX: Clear all relevant caches including specific txn ID
    await redis_client.delete(f"txn:{txn_id}")
    await redis_client.delete("all_transactions")
    await redis_client.delete(f"user_profile:{updated_txn.user_id}")
    return updated_txn

@app.delete("/transactions/{txn_id}", status_code=HTTPStatus.NO_CONTENT, tags=["Transactions"])
async def delete_transaction(txn_id: str):
    txn = await db.get_transaction_by_id(session, txn_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    user_id = txn.user_id
    success = await db.delete_transaction(session, txn_id)
    
    # FIX: Return None for NO_CONTENT and clear caches
    await redis_client.delete(f"txn:{txn_id}")
    await redis_client.delete("all_transactions")
    await redis_client.delete(f"user_profile:{user_id}")
    return None