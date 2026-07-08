from __future__ import annotations

import argparse
import json
from pathlib import Path

from enterprise_hybrid_rag.evaluation.runner import run_golden_evaluation
from enterprise_hybrid_rag.pipeline import RAGPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the golden RAG evaluation set.")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    summary = run_golden_evaluation(RAGPipeline())
    payload = summary.model_dump(mode="json")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
