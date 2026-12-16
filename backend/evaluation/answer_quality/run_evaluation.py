
import json
from pathlib import Path

from evaluation.answer_quality.answer_relevance import (
    evaluate_answer_relevance
)
from evaluation.answer_quality.faithfulness import (
    evaluate_faithfulness
)
from evaluation.answer_quality.citation_correctness import (
    evaluate_citation_correctness
)


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "results.jsonl"
OUTPUT_PATH = BASE_DIR / "evaluation_results.json"


def evaluate_single_record(record):

    question = record["question"]
    expected_answer = record["expected_answer"]
    generated_answer = record["generated_answer"]
    retrieved_context = record["retrieved_context"]
    citations = record["citations"]

    result = {
        "id": record["id"],
        "question": question
    }

    # 1. Answer Relevance
    try:
        result["answer_relevance"] = (
            evaluate_answer_relevance(
                question,
                expected_answer,
                generated_answer
            )
        )
    except Exception as error:
        result["answer_relevance_error"] = str(error)

    # 2. Faithfulness
    try:
        result["faithfulness"] = (
            evaluate_faithfulness(
                question,
                generated_answer,
                retrieved_context
            )
        )
    except Exception as error:
        result["faithfulness_error"] = str(error)

    # 3. Citation Correctness
    try:
        result["citation_correctness"] = (
            evaluate_citation_correctness(
                question,
                generated_answer,
                retrieved_context,
                citations
            )
        )
    except Exception as error:
        result["citation_correctness_error"] = str(error)

    return result


def calculate_summary(results):

    relevance_scores = []
    faithfulness_scores = []
    citation_scores = []

    for record in results:

        if "answer_relevance" in record:
            relevance_scores.append(
                record["answer_relevance"]["relevance_score"]
            )

        if "faithfulness" in record:
            faithfulness_scores.append(
                record["faithfulness"]["faithfulness_score"]
            )

        if "citation_correctness" in record:
            citation_scores.append(
                record["citation_correctness"][
                    "citation_correctness_score"
                ]
            )

    def average(scores):
        if not scores:
            return 0
        return round(sum(scores) / len(scores), 2)

    return {
        "total_records": len(results),

        "answer_relevance": {
            "evaluated": len(relevance_scores),
            "average_score": average(relevance_scores)
        },

        "faithfulness": {
            "evaluated": len(faithfulness_scores),
            "average_score": average(faithfulness_scores)
        },

        "citation_correctness": {
            "evaluated": len(citation_scores),
            "average_score": average(citation_scores)
        }
    }


def main():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_PATH}"
        )

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        dataset = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    print("Total records:", len(dataset))
    print("\nStarting Phase 9.3 evaluation...\n")

    results = []

    for index, record in enumerate(dataset, start=1):

        print(
            f"[{index}/{len(dataset)}] "
            f"Evaluating ID: {record['id']}"
        )

        evaluation = evaluate_single_record(record)
        results.append(evaluation)

        print("Relevance:",
              evaluation.get("answer_relevance", {}).get(
                  "relevance_score", "ERROR"
              ))

        print("Faithfulness:",
              evaluation.get("faithfulness", {}).get(
                  "faithfulness_score", "ERROR"
              ))

        print("Citation:",
              evaluation.get("citation_correctness", {}).get(
                  "citation_correctness_score", "ERROR"
              ))

        print("-" * 50)

    summary = calculate_summary(results)

    output = {
        "summary": summary,
        "results": results
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nPHASE 9.3 EVALUATION SUMMARY")
    print("=" * 45)
    print(json.dumps(summary, indent=4))
    print("\nResults saved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
