# Resilient Microservice

A robust backend microservice demonstrating advanced resilience patterns: **Rate Limiting (Token Bucket)** and **Circuit Breaker**. Built with Python (FastAPI) and Redis.

## Features
- **Rate Limiting**: Token Bucket algorithm usage Redis to limit requests per `X-Client-ID`.
- **Circuit Breaker**: Implements `CLOSED`, `OPEN`, `HALF_OPEN` states to protect against cascading failures.
- **Simulated Dependency**: Mimics external service failures and latency.
- **Dockerized**: specific `Dockerfile` and `docker-compose.yml` for easy orchestration.

## Setup & Run

### Prerequisites
- Docker & Docker Compose

### Running the Application
1. **Clone the repository** (if applicable)
3. **Environment Configuration** (Optional for local dev, handled by Docker Compose):
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

4. **Run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```
   The API will be available at `http://localhost:8000`.

## API Endpoints

### POST `/api/protected-call`
Simulates a call to an external dependency protected by Rate Limiter and Circuit Breaker.

- **Headers**: `X-Client-ID` (Required)
- **Body**: JSON `{"data": "your data"}`
- **Responses**:
    - `200 OK`: Success.
    - `429 Too Many Requests`: Rate limit exceeded.
    - `503 Service Unavailable`: Circuit breaker is OPEN or dependency failed.

Example cURL:
```bash
curl -X POST http://localhost:8000/api/protected-call \
  -H "X-Client-ID: user1" \
  -H "Content-Type: application/json" \
  -d '{"data": "hello"}'
```

### GET `/circuit-status`
Returns the current state of the Circuit Breaker.

Example cURL:
```bash
curl http://localhost:8000/circuit-status
```

### GET `/health`
Health check endpoint.

## Testing
### Automated Tests
The project includes a test suite (Unit & Integration). To run them inside the container:
```bash
docker-compose exec app pytest
```

### Manual Verification Scenarios

#### 1. Rate Limiting
Send requests faster than the configured fill rate (default 2/sec, capacity 10).
```bash
for i in {1..15}; do curl -X POST http://localhost:8000/api/protected-call -H "X-Client-ID: test" -d '{"data": "x"}' -o /dev/null -w "%{http_code}\n"; done
```
You should see 200s initially, then 429s.

#### 2. Circuit Breaker
The simulated dependency has a failure rate. Repeatedly call the API until it fails enough times to trip the circuit.
Check status: `curl http://localhost:8000/circuit-status` -> Should show `OPEN`.
Any subsequent call will return 503 immediately without latency.
Wait for reset timeout (default 30s) and try again -> State transitions to `HALF_OPEN`.

## Configuration
Environment variables in `docker-compose.yml`:
- `RATE_LIMIT_CAPACITY`: Max tokens in bucket.
- `RATE_LIMIT_FILL_RATE_PER_SECOND`: Tokens added per second.
- `CIRCUIT_BREAKER_FAILURE_THRESHOLD`: Failures to trip circuit.
- `CIRCUIT_BREAKER_RESET_TIMEOUT_SECONDS`: Time to stay OPEN.
