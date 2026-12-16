
import json
import statistics
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

API_LATENCY_PATH = BASE_DIR / "api_latency_results.json"
PIPELINE_PATH = BASE_DIR / "latency_results.json"
TOKEN_PATH = BASE_DIR / "token_summary.json"
COST_PATH = BASE_DIR / "cost_summary.json"

OUTPUT_PATH = BASE_DIR / "performance_analysis.json"


def load_json(path):

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_stats(values):

    if not values:
        return {}

    return {
        "average": round(statistics.mean(values), 3),
        "median": round(statistics.median(values), 3),
        "minimum": round(min(values), 3),
        "maximum": round(max(values), 3)
    }


def main():

    api_data = load_json(API_LATENCY_PATH)
    pipeline_data = load_json(PIPELINE_PATH)
    token_data = load_json(TOKEN_PATH)
    cost_data = load_json(COST_PATH)

    # API latency
    api_results = api_data["results"]

    api_latencies = [
        item["latency_ms"]
        for item in api_results
        if "latency_ms" in item
    ]

    api_summary = {
        "total_requests": api_data["summary"]["total_questions"],
        "successful_requests": api_data["summary"]["successful_requests"],
        "failed_requests": api_data["summary"]["failed_requests"],
        "latency_ms": calculate_stats(api_latencies)
    }

    # Internal pipeline latency
    valid_pipeline = [
        item for item in pipeline_data
        if "error" not in item
    ]

    stage_names = [
        "intent_detection",
        "embedding",
        "retrieval",
        "reranking",
        "context_building",
        "llm_generation",
        "citation_building"
    ]

    stage_summary = {}

    for stage in stage_names:

        values = [
            item["latency_ms"][stage]
            for item in valid_pipeline
            if stage in item.get("latency_ms", {})
        ]

        stage_summary[stage] = calculate_stats(values)

    internal_totals = [
        item["measured_stage_total_ms"]
        for item in valid_pipeline
        if "measured_stage_total_ms" in item
    ]

    internal_summary = {
        "successful_questions": len(valid_pipeline),
        "average_measured_stage_total_ms": (
            round(statistics.mean(internal_totals), 3)
            if internal_totals else None
        ),
        "stages": stage_summary
    }

    # Token usage
    token_summary = {
        "total_input_tokens": token_data["input_tokens"]["total"],
        "total_output_tokens": token_data["output_tokens"]["total"],
        "total_tokens": token_data["total_tokens"]["total"],
        "average_tokens_per_question": token_data["total_tokens"]["average"]
    }

    # API cost
    cost_summary = {
        "model": cost_data["model"],
        "total_cost_usd": cost_data["total_cost_usd"],
        "average_cost_per_question_usd": (
            cost_data["average_cost_per_question_usd"]
        )
    }

    # Combined result
    final_analysis = {
        "evaluation_phase": "Phase 9.4.5",
        "api_latency": api_summary,
        "internal_pipeline_latency": internal_summary,
        "token_usage": token_summary,
        "api_cost": cost_summary
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            final_analysis,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nPHASE 9.4.5 - PERFORMANCE ANALYSIS")
    print("=" * 55)
    print(json.dumps(final_analysis, indent=4))
    print("\nSaved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
