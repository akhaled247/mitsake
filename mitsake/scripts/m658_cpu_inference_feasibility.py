"""Preregistered synthetic CPU-only inference feasibility diagnostic for M658."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import psutil
import torch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-658_cpu_inference_feasibility_preregistration.md"
MODEL_SCRIPT = ROOT / "scripts" / "m657_train.py"
FREEZE = EXP / "M-658_cpu_inference_freeze.json"
RESULT = EXP / "M-658_cpu_inference_feasibility_results.json"
BATCHES = (1, 16, 32, 64, 128, 256)
WARMUPS = 5
REPEATS = 30
CAP_SECONDS = 600.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def freeze() -> dict:
    if FREEZE.exists() or RESULT.exists():
        raise FileExistsError("M658 CPU inference diagnostic already frozen or run")
    commit = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    data = {
        "experiment_id": "M658-CPU-INFERENCE",
        "status": "FROZEN_BEFORE_MEASUREMENT",
        "data_or_seed_access": False,
        "source_commit": commit,
        "sources": [
            {"path": str(path.relative_to(REPO)), "sha256": sha256(path)}
            for path in (Path(__file__).resolve(), MODEL_SCRIPT, PREREG)
        ],
        "python": sys.version,
        "torch": torch.__version__,
        "numpy": np.__version__,
        "machine": platform.platform(),
        "cpu": platform.processor(),
        "batch_sizes": BATCHES,
        "warmups": WARMUPS,
        "repeats": REPEATS,
        "cap_seconds": CAP_SECONDS,
        "threads": {"intra_op": 1, "inter_op": 1},
        "seed": 65801,
    }
    FREEZE.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return data


def run() -> dict:
    if RESULT.exists():
        raise FileExistsError("M658 CPU inference diagnostic is one-shot")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for source in frozen["sources"]:
        path = REPO / source["path"]
        if not path.is_file() or sha256(path) != source["sha256"]:
            raise ValueError(f"frozen source changed: {source['path']}")

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(65801)
    sys.path.insert(0, str(ROOT / "scripts"))
    from m657_train import SquareValueTransformer

    model = SquareValueTransformer(spatial=True).cpu().eval()
    parameter_count = sum(p.numel() for p in model.parameters())
    rng = np.random.default_rng(65801)
    rows = []
    started_all = time.perf_counter()
    process = psutil.Process()
    max_rss = process.memory_info().rss
    status = "complete"
    for batch_size in BATCHES:
        board = torch.from_numpy(rng.standard_normal((batch_size, 225, 85), dtype=np.float32))
        tiles = torch.from_numpy(rng.standard_normal((batch_size, 27, 2), dtype=np.float32))
        scalars = torch.from_numpy(rng.standard_normal((batch_size, 72), dtype=np.float32))
        with torch.inference_mode():
            for _ in range(WARMUPS):
                model(board, tiles, scalars)
            durations = []
            finite = True
            for _ in range(REPEATS):
                if time.perf_counter() - started_all > CAP_SECONDS:
                    status = "wall_cap"
                    break
                started = time.perf_counter()
                value, spatial = model(board, tiles, scalars)
                durations.append(time.perf_counter() - started)
                finite = finite and bool(torch.isfinite(value).all()) and bool(torch.isfinite(spatial).all())
                max_rss = max(max_rss, process.memory_info().rss)
        rows.append({
            "batch_size": batch_size,
            "completed_repeats": len(durations),
            "p50_seconds": statistics.median(durations) if durations else None,
            "p95_seconds": float(np.quantile(durations, 0.95, method="linear")) if durations else None,
            "examples_per_second": batch_size / statistics.mean(durations) if durations else None,
            "outputs_finite": finite,
        })
        if status != "complete":
            break
    elapsed = time.perf_counter() - started_all
    by_batch = {row["batch_size"]: row for row in rows}
    complete = status == "complete" and len(rows) == len(BATCHES)
    b64 = by_batch.get(64, {})
    b256 = by_batch.get(256, {})
    gates = {
        "complete_protocol": complete,
        "batch64_p95_at_most_200ms": b64.get("p95_seconds") is not None and b64["p95_seconds"] <= 0.200,
        "batch256_p95_at_most_700ms": b256.get("p95_seconds") is not None and b256["p95_seconds"] <= 0.700,
        "finite_outputs": complete and all(row["outputs_finite"] for row in rows),
        "peak_rss_at_most_2gib": max_rss <= 2 * 1024**3,
    }
    output = {
        "experiment_id": "M658-CPU-INFERENCE",
        "status": "PASS" if all(gates.values()) else ("FAIL" if complete else "INCOMPLETE"),
        "interpretation": "INFRASTRUCTURE_ONLY_SYNTHETIC_RANDOM_WEIGHTS",
        "data_or_seed_access": False,
        "freeze_sha256": sha256(FREEZE),
        "elapsed_seconds": elapsed,
        "parameter_count": parameter_count,
        "peak_rss_bytes": max_rss,
        "threads": {"intra_op": torch.get_num_threads(), "inter_op": torch.get_num_interop_threads()},
        "rows": rows,
        "gates": gates,
    }
    RESULT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("freeze", "run"))
    args = parser.parse_args()
    result = freeze() if args.command == "freeze" else run()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
