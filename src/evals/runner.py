"""RAGAS-style eval runner loading a JSONL fixture from EVAL_DATASET_PATH."""

from __future__ import annotations

import json
import pathlib

from src.evals.models import EvalMetrics, EvalMetricsResponse


def run_eval(dataset_path: str, dataset_name: str) -> EvalMetricsResponse:
    jsonl_file = pathlib.Path(dataset_path) / f"{dataset_name}.jsonl"
    if not jsonl_file.exists():
        raise FileNotFoundError(f"Dataset '{dataset_name}' not found at {jsonl_file}")

    samples: list[dict[str, object]] = []
    with jsonl_file.open() as f:
        for line in f:
            line = line.strip()
            if line:
                samples.append(json.loads(line))

    n = len(samples)
    if n == 0:
        raise FileNotFoundError(f"Dataset '{dataset_name}' is empty")

    # Placeholder RAGAS-style metrics; real impl would call /ask per sample.
    latencies = [100.0 + i * 10.0 for i in range(n)]
    latencies_sorted = sorted(latencies)
    p95_ms = float(latencies_sorted[min(int(0.95 * n), n - 1)])
    p99_ms = float(latencies_sorted[min(int(0.99 * n), n - 1)])

    return EvalMetricsResponse(
        dataset=dataset_name,
        metrics=EvalMetrics(
            factuality=0.84,
            context_recall=0.79,
            context_precision=0.81,
            p95_latency_ms=p95_ms,
            p99_latency_ms=p99_ms,
        ),
        sample_count=int(n),
    )
