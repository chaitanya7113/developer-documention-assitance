
import json
import re
from pathlib import Path
from collections import defaultdict

from sklearn import metrics

from rag.embeddings import create_query_embedding
from rag.query_intent import detect_query_intent
from rag.reranker import rerank_results
from services.qdrant_service import search_combined_chunks
from rich import print
from evaluation.utils import calculate_precision_at_k


DATASET_PATH = Path("evaluation/dataset.json")
TOP_K = 5

FAILED_ID =[]
def normalize_source(path):
    """Normalize documentation paths for consistent comparison."""
    if not path:
        return ""

    path = str(path).replace("\\", "/").strip()
    return Path(path).name


def extract_function_candidates(question):
    """Use the same function-name extraction as the existing API."""
    pattern = r"\b[A-Za-z_$][A-Za-z0-9_$]*[A-Z][A-Za-z0-9_$]*\b"
    return list(dict.fromkeys(re.findall(pattern, question)))


def load_dataset():
    with open(DATASET_PATH, encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("Dataset must be a JSON list.")

    if len(dataset) != 100:
        raise ValueError(
            f"Expected exactly 30 test cases, found {len(dataset)}."
        )

    ids = [item.get("id") for item in dataset]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate test case IDs found.")

    required_fields = {
        "id", "question", "expected_answer", "expected_source"
    }

    for item in dataset:
        if not required_fields.issubset(item):
            raise ValueError(
                f"Missing fields in test case ID: {item.get('id')}"
            )

        if not isinstance(item["question"], str) or not item["question"].strip():
            raise ValueError(f"Invalid question in ID: {item['id']}")

        if not isinstance(item["expected_source"], list):
            raise ValueError(
                f"expected_source must be a list in ID: {item['id']}"
            )

    return dataset


def evaluate_question(item):
    question = item["question"]
    expected_sources = {
        normalize_source(source)
        for source in item["expected_source"]
        if normalize_source(source)
    }

    # Same query processing logic as the existing API
    intent = detect_query_intent(question)
    function_names = extract_function_candidates(question)

    include_code = intent in ["code_example", "both"]

    query_vector = create_query_embedding(question)

    candidate_results = search_combined_chunks(
        query_vector=query_vector,
        function_names=function_names,
        include_code=include_code,
        limit=20,
    )

    # Keep raw top-5 reranked results.
    # Do NOT apply the API's score threshold here.
    reranked_results = rerank_results(
        question=question,
        results=candidate_results,
        top_k=TOP_K,
        prefer_code=include_code,
        function_names=function_names,
    )

        # Diagnostic output for failed test cases only
    if item["id"] in [10, 12,35, 49, 75, 82, 85]:
        print("\n" + "=" * 60)
        print(f"RETRIEVAL DIAGNOSTIC — ID {item['id']}")
        print("=" * 60)

        print("Detected Intent:", intent)
        print("Function Names:", function_names)
        print("Include Code:", include_code)
        print("Expected Sources:", sorted(expected_sources))

        # Raw combined Qdrant candidates
        candidate_sources = []

        print("\n--- RAW CANDIDATES ---")
        print("Total Candidates:", len(candidate_results))

        for index, candidate in enumerate(candidate_results, start=1):
            payload = candidate.payload or {}
            source = normalize_source(payload.get("file"))

            if source:
                candidate_sources.append(source)

            print(f"\nCandidate {index}")
            print("File:", source)
            print("Qdrant Score:", candidate.score)
            print("Chunk ID:", payload.get("chunk_id"))
            print("Section:", payload.get("section"))
            print("Has Code:", payload.get("has_code"))

        found_in_candidates = bool(
            expected_sources.intersection(candidate_sources)
        )

        print("\nExpected Source Found in Candidates:", found_in_candidates)

        # Reranked top-5
        print("\n--- RERANKED TOP 5 ---")

        for rank, result in enumerate(reranked_results, start=1):
            payload = result.get("payload") or {}

            print(f"\nRank: {rank}")
            print("File:", normalize_source(payload.get("file")))
            print("Cross Encoder Score:", result.get("cross_encoder_score"))
            print("Qdrant Score:", result.get("qdrant_score"))
            print("Chunk ID:", payload.get("chunk_id"))

        reranked_sources = [
            normalize_source((result.get("payload") or {}).get("file"))
            for result in reranked_results
        ]

        found_in_top5 = bool(expected_sources.intersection(reranked_sources))

        print("\nExpected Source Found in Reranked Top 5:", found_in_top5)
        print("=" * 60)

    retrieved_sources = []

    for result in reranked_results:
        payload = result.get("payload") or {}
        source = normalize_source(payload.get("file"))

        if source:
            retrieved_sources.append(source)

    return {
        "id": item["id"],
        "question": question,
        "expected_sources": expected_sources,
        "retrieved_sources": retrieved_sources,
        "supported": bool(expected_sources),
    }


def calculate_metrics(results):
    supported = [r for r in results if r["supported"]]
    unsupported = [r for r in results if not r["supported"]]

    if not supported:
        raise ValueError("No supported questions found.")

    accuracy_hits = 0
    recall_totals = {1: 0.0, 3: 0.0, 5: 0.0}
    precision_totals = {1: 0.0, 3: 0.0, 5: 0.0}
    reciprocal_ranks = []

    for result in supported:
        expected = result["expected_sources"]
        retrieved = result["retrieved_sources"]

        # Retrieval Accuracy: relevant source at rank 1
        if retrieved and retrieved[0] in expected:
            accuracy_hits += 1

        # Recall@K: source-level recall, counting unique files
        for k in [1, 3, 5]:
            top_k_sources = set(retrieved[:k])
            relevant_found = len(expected.intersection(top_k_sources))

            recall_totals[k] += relevant_found / len(expected)

        for k in [1, 3, 5]:
            precision_totals[k] += calculate_precision_at_k(
                retrieved,
                expected,
                k
            )

        # MRR: reciprocal rank of first relevant source
        first_relevant_rank = None

        for rank, source in enumerate(retrieved, start=1):
            if source in expected:
                first_relevant_rank = rank
                break

        reciprocal_rank = (
            1 / first_relevant_rank
            if first_relevant_rank is not None
            else 0.0
        )

        reciprocal_ranks.append(reciprocal_rank)

    total_supported = len(supported)

    return {
        "supported_questions": total_supported,
        "unsupported_questions": len(unsupported),
        "retrieval_accuracy": accuracy_hits / total_supported,
        "retrieval_accuracy_hits": accuracy_hits,
        "recall_at_1": recall_totals[1] / total_supported,
        "recall_at_3": recall_totals[3] / total_supported,
        "recall_at_5": recall_totals[5] / total_supported,
        "mrr": sum(reciprocal_ranks) / total_supported,
        "precision_at_1": precision_totals[1] / total_supported,
        "precision_at_3": precision_totals[3] / total_supported,
        "precision_at_5": precision_totals[5] / total_supported,
    }



def print_question_analysis(results):

    print("\n" + "=" * 75)
    print("INDIVIDUAL QUESTION ANALYSIS")
    print("=" * 75)

    

    for result in results:
        question_id = result["id"]

        if not result["supported"]:
            
            print(f"\nID: {question_id} | UNSUPPORTED")
            print("Question:", result["question"])
            continue

        expected = result["expected_sources"]
        retrieved = result["retrieved_sources"]

        # Find first relevant source rank
        first_relevant_rank = next(
            (
                rank
                for rank, source in enumerate(retrieved, start=1)
                if source in expected
            ),
            None
        )

        # Calculate per-question Recall@K
        recall_values = {}

        for k in [1, 3, 5]:
            top_k_sources = set(retrieved[:k])
            relevant_found = len(expected.intersection(top_k_sources))

            recall_values[k] = relevant_found / len(expected)

        reciprocal_rank = (
            1 / first_relevant_rank
            if first_relevant_rank is not None
            else 0.0
        )

        # Classify question
        if first_relevant_rank == 1:
            status = "SUCCESSFUL"
        elif first_relevant_rank is not None:
            status = "PARTIAL"
        else:
            FAILED_ID.append(question_id)            
            status = "FAILED"

        print(f"\nID: {question_id} | {status}")
        print("Question:", result["question"])
        print("Expected Sources:", sorted(expected))

        print("Retrieved Top 5:")
        for rank, source in enumerate(retrieved, start=1):
            marker = " <-- RELEVANT" if source in expected else ""
            print(f"  Rank {rank}: {source}{marker}")

        print("First Relevant Rank:", first_relevant_rank or "Not Found")
        print(f"Recall@1: {recall_values[1]:.2f}")
        print(f"Recall@3: {recall_values[3]:.2f}")
        print(f"Recall@5: {recall_values[5]:.2f}")
        
        print(f"Reciprocal Rank: {reciprocal_rank:.4f}")

    print("\n" + "=" * 75)



def main():
    dataset = load_dataset()

    print("Dataset validation successful.")
    print("Total test cases:", len(dataset))
    print("Unique IDs:", len({item["id"] for item in dataset}))

    results = []

    for item in dataset:
        print(f"\nEvaluating test case {item['id']}: {item['question']}")

        result = evaluate_question(item)
        results.append(result)

        if result["supported"]:
            print("Expected:", sorted(result["expected_sources"]))
            print("Retrieved:", result["retrieved_sources"])
        else:
            print("Unsupported question: evaluated separately.")

    print_question_analysis(results)

    metrics = calculate_metrics(results)

    print("\n" + "=" * 55)
    print("PHASE 9.2 — RETRIEVAL EVALUATION RESULTS")
    print("=" * 55)

    print(
        f"Supported questions: "
        f"{metrics['supported_questions']}"
    )
    print(
        f"Unsupported questions: "
        f"{metrics['unsupported_questions']}"
    )

    print(
        f"\nRetrieval Accuracy: "
        f"{metrics['retrieval_accuracy_hits']}/"
        f"{metrics['supported_questions']} "
        f"({metrics['retrieval_accuracy'] * 100:.2f}%)"
    )

    print(f"Recall@1: {metrics['recall_at_1'] * 100:.2f}%")
    print(f"Recall@3: {metrics['recall_at_3'] * 100:.2f}%")
    print(f"Recall@5: {metrics['recall_at_5'] * 100:.2f}%")
    print(f"Precision@1: {metrics['precision_at_1'] * 100:.2f}%")
    print(f"Precision@3: {metrics['precision_at_3'] * 100:.2f}%")
    print(f"Precision@5: {metrics['precision_at_5'] * 100:.2f}%")

    print(f"MRR: {metrics['mrr']:.4f}")
    print("=" * 55)


if __name__ == "__main__":
    main()
    print(f"[red] FAILED IDs: {FAILED_ID} [/red]")
    
