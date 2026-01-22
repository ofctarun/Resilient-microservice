import time
from enum import Enum
from src.config import get_settings

settings = get_settings()

class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    def __init__(self):
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        self.success_count_in_half_open = 0
        
        self.failure_threshold = settings.circuit_breaker_failure_threshold
        self.reset_timeout = settings.circuit_breaker_reset_timeout_seconds
        self.half_open_test_requests = settings.circuit_breaker_half_open_test_requests

    def record_success(self):
        """Called when a request succeeds."""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count_in_half_open += 1
            if self.success_count_in_half_open >= self.half_open_test_requests:
                self.transition_to_closed()
        elif self.state == CircuitState.CLOSED:
             # Reset failure count on success in CLOSED state (optional but good practice)
             self.failure_count = 0

    def record_failure(self):
        """Called when a request fails."""
        self.last_failure_time = time.time()
        
        if self.state == CircuitState.CLOSED:
            self.failure_count += 1
            if self.failure_count >= self.failure_threshold:
                self.transition_to_open()
        elif self.state == CircuitState.HALF_OPEN:
            self.transition_to_open()

    def allow_request(self) -> bool:
        """
        Determines if a request should be allowed through.
        Updates state from OPEN to HALF_OPEN if timeout has passed.
        """
        if self.state == CircuitState.CLOSED:
            return True
            
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time > self.reset_timeout:
                self.transition_to_half_open()
                return True
            return False
            
        if self.state == CircuitState.HALF_OPEN:
            # In HALF_OPEN, we allow test requests. 
            # In a distributed system, this might be complex, 
            # but for single instance, we just allow traffic 
            # and count successes in record_success
            return True
            
        return False

    def transition_to_open(self):
        self.state = CircuitState.OPEN
        self.failure_count = 0 # Reset failure count for next cycle? Or keep it? Usually reset.
        self.last_failure_time = time.time()
        print(f"Circuit Breaker transitioned to {self.state}")

    def transition_to_half_open(self):
        self.state = CircuitState.HALF_OPEN
        self.success_count_in_half_open = 0
        print(f"Circuit Breaker transitioned to {self.state}")

    def transition_to_closed(self):
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count_in_half_open = 0
        print(f"Circuit Breaker transitioned to {self.state}")

    def get_status(self):
        return {
            "state": self.state,
            "failure_count": self.failure_count,
            "last_failure_time": self.last_failure_time,
            "reset_in_seconds": max(0, self.reset_timeout - (time.time() - self.last_failure_time)) if self.state == CircuitState.OPEN and self.last_failure_time else 0
        }
