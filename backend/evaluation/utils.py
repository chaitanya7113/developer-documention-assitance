def calculate_precision_at_k(retrieved_sources, expected_sources, k):
    retrieved = set(retrieved_sources[:k])
    expected = set(expected_sources)

    relevant_retrieved = retrieved.intersection(expected)

    return len(relevant_retrieved) / k