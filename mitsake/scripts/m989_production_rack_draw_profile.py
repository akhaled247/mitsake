"""M-989 direct-call cost profile for the production opponent-rack sampler."""

from __future__ import annotations

import hashlib
import json
import platform
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-989_rack_draw_profile.json"
CALLS = 10_000
REPEATS = 5
SIZES = (20, 40, 80)
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import _sample_tiles
from scrabble_engine.tiles import Tile


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def full_shuffle(unseen: dict[str, int], size: int, rng: random.Random) -> list[Tile]:
    pool: list[str] = []
    for letter, count in unseen.items():
        pool.extend([letter] * count)
    rng.shuffle(pool)
    chosen = pool[:size]
    return [Tile("?", True) if letter == "?" else Tile(letter, False) for letter in chosen]


def timed(draw, unseen: dict[str, int]) -> int:
    rng = random.Random(989001)
    start = time.perf_counter_ns()
    for _ in range(CALLS):
        draw(unseen, 7, rng)
    return time.perf_counter_ns() - start


def main() -> None:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    records = []
    for pool_size in SIZES:
        unseen = {"A": pool_size // 2, "B": pool_size // 4,
                  "C": pool_size - (pool_size // 2 + pool_size // 4)}
        pairs = []
        for repeat in range(REPEATS):
            if repeat % 2:
                candidate = timed(_sample_tiles, unseen)
                control = timed(full_shuffle, unseen)
            else:
                control = timed(full_shuffle, unseen)
                candidate = timed(_sample_tiles, unseen)
            pairs.append({"repeat": repeat, "control_ns": control,
                          "candidate_ns": candidate, "ratio": candidate / control})
        records.append({"pool_size": pool_size, "rack_size": 7, "pairs": pairs,
                        "median_ratio": statistics.median(p["ratio"] for p in pairs)})
    report = {
        "experiment_id": "M-989",
        "calls_per_arm_per_repeat": CALLS,
        "repeats_per_pool_size": REPEATS,
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpus": __import__("os").cpu_count(),
        "agents_source_sha256": digest(Path(__file__).resolve().parents[1]
                                        / "scrabble_engine/agents.py"),
        "runner_sha256": digest(Path(__file__)),
        "pool_records": records,
        "gate": "median candidate/control ratio < 0.75 for every pool size",
        "verdict": "PASS" if all(row["median_ratio"] < 0.75 for row in records)
        else "FAIL",
        "scope": "direct sampler cost only; no decision/game-time or strength claim",
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": report["verdict"], "ratios": [
        {"pool_size": row["pool_size"], "median_ratio": row["median_ratio"]}
        for row in records]}, indent=2))


if __name__ == "__main__":
    main()
