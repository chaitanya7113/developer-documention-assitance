
import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "evaluation_results.json"
OUTPUT_PATH = BASE_DIR / "PHASE_9_3_REPORT.md"


def load_evaluation_results():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Evaluation results not found: {INPUT_PATH}"
        )

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def generate_report(data):

    summary = data["summary"]
    results = data["results"]

    relevance = summary["answer_relevance"]
    faithfulness = summary["faithfulness"]
    citation = summary["citation_correctness"]

    # Calculate category distributions
    relevance_categories = {}
    citation_categories = {}

    for record in results:

        relevance_result = record.get("answer_relevance", {})
        category = relevance_result.get("relevance_category")

        if category:
            relevance_categories[category] = (
                relevance_categories.get(category, 0) + 1
            )

        citation_result = record.get("citation_correctness", {})
        category = citation_result.get("citation_category")

        if category:
            citation_categories[category] = (
                citation_categories.get(category, 0) + 1
            )

    # Find evaluation errors
    error_records = []

    for record in results:

        errors = [
            key for key in record
            if key.endswith("_error")
        ]

        if errors:
            error_records.append({
                "id": record["id"],
                "errors": errors
            })

    report = f"""# Phase 9.3 — Answer Quality Evaluation Report

## 1. Objective

The objective of Phase 9.3 is to evaluate the answer quality
of the RAG-based Developer Documentation Assistant.

The evaluation focuses on three metrics:

- Answer Relevance
- Faithfulness
- Citation Correctness

The purpose is to determine whether generated answers address
the user's question, remain supported by retrieved documentation,
and provide correct citations.

## 2. Evaluation Dataset

| Parameter | Value |
|---|---:|
| Total evaluation records | {summary["total_records"]} |
| Answer Relevance evaluated | {relevance["evaluated"]} |
| Faithfulness evaluated | {faithfulness["evaluated"]} |
| Citation Correctness evaluated | {citation["evaluated"]} |

The evaluation uses the existing answer-quality dataset outputs
stored in `results.jsonl`.

The generated answers, retrieved context, and citation objects
are evaluated without changing the production RAG pipeline.

## 3. Evaluation Methodology

### 3.1 Answer Relevance

Answer Relevance measures how directly and completely the
generated answer addresses the original question.

The evaluator compares:

- User question
- Expected answer
- Generated answer

Scores are assigned on a scale of 0 to 5.

### 3.2 Faithfulness

Faithfulness measures whether factual claims in the generated
answer are supported by the actual retrieved context passed
to the LLM.

The evaluator checks:

- Whether claims are supported by retrieved documentation.
- Whether unsupported information is introduced.
- Whether the answer contradicts the retrieved context.

Scores are assigned on a scale of 0 to 5.

### 3.3 Citation Correctness

Citation Correctness measures whether generated citations
are valid and support the claims made in the answer.

The evaluator checks:

- Citation structure and required fields.
- Citation URL validity.
- Whether cited files are present in retrieved context.
- Whether citations semantically support the answer claims.

Scores are assigned on a scale of 0 to 5.

## 4. Evaluation Results

| Metric | Evaluated Records | Average Score |
|---|---:|---:|
| Answer Relevance | {relevance["evaluated"]} | {relevance["average_score"]}/5 |
| Faithfulness | {faithfulness["evaluated"]} | {faithfulness["average_score"]}/5 |
| Citation Correctness | {citation["evaluated"]} | {citation["average_score"]}/5 |

### 4.1 Answer Relevance Distribution

| Category | Count |
|---|---:|
"""

    for category, count in sorted(relevance_categories.items()):
        report += f"| {category} | {count} |\n"

    report += """
### 4.2 Citation Correctness Distribution

| Category | Count |
|---|---:|
"""

    for category, count in sorted(citation_categories.items()):
        report += f"| {category} | {count} |\n"

    report += f"""
## 5. Key Findings

1. Answer Relevance achieved an average score of
   **{relevance["average_score"]}/5**, indicating that the
   generated answers generally address the questions.

2. Faithfulness achieved an average score of
   **{faithfulness["average_score"]}/5**, indicating that
   generated answers are generally supported by retrieved context.

3. Citation Correctness achieved an average score of
   **{citation["average_score"]}/5**. This is the lowest of
   the three average scores and indicates that citation support
   deserves further attention.

4. All three metrics have evaluation results for
   {summary["total_records"]} records.

## 6. Evaluation Errors

Total records containing evaluator errors: {len(error_records)}

"""

    if error_records:
        report += "| Record ID | Errors |\n|---|---|\n"

        for record in error_records:
            report += (
                f'| {record["id"]} | '
                f'{", ".join(record["errors"])} |\n'
            )
    else:
        report += "No evaluator errors were recorded.\n"

    report += """
## 7. Limitations

- The evaluation uses automated LLM-based judges for answer
  relevance, faithfulness, and semantic citation support.
- Evaluation scores may contain judge-model subjectivity.
- A valid citation URL does not automatically mean that the
  cited documentation supports the associated claim.
- The evaluation results reflect the captured generated answers
  and retrieved contexts; they do not independently prove that
  every possible user query will receive a correct answer.
- These scores should be interpreted as evaluation indicators,
  not absolute guarantees of answer quality.

## 8. Conclusion

Phase 9.3 evaluated the answer quality of the RAG-based
Developer Documentation Assistant using three metrics:

- Answer Relevance
- Faithfulness
- Citation Correctness

The evaluation covered all available records, with the following
average scores:

- Answer Relevance: {relevance["average_score"]}/5
- Faithfulness: {faithfulness["average_score"]}/5
- Citation Correctness: {citation["average_score"]}/5

The results indicate that generated answers generally address
the questions and remain supported by retrieved documentation.
Citation correctness has the lowest average score and is an
area for further improvement.

**Phase 9.3 evaluation and reporting are complete.**

---

Report generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

    return report


def main():

    data = load_evaluation_results()

    report = generate_report(data)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        file.write(report)

    print("=" * 50)
    print("PHASE 9.3 REPORT GENERATED")
    print("=" * 50)

    print("Total records:", data["summary"]["total_records"])
    print("Output file:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
