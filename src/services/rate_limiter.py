import redis.asyncio as redis
import time
from src.config import get_settings

settings = get_settings()

class RateLimiter:
    def __init__(self):
        self.redis = redis.Redis(host=settings.redis_host, port=settings.redis_port, decode_responses=True)
        self.capacity = settings.rate_limit_capacity
        self.fill_rate = settings.rate_limit_fill_rate_per_second

    async def allowed(self, client_id: str) -> bool:
        """
        Implements Token Bucket algorithm using Redis Lua script for atomicity.
        Keys:
            user:{client_id}:tokens  -> current tokens
            user:{client_id}:last_refill -> timestamp of last refill
        """
        key_tokens = f"user:{client_id}:tokens"
        key_last_refill = f"user:{client_id}:last_refill"
        
        now = time.time()
        
        # Lua script to perform atomic get-update-set
        lua_script = """
        local capacity = tonumber(ARGV[1])
        local fill_rate = tonumber(ARGV[2])
        local now = tonumber(ARGV[3])
        local requested = 1
        
        local current_tokens = tonumber(redis.call('get', KEYS[1]))
        if current_tokens == nil then
            current_tokens = capacity
        end
        
        local last_refill = tonumber(redis.call('get', KEYS[2]))
        if last_refill == nil then
            last_refill = now
        end
        
        local delta = math.max(0, now - last_refill)
        local tokens_to_add = delta * fill_rate
        
        current_tokens = math.min(capacity, current_tokens + tokens_to_add)
        
        if current_tokens >= requested then
            current_tokens = current_tokens - requested
            redis.call('set', KEYS[1], current_tokens)
            redis.call('set', KEYS[2], now)
            return 1 -- Allowed
        else
            redis.call('set', KEYS[1], current_tokens)
            redis.call('set', KEYS[2], now)
            return 0 -- Denied
        end
        """
        
        # Register script is good practice but for simplicity calling eval directly
        result = await self.redis.eval(lua_script, 2, key_tokens, key_last_refill, self.capacity, self.fill_rate, now)
        
        return result == 1
