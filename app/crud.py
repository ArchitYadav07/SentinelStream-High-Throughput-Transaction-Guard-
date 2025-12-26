from app.models import User , Transaction
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

class CRUD:
    
    # ==========================
    #      USER METHODS
    # ==========================
    
    async def get_all_users(self, async_session: async_sessionmaker[AsyncSession]):
        async with async_session() as session:
            statement = select(User).order_by(User.id)
            result = await session.execute(statement)
            return result.scalars().all()

    async def get_user_by_id(self, async_session: async_sessionmaker[AsyncSession], user_id: int):
        async with async_session() as session:
            # We use selectinload to also fetch the transactions belonging to the user
            statement = select(User).where(User.id == user_id).options(selectinload(User.transactions))
            result = await session.execute(statement)
            return result.scalars().first()

    async def create_user(self, async_session: async_sessionmaker[AsyncSession], user_obj: User):
        async with async_session() as session:
            session.add(user_obj)
            await session.commit()
            await session.refresh(user_obj)
            return user_obj

# ==========================
    #      TRANSACTION METHODS
    # ==========================

    async def get_all_transactions(self, async_session: async_sessionmaker[AsyncSession]):
        """
        Get all transaction objects from db, ordered by most recent
        """
        async with async_session() as session:
            # Ordering by created_at instead of date_created
            statement = select(Transaction).order_by(Transaction.created_at.desc())
            result = await session.execute(statement)
            return result.scalars().all()

    async def get_transaction_by_id(self, async_session: async_sessionmaker[AsyncSession], txn_id: str):
        """
        Get transaction by its unique txn_id
        """
        async with async_session() as session:
            statement = select(Transaction).filter(Transaction.txn_id == txn_id)
            result = await session.execute(statement)
            return result.scalars().first()

    async def add_transaction(self, async_session: async_sessionmaker[AsyncSession], transaction: Transaction):
        """
        Create a new transaction record
        """
        async with async_session() as session:
            session.add(transaction)
            await session.commit()
            await session.refresh(transaction)
        return transaction

    async def update_transaction(self, async_session: async_sessionmaker[AsyncSession], txn_id: str, data: dict):
        """
        Works for both full update and PATCH (partial update)
        Useful for updating status or fraud_score
        """
        async with async_session() as session:
            statement = select(Transaction).filter(Transaction.txn_id == txn_id)
            result = await session.execute(statement)
            transaction = result.scalars().first()

            if transaction:
                for key, value in data.items():
                    if hasattr(transaction, key):
                        setattr(transaction, key, value)
                
                await session.commit()
                await session.refresh(transaction)
            return transaction

    async def delete_transaction(self, async_session: async_sessionmaker[AsyncSession], txn_id: str):
        """
        Delete a transaction record by id
        """
        async with async_session() as session:
            statement = select(Transaction).filter(Transaction.txn_id == txn_id)
            result = await session.execute(statement)
            transaction = result.scalars().first()
            
            if transaction:
                await session.delete(transaction)
                await session.commit()
                return True
            return False