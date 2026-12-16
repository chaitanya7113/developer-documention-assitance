
import json

from rag.generator import llm
from pydantic import BaseModel, Field


class FaithfulnessEvaluation(BaseModel):
    score: int = Field(ge=0, le=5)
    reason: str
    unsupported_claims: list[str]

def evaluate_faithfulness(question, generated_answer, retrieved_context):
    """
    Evaluate whether the generated answer is supported
    by the retrieved documentation context.
    """

    prompt = f"""
You are an impartial evaluator for a RAG-based
developer documentation assistant.

Evaluate the faithfulness of the generated answer
using ONLY the retrieved documentation context.

Evaluation criteria:
- 5: All factual claims are supported by the context.
- 4: Mostly supported, with a minor unsupported detail.
- 3: Partially supported, with some unsupported claims.
- 2: Several claims are not supported by the context.
- 1: Most claims are unsupported by the context.
- 0: The answer is completely unsupported or contradicts the context.

Important rules:
1. Treat the retrieved context as the only source of truth.
2. Do not use outside knowledge to justify claims.
3. Do not compare the answer with an expected answer.
4. Do not penalize different wording if the meaning is supported.
5. Identify factual claims that are not supported by the context.
6. If the context is empty and the answer correctly says
   that the answer could not be found, give score 5.
7. Do not evaluate answer relevance or citation correctness.

Question:
{question}

Retrieved Documentation Context:
<context>
{retrieved_context}
</context>

Generated Answer:
{generated_answer}

Return ONLY valid JSON in this format:
{{
    "score": 0,
    "reason": "Short explanation",
    "unsupported_claims": []
}}
"""

    structured_llm = llm.with_structured_output(
    FaithfulnessEvaluation
)

    result = structured_llm.invoke(prompt)

    result = result.model_dump()
    print("\nFAITHFULNESS RAW LLM RESPONSE:")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    score = result.get("score")
    reason = result.get("reason")
    unsupported_claims = result.get("unsupported_claims")

    if not isinstance(score, int) or not 0 <= score <= 5:
        raise ValueError(f"Invalid faithfulness score: {score}")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid faithfulness reason.")

    if not isinstance(unsupported_claims, list):
        raise ValueError("Invalid unsupported_claims format.")

    if not all(isinstance(item, str) for item in unsupported_claims):
        raise ValueError("Unsupported claims must contain strings.")

    return {
        "faithfulness_score": score,
        "faithfulness_reason": reason,
        "unsupported_claims": unsupported_claims
    }
