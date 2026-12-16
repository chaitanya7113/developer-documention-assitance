
import json
from pathlib import Path

from evaluation.answer_quality.faithfulness import (
    evaluate_faithfulness
)
from evaluation.answer_quality.run_evaluation import (
    calculate_summary
)


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "results.jsonl"
OUTPUT_PATH = BASE_DIR / "evaluation_results.json"

TARGET_ID = 42


def main():

    # Load original evaluation inputs
    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        dataset = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    # Load existing evaluation results
    with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
        output = json.load(file)

    # Find ID 42 in both files
    source_record = next(
        record for record in dataset
        if record["id"] == TARGET_ID
    )

    evaluation_record = next(
        record for record in output["results"]
        if record["id"] == TARGET_ID
    )

    print(f"Repairing Faithfulness for ID: {TARGET_ID}")

    # Evaluate only Faithfulness
    faithfulness_result = evaluate_faithfulness(
        source_record["question"],
        source_record["generated_answer"],
        source_record["retrieved_context"]
    )

    # Update only the Faithfulness result
    evaluation_record["faithfulness"] = faithfulness_result

    # Remove previous Faithfulness error, if present
    evaluation_record.pop("faithfulness_error", None)

    # Recalculate summary using all existing results
    summary = calculate_summary(output["results"])

    output["summary"] = summary

    # Save updated results
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nID 42 Faithfulness Updated:")
    print(json.dumps(faithfulness_result, indent=4))

    print("\nUpdated Summary:")
    print(json.dumps(summary, indent=4))

    print("\nSaved:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
