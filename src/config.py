from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    redis_host: str = "localhost"
    redis_port: int = 6379
    rate_limit_capacity: int = 10
    rate_limit_fill_rate_per_second: float = 2.0
    circuit_breaker_failure_threshold: int = 3
    circuit_breaker_reset_timeout_seconds: int = 30
    circuit_breaker_half_open_test_requests: int = 2
    simulated_failure_rate: float = 0.3
    simulated_latency_ms: int = 100

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
