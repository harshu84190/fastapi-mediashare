from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = "sqlite+aiosqlite:///./test.db" # Local file for MVP

engine = create_async_engine(DATABASE_URL)
# SessionLocal is our "factory" for database connections
SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# This is the "Dependency" - it opens a connection and closes it automatically
async def get_db():
    async with SessionLocal() as session:
        yield session