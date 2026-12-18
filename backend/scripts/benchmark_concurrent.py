
import asyncio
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
    "/health",
    "/health/ready",
]

CONCURRENCY_LEVELS = [10, 25, 50]

WARMUP_REQUESTS = 20
MEASURED_REQUESTS = 300
TIMEOUT_SECONDS = 15


def percentile(values, percentile_value):
    ordered = sorted(values)

    if not ordered:
        return None

    index = math.ceil(
        percentile_value / 100 * len(ordered)
    ) - 1

    return round(ordered[index], 3)


async def make_request(client, url):
    start = time.perf_counter()

    try:
        response = await client.get(url)

        latency = (
            time.perf_counter() - start
        ) * 1000

        return {
            "latency_ms": latency,
            "status_code": response.status_code,
            "error": response.status_code >= 400,
            "error_message": None,
        }

    except httpx.RequestError as exc:
        latency = (
            time.perf_counter() - start
        ) * 1000

        return {
            "latency_ms": latency,
            "status_code": None,
            "error": True,
            "error_message": str(exc),
        }


async def benchmark_endpoint(endpoint, concurrency):
    url = f"{BASE_URL}{endpoint}"

    limits = httpx.Limits(
        max_connections=concurrency,
        max_keepalive_connections=concurrency,
    )

    async with httpx.AsyncClient(
        timeout=TIMEOUT_SECONDS,
        limits=limits,
    ) as client:

        # Warm-up requests.
        for _ in range(WARMUP_REQUESTS):
            result = await make_request(client, url)

            if result["error"]:
                raise RuntimeError(
                    f"Warm-up failed for {endpoint}: "
                    f"{result['error_message'] or result['status_code']}"
                )

        # Prepare all measured requests.
        semaphore = asyncio.Semaphore(concurrency)

        async def limited_request():
            async with semaphore:
                return await make_request(client, url)

        start_time = time.perf_counter()

        results = await asyncio.gather(
            *[
                limited_request()
                for _ in range(MEASURED_REQUESTS)
            ]
        )

        total_time = time.perf_counter() - start_time

    latencies = [
        result["latency_ms"]
        for result in results
    ]

    errors = [
        result for result in results
        if result["error"]
    ]

    successful = MEASURED_REQUESTS - len(errors)

    status_codes = Counter(
        str(result["status_code"])
        for result in results
        if result["status_code"] is not None
    )

    error_samples = [
        result["error_message"] or
        f"HTTP {result['status_code']}"
        for result in errors[:5]
    ]

    return {
        "endpoint": endpoint,
        "concurrency": concurrency,
        "measured_requests": MEASURED_REQUESTS,
        "successful_requests": successful,
        "failed_requests": len(errors),
        "error_rate_percent": round(
            len(errors) / MEASURED_REQUESTS * 100,
            2,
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
            successful / total_time,
            2,
        ),
        "measurement_duration_seconds": round(
            total_time,
            3,
        ),
        "error_samples": error_samples,
    }


async def main():
    print("=" * 65)
    print("AGENTGUARD AI - CONCURRENT API BENCHMARK")
    print("=" * 65)

    print(f"Target: {BASE_URL}")
    print(f"Concurrency levels: {CONCURRENCY_LEVELS}")
    print(f"Requests per endpoint: {MEASURED_REQUESTS}")
    print()

    results = []

    for concurrency in CONCURRENCY_LEVELS:
        print(f"\nConcurrency level: {concurrency}")

        for endpoint in ENDPOINTS:
            print(f"Benchmarking {endpoint} ...")

            result = await benchmark_endpoint(
                endpoint,
                concurrency,
            )

            results.append(result)

            print(
                f"  Average: "
                f"{result['latency_ms']['average']} ms"
            )
            print(
                f"  p95: "
                f"{result['latency_ms']['p95']} ms"
            )
            print(
                f"  p99: "
                f"{result['latency_ms']['p99']} ms"
            )
            print(
                f"  Throughput: "
                f"{result['requests_per_second']} req/s"
            )
            print(
                f"  Errors: "
                f"{result['failed_requests']}"
            )

    report = {
        "project": "AgentGuard AI",
        "benchmark_type": "concurrent_local_http",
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
            "concurrency_levels": CONCURRENCY_LEVELS,
            "warmup_requests_per_endpoint_per_level": WARMUP_REQUESTS,
            "measured_requests_per_endpoint_per_level": MEASURED_REQUESTS,
            "endpoints": ENDPOINTS,
        },
        "results": results,
    }

    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    report_path = (
        reports_dir /
        f"concurrent_benchmark_{timestamp}.json"
    )

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("CONCURRENT BENCHMARK COMPLETED")
    print("=" * 65)
    print(f"Report saved: {report_path.resolve()}")


if __name__ == "__main__":
    asyncio.run(main())
