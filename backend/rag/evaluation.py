import re

from rag.embeddings import create_query_embedding
from rag.query_intent import detect_query_intent
from rag.reranker import model, build_reranker_document
from services.qdrant_service import search_combined_chunks


# --------------------------------------------------
# TEST CASES
# --------------------------------------------------

TEST_CASES = [
    {
        "question": "Show me a useEffect cleanup function example.",
        "expected_sections": [
            "Step 3: Add cleanup if needed",
            "My cleanup logic runs even though my component didn't unmount",
            "Fetching data",
            "Subscribing to events",
        ],
        "expects_code": True,
    },
    {
        "question": "How do I clean up an event listener in React?",
        "expected_sections": [
            "Subscribing to events",
            "Adding event listeners without a wrapper element",
            "removeEventListener(type, listener, options?)",
        ],
        "expects_code": True,
    },
    {
        "question": "Why does React run the useEffect cleanup function before the component unmounts?",
        "expected_sections": [
            "My cleanup logic runs even though my component didn't unmount",
        ],
        "expects_code": False,
    },
]


# --------------------------------------------------
# QUERY HELPERS
# --------------------------------------------------

def extract_function_candidates(question):
    """Extract camelCase identifiers such as useEffect from a query."""
    pattern = r"\b[A-Za-z_$][A-Za-z0-9_$]*[A-Z][A-Za-z0-9_$]*\b"
    return list(dict.fromkeys(re.findall(pattern, question)))


# --------------------------------------------------
# RERANKING EXPERIMENTS
# --------------------------------------------------

def rank_documents(question, results, metadata_mode="content"):
    """
    Compare three document representations:
    content, section + content, and file + section + content.
    """
    pairs = []

    for result in results:
        payload = result.payload or {}
        content = payload.get("content") or ""
        section = payload.get("section") or ""

        if metadata_mode == "content":
            document = content
        elif metadata_mode == "section":
            document = (
                f"Documentation section: {section}\n\n"
                f"Documentation content:\n{content}"
            )
        elif metadata_mode == "full_metadata":
            document = build_reranker_document(payload)
        else:
            raise ValueError(f"Unknown metadata mode: {metadata_mode}")

        pairs.append((question, document))

    if not pairs:
        return []

    scores = model.predict(pairs)

    ranked = [
        {
            "score": float(score),
            "payload": result.payload or {},
        }
        for result, score in zip(results, scores)
    ]
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked


# --------------------------------------------------
# METRICS
# --------------------------------------------------

def calculate_metrics(ranked_results, expected_sections, expects_code=False):
    expected = [section.lower() for section in expected_sections]
    relevant_rank = None
    relevant_code_rank = None

    for rank, result in enumerate(ranked_results, start=1):
        payload = result["payload"]
        section = (payload.get("section") or "").lower()
        has_code = bool(payload.get("has_code", False))

        is_relevant = any(target in section for target in expected)

        if is_relevant and relevant_rank is None:
            relevant_rank = rank

        if (
            expects_code
            and is_relevant
            and has_code
            and relevant_code_rank is None
        ):
            relevant_code_rank = rank

    return {
        "top_1": relevant_rank == 1,
        "top_3": relevant_rank is not None and relevant_rank <= 3,
        "reciprocal_rank": 1 / relevant_rank if relevant_rank else 0.0,
        "relevant_rank": relevant_rank,
        "code_top_1": relevant_code_rank == 1 if expects_code else None,
        "code_top_3": (
            relevant_code_rank is not None and relevant_code_rank <= 3
            if expects_code else None
        ),
        "code_rank": relevant_code_rank,
    }


def print_top_results(name, ranked_results, top_k=5):
    print(f"\n--- {name} TOP {top_k} ---")
    for rank, result in enumerate(ranked_results[:top_k], start=1):
        payload = result["payload"]
        print(
            f"{rank}. Section: {payload.get('section')} | "
            f"Has code: {payload.get('has_code', False)} | "
            f"Score: {result['score']:.3f}"
        )


def inspect_retrieved_chunks(candidates, top_k=10):
    print("\n" + "=" * 70)
    print("RAW RETRIEVED CHUNK INSPECTION")
    print("=" * 70)

    for index, point in enumerate(candidates[:top_k], start=1):
        payload = point.payload or {}

        content = payload.get("content") or ""

        print(f"\nResult: {index}")
        print(f"Qdrant ID: {point.id}")
        print(f"File: {payload.get('file')}")
        print(f"Section: {payload.get('section')}")
        print(f"Chunk ID: {payload.get('chunk_id')}")
        print(f"Has Code: {payload.get('has_code')}")
        print(f"Content Length: {len(content)}")
        print(f"Content Preview:\n{content[:300]}")
        print("-" * 70)


def compare_same_section_chunks(candidates):
    print("\n--- SAME SECTION CHUNK COMPARISON ---")

    matching = []

    for point in candidates:
        payload = point.payload or {}

        if (
            payload.get("section")
            == "Adding event listeners without a wrapper element"
        ):
            matching.append(point)

    for i in range(len(matching)):
        for j in range(i + 1, len(matching)):
            first = matching[i]
            second = matching[j]

            first_payload = first.payload or {}
            second_payload = second.payload or {}

            first_content = first_payload.get("content") or ""
            second_content = second_payload.get("content") or ""

            first_words = set(first_content.lower().split())
            second_words = set(second_content.lower().split())

            union = first_words | second_words
            intersection = first_words & second_words

            similarity = (
                len(intersection) / len(union)
                if union else 0
            )

            print("\nChunk 1:", first_payload.get("chunk_id"))
            print("Chunk 2:", second_payload.get("chunk_id"))
            print(f"Word-set similarity: {similarity:.2%}")


def check_duplicate_ids(candidates):
    print("\n--- DUPLICATE ID CHECK ---")

    qdrant_ids = [str(point.id) for point in candidates]

    chunk_ids = [
        (point.payload or {}).get("chunk_id")
        for point in candidates
    ]

    duplicate_qdrant_ids = {
        item for item in qdrant_ids
        if qdrant_ids.count(item) > 1
    }

    valid_chunk_ids = [
        item for item in chunk_ids if item is not None
    ]

    duplicate_chunk_ids = {
        item for item in valid_chunk_ids
        if valid_chunk_ids.count(item) > 1
    }

    print("Total candidates:", len(candidates))
    print("Unique Qdrant IDs:", len(set(qdrant_ids)))
    print("Duplicate Qdrant IDs:", duplicate_qdrant_ids)

    print("Total chunk IDs:", len(valid_chunk_ids))
    print("Unique chunk IDs:", len(set(valid_chunk_ids)))
    print("Duplicate chunk IDs:", duplicate_chunk_ids)


def print_aggregate_metrics(name, metrics):
    if not metrics:
        print(f"\n{name}: No metrics to report.")
        return

    total = len(metrics)
    top_1 = sum(metric["top_1"] for metric in metrics) / total
    top_3 = sum(metric["top_3"] for metric in metrics) / total
    mrr = sum(metric["reciprocal_rank"] for metric in metrics) / total

    print(f"\n{name}")
    print(f"Top-1 Accuracy: {top_1:.2%}")
    print(f"Top-3 Accuracy: {top_3:.2%}")
    print(f"MRR: {mrr:.3f}")

    code_metrics = [
        metric for metric in metrics if metric["code_top_1"] is not None
    ]
    if code_metrics:
        code_total = len(code_metrics)
        code_top_1 = sum(m["code_top_1"] for m in code_metrics) / code_total
        code_top_3 = sum(m["code_top_3"] for m in code_metrics) / code_total
        print(f"Code Top-1 Accuracy: {code_top_1:.2%}")
        print(f"Code Top-3 Accuracy: {code_top_3:.2%}")


# --------------------------------------------------
# MAIN EVALUATION
# --------------------------------------------------

def evaluate():
    metrics_by_approach = {
        "BASELINE": [],
        "SECTION-AWARE": [],
        "FULL METADATA": [],
    }

    for test in TEST_CASES:
        question = test["question"]
        expected_sections = test["expected_sections"]
        expects_code = test.get("expects_code", False)

        print("\n" + "=" * 70)
        print("QUESTION:", question)
        print("EXPECTS CODE:", expects_code)

        query_vector = create_query_embedding(question)
        query_intent = detect_query_intent(question)
        function_names = extract_function_candidates(question)

        # Keep the application's current intent-based retrieval behavior.
        include_code = query_intent in ("code_example", "both")

        print("Detected Intent:", query_intent)
        print("Function Names:", function_names)
        print("Include Code:", include_code)

        if expects_code and not include_code:
            print(
                "WARNING: This test expects code, but intent detection did not "
                "enable code retrieval. Review query_intent.py separately."
            )

        candidates = search_combined_chunks(
            query_vector=query_vector,
            function_names=function_names,
            include_code=include_code,
            limit=20,
            metadata_filters={},
        )
        print("Retrieved Candidates:", len(candidates))

        if "event listener" in question.lower():
            inspect_retrieved_chunks(candidates, top_k=10)

        if "event listener" in question.lower():
            compare_same_section_chunks(candidates)

        if "event listener" in question.lower():
            check_duplicate_ids(candidates)

        retrieved_sections = [
            (point.payload or {}).get("section") or ""
            for point in candidates
        ]
        expected_found = any(
            target.lower() in section.lower()
            for target in expected_sections
            for section in retrieved_sections
        )
        print("Expected Section Retrieved:", expected_found)

        approaches = (
            ("BASELINE", "content"),
            ("SECTION-AWARE", "section"),
            ("FULL METADATA", "full_metadata"),
        )

        for name, mode in approaches:
            ranked_results = rank_documents(
                question,
                candidates,
                metadata_mode=mode,
            )
            metrics = calculate_metrics(
                ranked_results,
                expected_sections,
                expects_code=expects_code,
            )

            # Exactly one append per approach per test case.
            metrics_by_approach[name].append(metrics)

            print_top_results(name, ranked_results)
            print(f"{name} METRICS:", metrics)

    print("\n" + "=" * 70)
    print("FINAL EVALUATION")

    expected_count = len(TEST_CASES)
    for name, metrics in metrics_by_approach.items():
        if len(metrics) != expected_count:
            raise RuntimeError(
                f"{name} has {len(metrics)} metric records; "
                f"expected {expected_count}. Check the evaluation loop."
            )
        print_aggregate_metrics(name, metrics)


if __name__ == "__main__":
    evaluate()
