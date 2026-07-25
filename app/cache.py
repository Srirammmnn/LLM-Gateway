import redis.asyncio as redis
import hashlib
import json
from app.config import settings

redis_client = redis.from_url(settings.redis_url, decode_responses=True)

def _generate_cache_key(prompt: str) -> str:
    prompt_hash = hashlib.sha256(prompt.encode('utf-8')).hexdigest()
    return f"cache:prompt:{prompt_hash}"

async def get_cache(prompt: str) -> dict | None:
    """Retrieve response from cache if it exists."""
    key = _generate_cache_key(prompt)
    cached_data = await redis_client.get(key)
    if cached_data:
        return json.loads(cached_data)
    return None

async def set_cache(prompt: str, response_data: dict, ttl_seconds: int = 3600):
    """Store response in cache."""
    key = _generate_cache_key(prompt)
    await redis_client.setex(key, ttl_seconds, json.dumps(response_data))
