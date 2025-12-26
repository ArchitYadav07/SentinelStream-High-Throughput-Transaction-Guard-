from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import DeclarativeBase
from dotenv import load_dotenv
import redis.asyncio as redis

# Create a Redis connection pool
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)



engine = create_async_engine(
    url='postgresql+asyncpg://postgres:Archit0007@localhost/Sentinel-Stream',
    pool_size=50,         # Increase from 5 to 20
    max_overflow=100,      # Allow up to 40 extra connections during spikes
    pool_timeout=10,      # Wait 30s for a connection before failing
    pool_pre_ping=True    # Check if connection is alive before using it
)

#base class for creating database models
class Base(DeclarativeBase):
    pass
