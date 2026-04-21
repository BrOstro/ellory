from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is required")

# Convert to async URL if needed
if DATABASE_URL.startswith("postgresql://"):
    async_url = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
else:
    async_url = DATABASE_URL

engine = create_async_engine(async_url, echo=False)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session