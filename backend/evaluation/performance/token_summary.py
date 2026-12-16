
import json
import statistics
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "latency_results.json"
OUTPUT_PATH = BASE_DIR / "token_summary.json"


def main():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        results = json.load(file)

    valid_records = [
        record for record in results
        if "error" not in record and "token_usage" in record
    ]

    if not valid_records:
        print("No valid token usage records found.")
        return

    input_tokens = [
        record["token_usage"]["input_tokens"]
        for record in valid_records
    ]

    output_tokens = [
        record["token_usage"]["output_tokens"]
        for record in valid_records
    ]

    total_tokens = [
        record["token_usage"]["total_tokens"]
        for record in valid_records
    ]

    summary = {
        "total_questions": len(results),
        "evaluated_questions": len(valid_records),

        "input_tokens": {
            "total": sum(input_tokens),
            "average": round(statistics.mean(input_tokens), 2)
        },

        "output_tokens": {
            "total": sum(output_tokens),
            "average": round(statistics.mean(output_tokens), 2)
        },

        "total_tokens": {
            "total": sum(total_tokens),
            "average": round(statistics.mean(total_tokens), 2)
        }
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nPHASE 9.4.3 - TOKEN USAGE SUMMARY")
    print("=" * 45)
    print(json.dumps(summary, indent=4))
    print("\nSaved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
