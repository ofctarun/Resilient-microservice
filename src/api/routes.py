from fastapi import APIRouter, Header, HTTPException, Response, status
from pydantic import BaseModel
from typing import Optional
from src.services.rate_limiter import RateLimiter
from src.services.circuit_breaker import CircuitBreaker, CircuitState
from src.services.dependency import SimulatedDependency

router = APIRouter()

# Instantiate services (Singletons for this app scope)
rate_limiter = RateLimiter()
circuit_breaker = CircuitBreaker()

class ProtectedCallRequest(BaseModel):
    data: str

@router.get("/health")
async def health_check():
    return {"status": "ok"}

@router.get("/circuit-status")
async def get_circuit_status():
    return circuit_breaker.get_status()

@router.post("/api/protected-call")
async def protected_call(
    payload: ProtectedCallRequest, 
    x_client_id: str = Header(..., alias="X-Client-ID")
):
    # 1. Rate Limiting
    is_allowed = await rate_limiter.allowed(x_client_id)
    if not is_allowed:
        # In a real app, calculate actual time to wait. Here using a fixed suggestion.
        headers = {"Retry-After": "1"} 
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS, 
            detail="Rate limit exceeded",
            headers=headers
        )

    # 2. Circuit Breaker Check
    if not circuit_breaker.allow_request():
        # Quick failure if Circuit is OPEN
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
            detail="Service Unavailable (Circuit Open)"
        )

    # 3. Call Dependency
    try:
        result = await SimulatedDependency.call(payload.model_dump())
        circuit_breaker.record_success()
        return result
    except Exception as e:
        circuit_breaker.record_failure()
        # If the circuit just opened due to this failure, next requests will get 503.
        # For this request, we report the failure (or you could map it to 503 as well).
        # Requirement says: "503 Service Unavailable: If the circuit breaker is OPEN or the simulated dependency fails"
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
            detail=f"Dependency failure: {str(e)}"
        )
