import asyncio
import random
from src.config import get_settings

settings = get_settings()

class SimulatedDependency:
    @staticmethod
    async def call(data: dict) -> dict:
        # Simulate latency
        await asyncio.sleep(settings.simulated_latency_ms / 1000)
        
        # Simulate failure
        if random.random() < settings.simulated_failure_rate:
            raise Exception("Simulated external service failure")
            
        return {"status": "success", "message": "Data processed by external service", "original_data": data}
