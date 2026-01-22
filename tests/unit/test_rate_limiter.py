import pytest
import time
from unittest.mock import MagicMock, AsyncMock, patch
from src.services.rate_limiter import RateLimiter

@pytest.fixture
def rate_limiter():
    with patch('src.services.rate_limiter.redis.Redis') as mock_redis:
        # Mocking the eval method which returns the result of the Lua script
        mock_redis_instance = mock_redis.return_value
        limiter = RateLimiter()
        limiter.redis = mock_redis_instance
        yield limiter, mock_redis_instance

@pytest.mark.asyncio
async def test_allowed(rate_limiter):
    limiter, mock_redis = rate_limiter
    mock_redis.eval = AsyncMock(return_value=1) # Lua script returns 1 (Allowed)

    allowed = await limiter.allowed("test_client")
    assert allowed == True
    mock_redis.eval.assert_called_once()

@pytest.mark.asyncio
async def test_denied(rate_limiter):
    limiter, mock_redis = rate_limiter
    mock_redis.eval = AsyncMock(return_value=0) # Lua script returns 0 (Denied)

    allowed = await limiter.allowed("test_client")
    assert allowed == False
