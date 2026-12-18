
import json
import math
import platform
import sys
import time

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median

import httpx


BASE_URL = "http://localhost:8001"

ENDPOINTS = [
    "/",
    "/health",
    "/health/ready",
]

WARMUP_REQUESTS = 20
MEASURED_REQUESTS = 300
TIMEOUT_SECONDS = 10


def percentile(values, percentile_value):
    """Calculate percentile using the nearest-rank method."""
    ordered = sorted(values)

    if not ordered:
        return None

    index = math.ceil(
        (percentile_value / 100) * len(ordered)
    ) - 1

    return round(ordered[index], 3)


def benchmark_endpoint(client, endpoint):
    url = f"{BASE_URL}{endpoint}"

    # Warm-up: allow initial connection/setup overhead to settle.
    for _ in range(WARMUP_REQUESTS):
        response = client.get(url)
        response.raise_for_status()

    latencies = []
    status_codes = Counter()
    errors = 0
    error_samples = []

    start_time = time.perf_counter()

    for _ in range(MEASURED_REQUESTS):
        request_start = time.perf_counter()

        try:
            response = client.get(url)

            latency_ms = (
                time.perf_counter() - request_start
            ) * 1000

            latencies.append(latency_ms)
            status_codes[str(response.status_code)] += 1

            if response.status_code >= 400:
                errors += 1

                if len(error_samples) < 5:
                    error_samples.append(
                        f"HTTP {response.status_code}"
                    )

        except httpx.RequestError as exc:
            latency_ms = (
                time.perf_counter() - request_start
            ) * 1000

            latencies.append(latency_ms)
            errors += 1

            if len(error_samples) < 5:
                error_samples.append(str(exc))

    total_elapsed = time.perf_counter() - start_time

    successful = MEASURED_REQUESTS - errors

    result = {
        "endpoint": endpoint,
        "warmup_requests": WARMUP_REQUESTS,
        "measured_requests": MEASURED_REQUESTS,
        "successful_requests": successful,
        "failed_requests": errors,
        "error_rate_percent": round(
            errors / MEASURED_REQUESTS * 100, 2
        ),
        "status_codes": dict(status_codes),
        "latency_ms": {
            "average": round(mean(latencies), 3),
            "median": round(median(latencies), 3),
            "p95": percentile(latencies, 95),
            "p99": percentile(latencies, 99),
            "minimum": round(min(latencies), 3),
            "maximum": round(max(latencies), 3),
        },
        "requests_per_second": round(
            MEASURED_REQUESTS / total_elapsed, 2
        ),
        "measurement_duration_seconds": round(
            total_elapsed, 3
        ),
        "error_samples": error_samples,
    }

    return result


def main():
    print("=" * 65)
    print("AGENTGUARD AI - API PERFORMANCE BENCHMARK")
    print("=" * 65)

    print(f"Target: {BASE_URL}")
    print(f"Warm-up requests: {WARMUP_REQUESTS}")
    print(f"Measured requests per endpoint: {MEASURED_REQUESTS}")
    print()

    results = []

    with httpx.Client(
        timeout=TIMEOUT_SECONDS,
        follow_redirects=False,
    ) as client:

        for endpoint in ENDPOINTS:
            print(f"Benchmarking {endpoint} ...")

            result = benchmark_endpoint(client, endpoint)
            results.append(result)

            print(
                f"  Average latency: "
                f"{result['latency_ms']['average']} ms"
            )
            print(
                f"  p95 latency: "
                f"{result['latency_ms']['p95']} ms"
            )
            print(
                f"  p99 latency: "
                f"{result['latency_ms']['p99']} ms"
            )
            print(
                f"  Throughput: "
                f"{result['requests_per_second']} req/s"
            )
            print(
                f"  Errors: {result['failed_requests']}"
            )
            print()

    report = {
        "project": "AgentGuard AI",
        "benchmark_type": "sequential_local_http",
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "environment": {
            "platform": platform.platform(),
            "python_version": sys.version,
            "base_url": BASE_URL,
            "timeout_seconds": TIMEOUT_SECONDS,
        },
        "methodology": {
            "warmup_requests_per_endpoint": WARMUP_REQUESTS,
            "measured_requests_per_endpoint": MEASURED_REQUESTS,
            "concurrency": 1,
        },
        "results": results,
    }

    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    report_path = (
        reports_dir / f"api_benchmark_{timestamp}.json"
    )

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    print("=" * 65)
    print("BENCHMARK COMPLETED")
    print("=" * 65)
    print(f"Report saved: {report_path.resolve()}")


if __name__ == "__main__":
    main()
