
import json

from rag.generator import llm


def evaluate_answer_relevance(question, expected_answer, generated_answer):
    """
    Evaluate how relevant the generated answer is to the question.

    Returns:
        dict: Relevance score, category and evaluation reason.
    """

    prompt = f"""
You are an impartial evaluator for a RAG-based
developer documentation assistant.

Evaluate ONLY the relevance of the generated answer
to the user's question.

Use the expected answer as a reference for understanding
what information the question requires.

Evaluation criteria:
- 5: Directly and completely answers the question.
- 4: Relevant answer with minor missing details.
- 3: Partially answers the question.
- 2: Weakly related but misses the main requirement.
- 1: Mostly irrelevant to the question.
- 0: Completely irrelevant or no meaningful answer.

Important rules:
1. Evaluate semantic meaning, not exact wording.
2. Do not require the generated answer to copy the expected answer.
3. Do not penalize correct explanations simply because their
   wording or structure differs.
4. Focus only on relevance, not citation correctness or faithfulness.
5. If the expected answer says documentation could not be found,
   check whether the generated answer appropriately communicates
   that the information is unavailable.

Question:
{question}

Expected Answer:
{expected_answer}

Generated Answer:
{generated_answer}

Return ONLY valid JSON in this format:
{{
    "score": 0,
    "reason": "Short explanation of the score"
}}
"""

    response = llm.invoke(prompt)
    result = json.loads(response.content)

    score = result.get("score")
    reason = result.get("reason")

    if not isinstance(score, int) or not 0 <= score <= 5:
        raise ValueError(f"Invalid relevance score: {score}")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid evaluation reason.")

    if score >= 4:
        category = "relevant"
    elif score == 3:
        category = "partially_relevant"
    else:
        category = "irrelevant"

    return {
        "relevance_score": score,
        "relevance_category": category,
        "relevance_reason": reason
    }
