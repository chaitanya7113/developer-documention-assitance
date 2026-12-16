
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

def load_json(filename):
    with open(BASE_DIR / filename, "r", encoding="utf-8") as file:
        return json.load(file)


api_data = load_json("api_latency_results.json")
api = api_data["summary"]

analysis = load_json("performance_analysis.json")
tokens = load_json("token_summary.json")
cost = load_json("cost_summary.json")

stages = analysis["internal_pipeline_latency"]["stages"]

stage_rows = ""
for stage, values in stages.items():
    stage_rows += (
        f"| {stage.replace('_', ' ').title()} "
        f"| {values['average']:.3f} "
        f"| {values['median']:.3f} "
        f"| {values['minimum']:.3f} "
        f"| {values['maximum']:.3f} |\n"
    )

report = f"""# Phase 9.4 — Performance & Cost Evaluation Report

**Project:** RAG-based Developer Documentation Assistant  
**Evaluation Phase:** 9.4.6 — Final Report  
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 1. Objective

Evaluate the existing RAG pipeline's performance, latency, token consumption,
and estimated LLM API cost using the 100-question evaluation dataset.

No production retrieval or reranking logic was redesigned during this evaluation.

## 2. Evaluation Methodology

- Dataset: 100 evaluation questions.
- API benchmark: Sequential HTTP POST requests to the Django API.
- Internal benchmark: Existing retrieval and generation pipeline.
- Embedding: sentence-transformers/all-MiniLM-L6-v2.
- Reranker: cross-encoder/ms-marco-MiniLM-L-6-v2.
- LLM: gpt-4o-mini.
- Token usage: LangChain response usage metadata.
- Cost: Estimated using the configured standard token prices.

## 3. API Latency Results

| Metric | Result |
|---|---:|
| Total requests | {api['total_questions']} |
| Successful requests | {api['successful_requests']} |
| Failed requests | {api['failed_requests']} |
| Average latency | {api['average_latency_ms']:.3f} ms |
| Median latency | {api['median_latency_ms']:.3f} ms |
| Minimum latency | {api['minimum_latency_ms']:.3f} ms |
| Maximum latency | {api['maximum_latency_ms']:.3f} ms |

Success rate: {api['successful_requests'] / api['total_questions'] * 100:.2f}%

## 4. Internal Pipeline Latency

Successful benchmark records: {analysis['internal_pipeline_latency']['successful_questions']}

Average measured stage total:
{analysis['internal_pipeline_latency']['average_measured_stage_total_ms']:.3f} ms

| Stage | Average (ms) | Median (ms) | Minimum (ms) | Maximum (ms) |
|---|---:|---:|---:|---:|
{stage_rows}

### Stage Measurement Coverage

Intent detection, embedding, retrieval and reranking were measured for all 100 questions.

Context building, LLM generation and citation building were measured for 96 questions.
The remaining 4 questions did not proceed through those stages.

The average measured stage total is calculated per question using the stages
actually executed for that question. Therefore, it is not equal to the sum of
all individual stage averages when stage coverage differs.

## 5. Bottleneck Analysis

The two most time-consuming stages were:

1. LLM generation — {stages['llm_generation']['average']:.3f} ms average.
2. Reranking — {stages['reranking']['average']:.3f} ms average.

These stages account for the largest measured processing times and are the
primary performance bottlenecks observed in this benchmark.

## 6. Token Usage

| Metric | Total | Average per question |
|---|---:|---:|
| Input tokens | {tokens['input_tokens']['total']:,} | {tokens['input_tokens']['average']:.2f} |
| Output tokens | {tokens['output_tokens']['total']:,} | {tokens['output_tokens']['average']:.2f} |
| Total tokens | {tokens['total_tokens']['total']:,} | {tokens['total_tokens']['average']:.2f} |

## 7. Estimated API Cost

| Metric | Value |
|---|---:|
| Model | {cost['model']} |
| Input cost | ${cost['input_cost_usd']:.8f} |
| Output cost | ${cost['output_cost_usd']:.8f} |
| Total estimated cost | ${cost['total_cost_usd']:.8f} |
| Average cost per question | ${cost['average_cost_per_question_usd']:.8f} |

Pricing assumption: Input $0.15 per 1 million tokens and output $0.60
per 1 million tokens. These are the configured rates used for this estimate,
not a verified billing statement.

## 8. Limitations

- API requests were executed sequentially, not concurrently.
- Results represent a benchmark run against the local development environment.
- Latency may vary with hardware, network conditions, server load and external API response times.
- API latency and internal pipeline latency were measured in separate runs.
- Cost is an estimate based on configured token prices, not an actual invoice.
- This evaluation does not establish production throughput or SLA guarantees.

## 9. Conclusion

The existing RAG pipeline successfully handled {api['successful_requests']}
of {api['total_questions']} HTTP benchmark requests.

The evaluation measured API latency, internal pipeline stage timings,
LLM token consumption and estimated API cost.

LLM generation and reranking were the two largest latency contributors.
These findings provide a baseline for future performance improvements.

**Phase 9.4 performance and cost evaluation report generated from the
recorded benchmark results.**
"""

output_path = BASE_DIR / "PHASE_9_4_REPORT.md"
output_path.write_text(report, encoding="utf-8")

print("Phase 9.4 report generated successfully.")
print("Report:", output_path)
