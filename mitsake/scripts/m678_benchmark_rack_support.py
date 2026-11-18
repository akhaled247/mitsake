"""Frozen deterministic bitset-vs-per-rack compatibility microbenchmark."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-678_implementation_freeze.json"
OUT = EXP / "M-678_bitset_microbenchmark.json"
QUERY_COUNT = 100_000
QUERY_SEED = 6780001

from scrabble_engine.rack_support import RackSupportIndex, naive_compatible_indices


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_BENCHMARK":
        raise SystemExit("M678 source is not frozen")
    for row in frozen["sources"]:
        path = ROOT / row["path"]
        if path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
            raise SystemExit(f"M678 source mismatch: {row['path']}")
    return frozen


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite M678 benchmark: {OUT}")
    total_started = time.perf_counter()
    frozen = verify_freeze()
    pool = {"A": 3, "E": 2, "S": 2, "T": 1, "?": 2}
    physical = [token for token, count in sorted(pool.items()) for _ in range(count)]
    racks = tuple(sorted({
        tuple(sorted(physical[i] for i in indices))
        for indices in combinations(range(len(physical)), 7)
    }))
    index = RackSupportIndex.build(racks)
    rng = random.Random(QUERY_SEED)
    queries = []
    for _ in range(QUERY_COUNT):
        size = rng.randint(1, 7)
        requirements = Counter(rng.sample(physical, size))
        queries.append(tuple(requirements.items()))

    started = time.perf_counter()
    bitset_checksum = 0
    bitset_transitions = 0
    for query in queries:
        active = index.all_racks_mask
        used = Counter()
        for token, amount in query:
            used[token] = amount
            active = index.advance(active, token, amount)
            bitset_checksum += active.bit_count()
            bitset_transitions += 1
    bitset_seconds = time.perf_counter() - started

    started = time.perf_counter()
    naive_checksum = 0
    naive_transitions = 0
    for query in queries:
        used = Counter()
        for token, amount in query:
            used[token] = amount
            naive_checksum += len(naive_compatible_indices(racks, used))
            naive_transitions += 1
    naive_seconds = time.perf_counter() - started
    if bitset_checksum != naive_checksum or bitset_transitions != naive_transitions:
        raise AssertionError("benchmark arms disagree on aggregate support checksum")

    payload = {
        "experiment_id": "M-678",
        "status": "COMPLETE_DETERMINISTIC_COMPONENT_DIAGNOSTIC",
        "support_rack_count": len(racks),
        "physical_pool": pool,
        "query_count": QUERY_COUNT,
        "query_seed": QUERY_SEED,
        "transition_count": bitset_transitions,
        "support_checksum": bitset_checksum,
        "bitset_seconds": bitset_seconds,
        "naive_seconds": naive_seconds,
        "naive_over_bitset_ratio": naive_seconds / bitset_seconds if bitset_seconds else None,
        "hidden_game_data_read": False,
        "source_freeze_sha256": digest(FREEZE),
        "elapsed_total_seconds": time.perf_counter() - total_started,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
