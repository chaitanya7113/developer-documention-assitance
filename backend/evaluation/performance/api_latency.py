
import json
import time
import statistics
from pathlib import Path

import requests


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR.parent / "dataset.json"
OUTPUT_PATH = BASE_DIR / "api_latency_results.json"

API_URL = "http://127.0.0.1:8000/api/chat/"
REQUEST_TIMEOUT = 120


def measure_api_latency(test_case):

    question = test_case["question"]

    payload = {
        "question": question
    }

    start_time = time.perf_counter()

    response = requests.post(
        API_URL,
        json=payload,
        timeout=REQUEST_TIMEOUT
    )

    end_time = time.perf_counter()

    latency_ms = (end_time - start_time) * 1000

    response.raise_for_status()

    data = response.json()

    return {
        "id": test_case["id"],
        "question": question,
        "status_code": response.status_code,
        "latency_ms": round(latency_ms, 3),
        "answer_length": len(data.get("answer", "")),
        "citation_count": len(data.get("citations", []))
    }


def main():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if len(dataset) != 100:
        raise ValueError(
            f"Expected 100 questions, found {len(dataset)}"
        )

    results = []
    failed_results = []

    print("=" * 55)
    print("PHASE 9.4.2 - API LATENCY BENCHMARK")
    print("=" * 55)

    print("Total questions:", len(dataset))
    print("API:", API_URL)
    print("\nStarting benchmark...\n")

    for index, test_case in enumerate(dataset, start=1):

        print(
            f"[{index}/{len(dataset)}] "
            f"Testing ID: {test_case['id']}"
        )

        try:

            result = measure_api_latency(test_case)
            results.append(result)

            print(
                "Latency:",
                result["latency_ms"],
                "ms"
            )

        except Exception as error:

            failed_results.append({
                "id": test_case["id"],
                "question": test_case["question"],
                "error": str(error)
            })

            print("ERROR:", str(error))

        print("-" * 50)

    latencies = [
        result["latency_ms"]
        for result in results
    ]

    summary = {
        "total_questions": len(dataset),
        "successful_requests": len(results),
        "failed_requests": len(failed_results),
        "average_latency_ms": (
            round(statistics.mean(latencies), 3)
            if latencies else None
        ),
        "median_latency_ms": (
            round(statistics.median(latencies), 3)
            if latencies else None
        ),
        "minimum_latency_ms": (
            round(min(latencies), 3)
            if latencies else None
        ),
        "maximum_latency_ms": (
            round(max(latencies), 3)
            if latencies else None
        )
    }

    output = {
        "summary": summary,
        "results": results,
        "failed_results": failed_results
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 55)
    print("FINAL LATENCY SUMMARY")
    print("=" * 55)

    print(json.dumps(summary, indent=4))

    print("\nResults saved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
