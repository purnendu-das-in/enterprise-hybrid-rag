# Evaluation Methodology

The evaluation runner separates retrieval, generation, and security checks.

## Dataset

`evaluation/datasets/golden_questions.jsonl` contains starter records with:

- Question and demo user.
- Expected document IDs.
- Expected answer summary.
- Answerability.
- Required entities.
- Forbidden document IDs for leakage tests.

The portfolio target is 300 questions, but the repository starts with a compact set that exercises all major paths.

## Metrics

- Recall@5 and Recall@10 check whether expected documents are retrieved.
- MRR@10 measures the rank of the first relevant document.
- Access-control leakage rate checks whether forbidden documents reached final context.
- Refusal accuracy checks answerable versus refused behavior.
- Citation coverage checks whether answerable responses cite expected documents.
- P50 and P95 latency summarize local pipeline performance.

## Benchmark policy

Do not publish invented numbers. Run the evaluation locally and commit the generated report only after the implementation and dataset are stable.
