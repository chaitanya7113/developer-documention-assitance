
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "token_summary.json"
OUTPUT_PATH = BASE_DIR / "cost_summary.json"

# GPT-4o-mini standard pricing per 1 million tokens
INPUT_PRICE = 0.15
OUTPUT_PRICE = 0.60

MILLION = 1_000_000


def main():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    total_input_tokens = data["input_tokens"]["total"]
    total_output_tokens = data["output_tokens"]["total"]
    total_questions = data["evaluated_questions"]

    input_cost = (
        total_input_tokens * INPUT_PRICE / MILLION
    )

    output_cost = (
        total_output_tokens * OUTPUT_PRICE / MILLION
    )

    total_cost = input_cost + output_cost

    summary = {
        "model": "gpt-4o-mini",
        "pricing_currency": "USD",
        "pricing_per_1m_tokens": {
            "input": INPUT_PRICE,
            "output": OUTPUT_PRICE
        },
        "total_questions": total_questions,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "input_cost_usd": round(input_cost, 8),
        "output_cost_usd": round(output_cost, 8),
        "total_cost_usd": round(total_cost, 8),
        "average_cost_per_question_usd": round(
            total_cost / total_questions, 8
        )
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nPHASE 9.4.4 - API COST SUMMARY")
    print("=" * 45)
    print(json.dumps(summary, indent=4))
    print("\nSaved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
