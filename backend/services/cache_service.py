import redis
import json
from config import settings
from functools import lru_cache


@lru_cache()
def get_redis_client() -> redis.Redis:
    return redis.from_url(settings.REDIS_URL, decode_responses=True)


async def get_cached_verdict(form_hash: str) -> dict | None:
    try:
        raw = get_redis_client().get(f"verdict:{form_hash}")
        return json.loads(raw) if raw else None
    except Exception:
        return None


async def set_cached_verdict(form_hash: str, verdict: dict) -> None:
    try:
        get_redis_client().setex(
            f"verdict:{form_hash}",
            settings.REDIS_TTL_SECONDS,
            json.dumps(verdict),
        )
    except Exception:
        pass   # Redis down — not fatal, just skip caching


async def invalidate_cache(form_hash: str) -> None:
    try:
        get_redis_client().delete(f"verdict:{form_hash}")
    except Exception:
        pass
