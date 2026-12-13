
import json
import re

from rag.generator import llm


FALLBACK_ANSWER = (
    "I couldn't find the answer in the provided documentation."
)


def extract_context_files(retrieved_context):
    """
    Extract source file paths from the exact context sent to the LLM.
    """
    return set(
        re.findall(
            r"(?m)^File:\s*(.+?)\s*$",
            retrieved_context or "",
        )
    )


def validate_citations(citations, retrieved_context):
    """
    Perform deterministic citation validation.
    """
    context_files = extract_context_files(retrieved_context)

    invalid_citations = []
    citations_not_in_context = []

    for citation in citations:
        if not isinstance(citation, dict):
            invalid_citations.append(citation)
            continue

        required_fields = ["title", "file", "section", "url"]

        missing_fields = [
            field
            for field in required_fields
            if not citation.get(field)
        ]

        url = citation.get("url", "")

        valid_url = (
            isinstance(url, str)
            and url.startswith(("http://", "https://"))
        )

        if missing_fields or not valid_url:
            invalid_citations.append({
                "citation": citation,
                "missing_fields": missing_fields,
                "valid_url": valid_url,
            })
            continue

        if citation["file"] not in context_files:
            citations_not_in_context.append(citation)

    return {
        "invalid_citations": invalid_citations,
        "citations_not_in_context": citations_not_in_context,
        "context_files": sorted(context_files),
    }


def evaluate_citation_correctness(
    question,
    generated_answer,
    retrieved_context,
    citations,
):
    """
    Evaluate citation correctness using deterministic checks
    and an LLM judge.
    """

    if not isinstance(citations, list):
        citations = []

    validation = validate_citations(
        citations,
        retrieved_context,
    )

    # Empty context + fallback answer is a valid no-answer case.
    if (
        not retrieved_context.strip()
        and not citations
        and FALLBACK_ANSWER.lower() in generated_answer.lower()
    ):
        return {
            "citation_correctness_score": 5,
            "citation_category": "correct",
            "invalid_citations": [],
            "citations_not_in_context": [],
            "unsupported_citations": [],
            "citation_reason": (
                "No documentation context was available. "
                "The system correctly returned its fallback answer "
                "without generating citations."
            ),
        }

    prompt = f"""
You are an expert evaluator for a RAG-based
Developer Documentation Assistant.

Evaluate citation correctness.

QUESTION:
{question}

GENERATED ANSWER:
{generated_answer}

RETRIEVED CONTEXT:
{retrieved_context}

GENERATED CITATIONS:
{json.dumps(citations, ensure_ascii=False, indent=2)}

RULES:

1. Evaluate whether the provided citations support
   the factual claims in the generated answer.

2. Use only the retrieved context as evidence.

3. Do not use outside knowledge.

4. A citation is not correct merely because its file
   appears in the retrieved context.

5. Check whether the cited documentation content
   actually supports the answer.

6. If the answer contains factual claims but has no
   citations, consider this a citation issue.

7. If the answer correctly says that documentation
   could not be found and has no citations, consider
   it correct.

8. Do not evaluate answer relevance or general
   faithfulness. Evaluate citation support only.

SCORING:

5 = All citations correctly support the answer.
4 = Citations are mostly correct with a minor issue.
3 = Citations partially support the answer.
2 = Several citations are incorrect or unsupported.
1 = Most citations do not support the answer.
0 = Citations are completely incorrect or misleading.

Return ONLY valid JSON:

{{
    "score": 0,
    "unsupported_citations": [],
    "reason": "Short explanation"
}}
"""

    response = llm.invoke(prompt)

    result = json.loads(response.content)

    score = max(0, min(5, int(result["score"])))

    # Invalid or out-of-context citations cannot receive
    # a high correctness score.
    if (
        validation["invalid_citations"]
        or validation["citations_not_in_context"]
    ):
        score = min(score, 2)

    if score >= 4:
        category = "correct"
    elif score == 3:
        category = "partially_correct"
    else:
        category = "incorrect"

    return {
        "citation_correctness_score": score,
        "citation_category": category,
        "invalid_citations": validation["invalid_citations"],
        "citations_not_in_context": (
            validation["citations_not_in_context"]
        ),
        "unsupported_citations": (
            result.get("unsupported_citations", [])
        ),
        "citation_reason": result.get("reason", ""),
    }
