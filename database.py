
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine,AsyncSession

from config import settings

engine=create_async_engine(settings.database_url)

AsyncSessionLocal=async_sessionmaker(
    engine,class_=AsyncSession,expire_on_commit=False

)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session 