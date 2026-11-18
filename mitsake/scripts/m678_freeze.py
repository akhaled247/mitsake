"""Freeze M678's support bitset, exhaustive tests, and benchmark."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-678_implementation_freeze.json"
SOURCES = (
    ROOT / "mitsake/scrabble_engine/rack_support.py",
    ROOT / "mitsake/tests/test_m678_rack_support.py",
    ROOT / "mitsake/scripts/m678_benchmark_rack_support.py",
    Path(__file__).resolve(),
)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if OUT.exists():
        raise SystemExit("refusing to overwrite M678 freeze")
    payload = {
        "experiment_id": "M-678",
        "status": "FROZEN_PRE_BENCHMARK",
        "query_count": 100_000,
        "query_seed": 6780001,
        "sources": [
            {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
             "sha256": sha256(path)}
            for path in SOURCES
        ],
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
