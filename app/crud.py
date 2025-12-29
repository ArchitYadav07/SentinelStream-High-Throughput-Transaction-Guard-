from app.models import User , Transaction
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

class CRUD:
    
    # ==========================
    #      USER METHODS
    # ==========================
    
    async def get_all_users(self, session: AsyncSession):
        result = await session.execute(select(User).options(selectinload(User.transactions)))
        return result.scalars().all()

    async def get_user_by_id(self, session: AsyncSession, user_id: int):
    # REMOVE THE 'async with' LINE. It should just be:
        result = await session.execute(select(User).where(User.id == user_id).options(selectinload(User.transactions)))
        return result.scalar_one_or_none()

    async def create_user(self, async_session: async_sessionmaker[AsyncSession], user_obj: User):
        async with async_session() as session:
            session.add(user_obj)
            await session.commit()
            await session.refresh(user_obj)
            return user_obj
        
    async def update_user(self, session: AsyncSession, user_id: int, data: dict):
    # Now this call will work because we aren't trying to 'call' the session object
        user = await self.get_user_by_id(session, user_id)
        if not user:
            return None
    
        for key, value in data.items():
            if hasattr(user, key):
                setattr(user, key, value)
        await session.commit()
        await session.refresh(user)
        return user
    
    async def delete_user(self, session: AsyncSession, user_id: int):
        user = await self.get_user_by_id(session, user_id)
        if not user:
            return False
    
        await session.delete(user)
        await session.commit()
        return True




# ==========================
    #      TRANSACTION METHODS
    # ==========================

    async def get_all_transactions(self, session: AsyncSession):
 
    # Use the session directly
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