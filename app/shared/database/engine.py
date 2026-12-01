
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    create_async_engine,
)

from app.shared.database.config import get_database_settings


settings = get_database_settings()


engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.DB_ECHO,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)
