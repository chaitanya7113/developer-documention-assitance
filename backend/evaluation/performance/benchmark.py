
import json
import re
from pathlib import Path

from evaluation.performance.latency import LatencyTracker

from rag.query_intent import detect_query_intent
from rag.embeddings import create_query_embedding
from services.qdrant_service import search_combined_chunks
from rag.reranker import rerank_results
from rag.context_builder import build_context
from rag.generator import generate_answer
from rag.citation_builder import build_citations


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR.parent / "dataset.json"
OUTPUT_PATH = BASE_DIR / "latency_results.json"

RERANKER_THRESHOLD = 1.0
RERANKER_TOP_K = 10

FALLBACK_ANSWER = (
    "I couldn't find the answer in the provided documentation."
)


def extract_function_candidates(question):
    pattern = r"\b[A-Za-z_$][A-Za-z0-9_$]*[A-Z][A-Za-z0-9_$]*\b"
    return list(dict.fromkeys(re.findall(pattern, question)))


def benchmark_single_question(test_case):

    question = test_case["question"]
    tracker = LatencyTracker()

    # 1. Intent detection
    query_intent = tracker.measure(
        "intent_detection",
        detect_query_intent,
        question
    )

    # 2. Embedding generation
    query_vector = tracker.measure(
        "embedding",
        create_query_embedding,
        question
    )

    # 3. Function candidate extraction
    function_names = extract_function_candidates(question)

    include_code = query_intent in ["code_example", "both"]

    # 4. Combined Qdrant retrieval
    candidate_results = tracker.measure(
        "retrieval",
        search_combined_chunks,
        query_vector=query_vector,
        function_names=function_names,
        include_code=include_code,
        limit=20,
        metadata_filters={}
    )

    # 5. CrossEncoder reranking
    final_results = tracker.measure(
        "reranking",
        rerank_results,
        question=question,
        results=candidate_results,
        top_k=RERANKER_TOP_K,
        prefer_code=include_code,
        function_names=function_names
    )

    # 6. Apply production threshold
    final_results = [
        result for result in final_results
        if result["score"] >= RERANKER_THRESHOLD
    ]

    token_usage = {
    "input_tokens": 0,
    "output_tokens": 0,
    "total_tokens": 0
    }

    # 7. Context building and LLM generation
    if final_results:

        context = tracker.measure(
            "context_building",
            build_context,
            final_results
        )

        generation_result = tracker.measure(
            "llm_generation",
            generate_answer,
            question,
            context,
            return_usage=True
        )

        answer = generation_result["answer"]
        token_usage = generation_result["token_usage"]


        citations = tracker.measure(
            "citation_building",
            build_citations,
            final_results
        )

    else:
        context = ""
        answer = FALLBACK_ANSWER
        citations = []

    return {
        "id": test_case["id"],
        "question": question,
        "intent": query_intent,
        "candidate_count": len(candidate_results),
        "reranked_count": len(final_results),
        "answer_length": len(answer),
        "citation_count": len(citations),
        "latency_ms": tracker.get_results(),
        "measured_stage_total_ms": tracker.get_total_latency(),
        "token_usage": token_usage
    }


def main():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    results = []

    print("Total questions:", len(dataset))
    print("Starting Phase 9.4 latency benchmark...\n")

    for index, test_case in enumerate(dataset, start=1):

        print(
            f"[{index}/{len(dataset)}] "
            f"Benchmarking ID: {test_case['id']}"
        )

        try:
            result = benchmark_single_question(test_case)
            results.append(result)

            print("Latency:", result["latency_ms"])
            print(
                "Measured Stage Total:",
                result["measured_stage_total_ms"],
                "ms"
            )

        except Exception as error:

            results.append({
                "id": test_case["id"],
                "question": test_case["question"],
                "error": str(error)
            })

            print("ERROR:", str(error))

        print("-" * 50)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nLatency benchmark completed.")
    print("Successful records:", sum(
        1 for record in results if "error" not in record
    ))
    print("Failed records:", sum(
        1 for record in results if "error" in record
    ))
    print("Results saved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
