
import json
import re
from pathlib import Path

from rag.embeddings import create_query_embedding
from services.qdrant_service import search_combined_chunks
from rag.reranker import rerank_results
from rag.context_builder import build_context
from rag.generator import generate_answer
from rag.citation_builder import build_citations
from rag.query_intent import detect_query_intent


BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "dataset.json"
OUTPUT_PATH = Path(__file__).resolve().parent / "results.jsonl"

RERANKER_THRESHOLD = 1.0

FALLBACK_ANSWER = (
    "I couldn't find the answer in the provided documentation."
)


def extract_function_candidates(question):
    pattern = r"\b[A-Za-z_$][A-Za-z0-9_$]*[A-Z][A-Za-z0-9_$]*\b"
    return list(dict.fromkeys(re.findall(pattern, question)))


def collect_single_result(test_case):
    question = test_case["question"]

    # 1. Detect query intent
    query_intent = detect_query_intent(question)

    # 2. Generate query embedding
    query_vector = create_query_embedding(question)

    # 3. Extract function candidates
    function_names = extract_function_candidates(question)

    # 4. Decide whether code retrieval is required
    include_code = query_intent in [
        "code_example",
        "both",
    ]

    # 5. Combined retrieval
    candidate_results = search_combined_chunks(
        query_vector=query_vector,
        function_names=function_names,
        include_code=include_code,
        limit=20,
        metadata_filters={},
    )

    # 6. Reranking
    final_results = rerank_results(
        question=question,
        results=candidate_results,
        top_k=5,
        prefer_code=include_code,
        function_names=function_names,
    )

    # 7. Apply the same threshold as the API
    final_results = [
        result
        for result in final_results
        if result["score"] >= RERANKER_THRESHOLD
    ]

    # 8. Build citations from threshold-filtered results
    citations = build_citations(final_results)

    # 9. Build context and generate answer
    if not final_results:
        context = ""
        answer = FALLBACK_ANSWER
        citations = []
    else:
        context = build_context(final_results)
        answer = generate_answer(question, context)

    # 10. Return evaluation record
    return {
        "id": test_case["id"],
        "question": question,
        "expected_answer": test_case["expected_answer"],
        "expected_source": test_case["expected_source"],
        "generated_answer": answer,
        "retrieved_context": context,
        "citations": citations,
    }


def main():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    print("Total test cases:", len(dataset))
    print("Starting answer quality data collection...\n")

    # Start a fresh output file for this run.
    with open(OUTPUT_PATH, "w", encoding="utf-8") as output_file:

        for index, test_case in enumerate(dataset, start=1):
            print(
                f"[{index}/{len(dataset)}] "
                f"Processing ID: {test_case['id']}"
            )

            result = collect_single_result(test_case)

            output_file.write(
                json.dumps(result, ensure_ascii=False) + "\n"
            )

            # Save each completed record immediately.
            output_file.flush()

            print("Completed ID:", test_case["id"])
            print("Answer length:", len(result["generated_answer"]))
            print("Context length:", len(result["retrieved_context"]))
            print("Citations:", len(result["citations"]))
            print("-" * 50)

    print("\nData collection completed.")
    print("Results saved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
