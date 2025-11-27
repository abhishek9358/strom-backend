import redis.asyncio as redis
import os
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

class RedisClient:
    client: redis.Redis = None

redis_client = RedisClient()

async def connect_to_redis():
    """Connect to Redis"""
    redis_client.client = await redis.from_url(REDIS_URL, decode_responses=True)
    print("Connected to Redis")

async def close_redis_connection():
    """Close Redis connection"""
    if redis_client.client:
        await redis_client.client.close()
        print("Closed Redis connection")

def get_redis():
    """Get Redis client"""
    return redis_client.client
