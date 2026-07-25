from fastapi import HTTPException
from app.cache import redis_client
import time

async def check_rate_limit(user_id: str, limit: int = 1000):
    """
    Check if the user has exceeded their rate limit for the current minute.
    Raises HTTPException if limit is exceeded.
    """
    current_minute = int(time.time() / 60)
    key = f"rate_limit:{user_id}:{current_minute}"
    
    # Increment the counter
    current_count = await redis_client.incr(key)
    
    if current_count == 1:
        # Set expiration to 60 seconds for new keys
        await redis_client.expire(key, 60)
        
    if current_count > limit:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Maximum {limit} requests per minute allowed."
        )
