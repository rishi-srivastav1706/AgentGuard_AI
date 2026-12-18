
# AgentGuard AI — Engineering Metrics

Product: AgentGuard AI
Purpose: Record reproducible engineering measurements for development,
quality assurance, performance, security, and resume evidence.

## 1. Testing Baseline

### Initial Application API Tests

- Date: 2026-12-18
- Platform: Windows
- Python: 3.12.2
- Pytest: 8.3.5
- FastAPI: 0.115.12
- Test database: In-memory SQLite
- Command: `python -m pytest -v`

| Metric | Result |
|---|---:|
| Tests collected | 5 |
| Tests passed | 5 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Pass rate | 100% |
| Execution time | 0.19 seconds |
| Warnings | 1 |

### Test Cases

| Test | Result |
|---|---|
| Application creation | PASS |
| Application listing | PASS |
| Application retrieval | PASS |
| Nonexistent application returns 404 | PASS |
| Invalid application name returns 422 | PASS |

### Warning

One DeprecationWarning originated from Starlette's TestClient
using the deprecated AnyIO BlockingPortal alias.

No test failures resulted from this warning.

## 2. Coverage

Not measured yet.

## 3. API Performance

Not benchmarked yet.

## 4. Security Evaluation

Not evaluated yet.

## 5. Provider Integration

Not benchmarked yet.

## 6. Agent Orchestration

Not benchmarked yet.

## 7. Infrastructure

Not benchmarked yet.

## 8. Measurement Rules

- Record only results produced by actual executions.
- Include commands, environment, and test methodology.
- Record dataset size and sample size for benchmarks.
- Never invent performance or accuracy percentages.
- Keep historical results when measurements improve.
- Distinguish local test results from production measurements.

## 2. Initial Code Coverage Baseline

- Date: 2026-12-18
- Platform: Windows
- Python: 3.12.2
- Pytest: 8.3.5
- pytest-cov: 7.1.0
- Coverage.py: 7.18.0
- Command: `python -m pytest --cov=app --cov-report=term-missing -v`

| Metric | Result |
|---|---:|
| Tests passed | 5 |
| Tests failed | 0 |
| Statements measured | 184 |
| Statements executed | 172 |
| Statements missed | 12 |
| Total coverage (reported) | 93% |
| Instrumented execution time | 0.85 seconds |
| Warnings | 1 |

### Coverage gaps

| Module | Coverage | Missing lines |
|---|---:|---|
| app/db/session.py | 60% | 20-25 |
| app/main.py | 70% | 32, 41, 49-59 |

All other measured application modules reported 100% coverage.

Note: Coverage is limited to the backend `app` package.
The execution time includes coverage instrumentation and should
not be compared directly with the uninstrumented test run.


## 3. Backend Coverage Improvement � 2026-12-18

Command:
`python -m pytest --cov=app --cov-report=term-missing -v`

Environment:
- Windows
- Python 3.12.2
- Pytest 8.3.5
- pytest-cov 7.1.0
- Coverage.py 7.18.0

| Metric | Result |
|---|---:|
| Tests collected | 10 |
| Tests passed | 10 |
| Tests failed | 0 |
| Statements measured | 184 |
| Statements executed | 184 |
| Statements missed | 0 |
| Statement coverage | 100% |
| Execution time | 0.68 seconds |
| Warnings | 1 |

### Improvement from initial baseline

| Metric | Initial | Improved |
|---|---:|---:|
| Tests passed | 5 | 10 |
| Coverage | 93% | 100% |
| Missed statements | 12 | 0 |

All measured modules under the backend `app` package
reported 100% statement coverage.

The Starlette/AnyIO deprecation warning remains.

Note: This is statement coverage, not branch coverage.
It does not establish production readiness or absence of defects.


## 4. Initial API Performance Baseline � 2026-12-18

Benchmark report:
`reports/api_benchmark_20261218_215539.json`

Environment:
- Python 3.12.2
- Docker backend container
- PostgreSQL 16 Alpine
- Target: localhost:8001
- Benchmark type: Sequential local HTTP
- Concurrency: 1
- Warm-up: 20 requests per endpoint
- Measured: 300 requests per endpoint

| Endpoint | Avg (ms) | p95 (ms) | p99 (ms) | Throughput (req/s) | Errors |
|---|---:|---:|---:|---:|---:|
| GET / | 2.038 | 2.714 | 3.301 | 489.67 | 0 |
| GET /health | 2.049 | 2.756 | 3.165 | 487.03 | 0 |
| GET /health/ready | 3.363 | 4.211 | 4.570 | 296.94 | 0 |

### Aggregate observations

- Total measured requests: 900
- Total warm-up requests: 60
- Measured HTTP errors: 0
- Error rate: 0%

Note:
Throughput is measured under sequential execution and is not
a concurrent-load capacity measurement. Results are local
development benchmarks, not production performance guarantees.




## 5. Concurrent API Performance Benchmark — 2026-12-18

**Raw report:**
`backend/reports/concurrent_benchmark_20261218_215902.json`

**Environment:**
- OS: Windows
- Python: 3.12.2
- Backend: Docker container
- Database: PostgreSQL 16 Alpine
- Target: `http://localhost:8001`
- Benchmark type: Concurrent local HTTP
- Endpoints: `/health`, `/health/ready`
- Concurrency levels: 10, 25, 50
- Warm-up: 20 requests per endpoint per concurrency level
- Measured: 300 requests per endpoint per concurrency level

| Endpoint | Concurrency | Avg (ms) | p95 (ms) | p99 (ms) | Throughput (req/s) | Errors |
|---|---:|---:|---:|---:|---:|---:|
| `/health` | 10 | 41.931 | 88.644 | 108.869 | 225.23 | 0 |
| `/health/ready` | 10 | 39.176 | 76.359 | 116.940 | 242.19 | 0 |
| `/health` | 25 | 106.945 | 272.626 | 351.609 | 217.74 | 0 |
| `/health/ready` | 25 | 114.210 | 327.438 | 528.132 | 204.66 | 0 |
| `/health` | 50 | 205.774 | 575.273 | 742.633 | 222.66 | 0 |
| `/health/ready` | 50 | 231.182 | 663.019 | 830.905 | 196.92 | 0 |

**Summary:**
- Total measured requests: 1,800
- Total warm-up requests: 120
- Measured failures: 0
- Measured error rate: 0%
- Tested concurrency levels: 10, 25, 50

**Interpretation and limitations:**
- All measured requests completed without recorded errors.
- Latency increased as concurrency increased.
- This was a local development benchmark, not a production load test.
- Results cover lightweight health endpoints only, not security processing, orchestration, or model-provider workloads.
- Client-observed latency includes waiting for available connections and request execution.

### 6. Authentication implementation and coverage — 2026-12-18

- Automated test command: `python -m pytest -q`
- Result: 16 passed, 0 failed.
- Execution time: 1.06 seconds.
- Coverage command: `python -m pytest --cov=app --cov-report=term-missing`
- Total statements: 340.
- Executed statements: 322.
- Missed statements: 18.
- Overall statement coverage: 95%.
- Authentication route coverage: 88%.
- Authentication service coverage: 86%.
- Environment: Windows, Python 3.12.2, pytest 8.3.5, pytest-cov 7.1.0.
- One Starlette/AnyIO deprecation warning.
- Scope: registration, duplicate-email rejection, login, incorrect-password rejection, JWT-protected profile access, and password-hash response protection.
- Limitation: Statement coverage does not measure branch coverage or prove production security.