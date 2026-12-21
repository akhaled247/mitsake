"""Measure pinned Macondo ONNX inference latency without game data.

The model is downloaded separately and remains outside the repository. Inputs
are all-zero synthetic arrays: this measures runtime only, not feature quality
or playing strength.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import statistics
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort


MODEL_REVISION = "b8ccb8a"
MODEL_REPOSITORY = "domino14/macondo-value-nets"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, nargs="+", default=[1, 4, 8])
    parser.add_argument("--batches", type=int, nargs="+", default=[1, 7, 50])
    parser.add_argument("--repeats", type=int, default=6)
    parser.add_argument("--warmups", type=int, default=2)
    args = parser.parse_args()

    results: dict[str, object] = {
        "model_repository": MODEL_REPOSITORY,
        "model_revision": MODEL_REVISION,
        "model_sha256": sha256(args.model),
        "model_bytes": args.model.stat().st_size,
        "runtime": ort.__version__,
        "providers": ["CPUExecutionProvider"],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpu_count": __import__("os").cpu_count(),
        "synthetic_input": True,
        "benchmarks": [],
    }

    for thread_count in args.threads:
        session_options = ort.SessionOptions()
        session_options.intra_op_num_threads = thread_count
        session_options.inter_op_num_threads = 1
        session_options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        session = ort.InferenceSession(
            str(args.model),
            sess_options=session_options,
            providers=["CPUExecutionProvider"],
        )
        io = {
            "inputs": [
                {"name": item.name, "shape": item.shape, "type": item.type}
                for item in session.get_inputs()
            ],
            "outputs": [
                {"name": item.name, "shape": item.shape, "type": item.type}
                for item in session.get_outputs()
            ],
        }
        for batch_size in args.batches:
            feed = {
                "board": np.zeros((batch_size, 85, 15, 15), dtype=np.float32),
                "scalars": np.zeros((batch_size, 72), dtype=np.float32),
            }
            for _ in range(args.warmups):
                session.run(None, feed)
            elapsed_ms = []
            batched_output = None
            for _ in range(args.repeats):
                start = time.perf_counter()
                batched_output = session.run(None, feed)
                elapsed_ms.append((time.perf_counter() - start) * 1000)
            row: dict[str, object] = {
                "threads": thread_count,
                "batch": batch_size,
                "repeats": args.repeats,
                "elapsed_ms": elapsed_ms,
                "median_ms": statistics.median(elapsed_ms),
                "p95_ms": float(np.percentile(elapsed_ms, 95)),
            }
            if batch_size == 7 and batched_output is not None:
                single = session.run(
                    None,
                    {"board": feed["board"][:1], "scalars": feed["scalars"][:1]},
                )
                row["batch_single_max_abs_delta"] = [
                    float(np.max(np.abs(batch[:1] - one)))
                    for batch, one in zip(batched_output, single, strict=True)
                ]
            results["benchmarks"].append(row)  # type: ignore[union-attr]
        results["io"] = io
        del session

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
