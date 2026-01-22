import pytest
import time
from src.services.circuit_breaker import CircuitBreaker, CircuitState
from src.config import Settings

# Helper to override settings for testing
def get_test_settings():
    s = Settings()
    s.circuit_breaker_failure_threshold = 2
    s.circuit_breaker_reset_timeout_seconds = 1
    s.circuit_breaker_half_open_test_requests = 1
    return s

@pytest.fixture
def circuit_breaker(monkeypatch):
    monkeypatch.setattr("src.services.circuit_breaker.settings", get_test_settings())
    return CircuitBreaker()

def test_initial_state(circuit_breaker):
    assert circuit_breaker.state == CircuitState.CLOSED
    assert circuit_breaker.failure_count == 0

def test_failure_threshold_transitions_to_open(circuit_breaker):
    # Threshold is 2
    circuit_breaker.record_failure()
    assert circuit_breaker.state == CircuitState.CLOSED
    assert circuit_breaker.failure_count == 1
    
    circuit_breaker.record_failure()
    assert circuit_breaker.state == CircuitState.OPEN
    assert circuit_breaker.allow_request() == False

def test_reset_timeout_transitions_to_half_open(circuit_breaker):
    circuit_breaker.transition_to_open()
    assert circuit_breaker.allow_request() == False
    
    # Wait for reset timeout (1s)
    time.sleep(1.1)
    
    # Next call should transition to HALF_OPEN
    assert circuit_breaker.allow_request() == True
    assert circuit_breaker.state == CircuitState.HALF_OPEN

def test_half_open_success_closes_circuit(circuit_breaker):
    circuit_breaker.transition_to_half_open()
    
    # 1 success required
    circuit_breaker.record_success()
    assert circuit_breaker.state == CircuitState.CLOSED
    assert circuit_breaker.failure_count == 0

def test_half_open_failure_opens_circuit(circuit_breaker):
    circuit_breaker.transition_to_half_open()
    
    circuit_breaker.record_failure()
    assert circuit_breaker.state == CircuitState.OPEN
