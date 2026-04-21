import logging
import os
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool

logger = logging.getLogger(__name__)

_pool: AsyncConnectionPool | None = None

async def get_checkpointer():
    """Returns an AsyncPostgresSaver with connection pooling"""
    global _pool

    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL environment variable is required")

    if _pool is None:
        logger.info("Checkpointer: Opening Postgres connection pool (min=2 max=20)")
        _pool = AsyncConnectionPool(
            conninfo=db_url,
            max_size=20,
            min_size=2,
            kwargs={"autocommit": True},
        )
        await _pool.open()
        logger.info("Checkpointer: Connection pool ready")

    checkpointer = AsyncPostgresSaver(_pool)
    await checkpointer.setup()

    return checkpointer