from fastapi import APIRouter
from db.database import engine
from services.cache_service import get_redis_client
import sqlalchemy

router = APIRouter()


@router.get("/health")
async def health():
    db_ok, redis_ok = True, True

    try:
        async with engine.connect() as conn:
            await conn.execute(sqlalchemy.text("SELECT 1"))
    except Exception:
        db_ok = False

    try:
        get_redis_client().ping()
    except Exception:
        redis_ok = False

    return {
        "status":   "ok" if db_ok and redis_ok else "degraded",
        "postgres": db_ok,
        "redis":    redis_ok,
    }
