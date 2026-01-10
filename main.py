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
import traceback
from sklearn.ensemble import IsolationForest
import joblib
import numpy as np
from pathlib import Path
from app.ml.rules import RuleEngine
from app.tasks import send_fraud_alert
from app.core.config import settings
from app.core.auth import create_access_token, get_current_user
from app.core.security import verify_password
from app.ml.engine import run_ml_inference  # Your Isolation Forest logic
from app.ml.rules import rule_engine        # Your Rule Engine logic
from app.tasks import send_fraud_alert



app = FastAPI(
    title="Sentinel-Stream API", 
    description="Real-time transaction management with full Redis Caching.", 
    docs_url="/"
)

session_factory = async_sessionmaker(bind=engine, expire_on_commit=False)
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
    
    # 1. Check Redis
    cached = await redis_client.get(cache_key)
    if cached:
        # orjson is super fast for loading
        return orjson.loads(cached)

    # 2. Database Fetch (Ensure session_factory is defined globally!)
    async with session_factory() as s:
        users = await db.get_all_users(s)
        
        if not users:
            return []

        # 3. Convert to Pydantic/Dict
        # model_dump() handles the conversion of SQLAlchemy objects
        users_data = [UserModel.model_validate(u).model_dump() for u in users]
        
        # 4. Serialize with orjson
        # datetime is handled automatically by orjson!
        # We use decode() to turn bytes into a string for Redis
        json_string = orjson.dumps(users_data).decode()
        
        await redis_client.setex(cache_key, 60, json_string)
        return users_data

@app.api_route("/users/{user_id}", methods=["PATCH"], response_model=UserModel)
async def update_user_info(user_id: int, data: dict):
    async with session_factory() as s:
        updated_user = await db.update_user(s, user_id, data)
        if not updated_user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Validation
        result = UserModel.model_validate(updated_user).model_dump()
    
    await redis_client.delete(f"user_profile:{user_id}")
    await redis_client.delete("all_users")
    return result

@app.delete("/users/{user_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_user(user_id: int):
    async with session_factory() as s:
        success = await db.delete_user(s, user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        
        # The db.delete_user method should call s.commit() inside
    
    # Clear all related caches
    await redis_client.delete(f"user_profile:{user_id}")
    await redis_client.delete("all_users")
    
    # For 204 NO_CONTENT, we return None or an empty response
    return None





# ==========================
#     TRANSACTION ENDPOINTS
# ==========================

@app.post("/transactions/{user_id}", response_model=TransactionModel, status_code=HTTPStatus.CREATED, tags=["Transactions"])
async def create_transaction(user_id: int, txn_data: TransactionCreateModel):
    
    # 1. ML Inference
    import numpy as np
    # Shape must be (1, n_features) -> [[amount, count]]
    features = np.array([[float(txn_data.amount), 5]]) 
    
    # Get Prediction (-1 is anomaly)
    prediction = detector.predict(features)[0] 
    is_anomaly = (prediction == -1)

    # Calculate Probability Score
    raw_score = detector.decision_function(features)[0]
    # Sigmoid squash: maps raw score to 0-1 range
    fraud_score = round(float(1 / (1 + np.exp(raw_score * 10))), 2)

    # 2. Status Logic
    final_status = "flagged" if is_anomaly else "approved"
    
    # 3. DB Persistence
    new_txn = Transaction(
        txn_id=str(uuid.uuid4()), 
        user_id=user_id,
        amount=txn_data.amount,
        status=final_status,
        fraud_score=fraud_score
    )
    
    # Open the session here
    async with session_factory() as session:
        # Pass the ACTIVE session object to the CRUD function
        created_txn = await db.add_transaction(session, new_txn)
    
    return created_txn

@app.get("/transactions", response_model=List[TransactionModel])
async def get_transactions():
    cache_key = "all_transactions"
    
    # 1. Check Redis Cache
    cached = await redis_client.get(cache_key)
    if cached:
        return orjson.loads(cached)

    # 2. Open Session
    async with session_factory() as s:
        transactions = await db.get_all_transactions(s)
        
        if not transactions:
            return []

        # 3. Serialize while session is open
        # This converts SQLAlchemy models to Pydantic dicts
        tx_data = [
            TransactionModel.model_validate(t).model_dump() 
            for t in transactions
        ]
        
        # 4. Cache the result (orjson handles the datetime objects)
        await redis_client.setex(
            cache_key, 
            60, 
            orjson.dumps(tx_data).decode()
        )
        
        return tx_data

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


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "fraud_model.joblib"

detector = None

def load_detector():
    if not MODEL_PATH.exists():
        print("⚠️ Model file missing.")
        return None
    try:
        # Load the model
        return joblib.load(MODEL_PATH)
    except (EOFError, Exception) as e:
        print(f"❌ Failed to load ML model: {e}")
        return None

# Global detector instance
detector = load_detector()


