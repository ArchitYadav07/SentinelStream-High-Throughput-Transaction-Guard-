from app.db import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Numeric, String, DateTime, Float
from datetime import datetime
from typing import List

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(unique=True, nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    
    # Corrected relationship name to match your schemas
    transactions: Mapped[List["Transaction"]] = relationship(
        back_populates="owner", 
        cascade="all, delete-orphan",
        lazy="selectin" # Performance boost: helps with 100 RPS
    )

class Transaction(Base):
    __tablename__ = "transactions"
    
    txn_id: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    
    # Changed to Float for JSON compatibility (prevents 500 errors)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String, default="pending") 
    fraud_score: Mapped[float] = mapped_column(Float, default=0.0) 
    
    # Fixed: removed () so it generates a new time for every row
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    owner: Mapped["User"] = relationship(back_populates="transactions")