from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from app.config import settings
from sqlalchemy.orm import declarative_base

engine = create_async_engine(
    settings.DATABASE_URL,
    future=True,
    echo=False,
)

AsyncSessionLocal = async_sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        expire_on_commit=False,
)

Base = declarative_base()