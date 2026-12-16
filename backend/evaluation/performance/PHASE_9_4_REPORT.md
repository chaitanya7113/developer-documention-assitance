# Phase 9.4 — Performance & Cost Evaluation Report

**Project:** RAG-based Developer Documentation Assistant  
**Evaluation Phase:** 9.4.6 — Final Report  
**Generated:** 2026-12-16 15:14:38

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
| Total requests | 100 |
| Successful requests | 100 |
| Failed requests | 0 |
| Average latency | 5904.874 ms |
| Median latency | 5780.030 ms |
| Minimum latency | 1704.525 ms |
| Maximum latency | 12296.982 ms |

Success rate: 100.00%

## 4. Internal Pipeline Latency

Successful benchmark records: 100

Average measured stage total:
5768.671 ms

| Stage | Average (ms) | Median (ms) | Minimum (ms) | Maximum (ms) |
|---|---:|---:|---:|---:|
| Intent Detection | 0.105 | 0.069 | 0.037 | 0.952 |
| Embedding | 20.014 | 13.768 | 10.363 | 183.552 |
| Retrieval | 56.715 | 42.732 | 9.901 | 287.352 |
| Reranking | 1982.319 | 1769.972 | 654.669 | 3784.683 |
| Context Building | 2.445 | 1.723 | 0.348 | 17.930 |
| Llm Generation | 3861.263 | 3849.140 | 1193.517 | 9032.577 |
| Citation Building | 0.374 | 0.198 | 0.040 | 12.454 |


### Stage Measurement Coverage

Intent detection, embedding, retrieval and reranking were measured for all 100 questions.

Context building, LLM generation and citation building were measured for 96 questions.
The remaining 4 questions did not proceed through those stages.

The average measured stage total is calculated per question using the stages
actually executed for that question. Therefore, it is not equal to the sum of
all individual stage averages when stage coverage differs.

## 5. Bottleneck Analysis

The two most time-consuming stages were:

1. LLM generation — 3861.263 ms average.
2. Reranking — 1982.319 ms average.

These stages account for the largest measured processing times and are the
primary performance bottlenecks observed in this benchmark.

## 6. Token Usage

| Metric | Total | Average per question |
|---|---:|---:|
| Input tokens | 194,410 | 1944.10 |
| Output tokens | 20,953 | 209.53 |
| Total tokens | 215,363 | 2153.63 |

## 7. Estimated API Cost

| Metric | Value |
|---|---:|
| Model | gpt-4o-mini |
| Input cost | $0.02916150 |
| Output cost | $0.01257180 |
| Total estimated cost | $0.04173330 |
| Average cost per question | $0.00041733 |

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

The existing RAG pipeline successfully handled 100
of 100 HTTP benchmark requests.

The evaluation measured API latency, internal pipeline stage timings,
LLM token consumption and estimated API cost.

LLM generation and reranking were the two largest latency contributors.
These findings provide a baseline for future performance improvements.

**Phase 9.4 performance and cost evaluation report generated from the
recorded benchmark results.**
