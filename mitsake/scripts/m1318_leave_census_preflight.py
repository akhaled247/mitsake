"""Portable leave-table size and local lookup coverage preflight."""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scrabble_engine.klv2_reader import configured_klv2_path, klv2_leave
from scrabble_engine.tiles import make_bag


OUTPUT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1318_leave_census_preflight.json"
SAMPLE_SEED = 13181001
SAMPLE_SIZE = 2048
MAX_LEAVE_SIZE = 7


def reachable_multisets(counts: Counter, maximum_size: int) -> list[int]:
    ways = [0] * (maximum_size + 1)
    ways[0] = 1
    for token in sorted(counts):
        updated = [0] * (maximum_size + 1)
        for size in range(maximum_size + 1):
            for take in range(min(counts[token], size) + 1):
                updated[size] += ways[size - take]
        ways = updated
    return ways


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    counts = Counter(tile.token() for tile in make_bag())
    by_size = reachable_multisets(counts, MAX_LEAVE_SIZE)
    path = configured_klv2_path()
    table_exists = path.is_file()
    hits = 0
    if table_exists:
        rng = random.Random(SAMPLE_SEED)
        for _ in range(SAMPLE_SIZE):
            bag = make_bag()
            rng.shuffle(bag)
            rack = bag[: rng.randint(1, MAX_LEAVE_SIZE)]
            hits += klv2_leave([tile.token() for tile in rack], lexicon_name="nwl23") is not None
    result = {
        "experiment": "M1318",
        "status": "preflight_only_no_value_or_strength_inference",
        "tile_type_count": len(counts),
        "rack_multisets_by_size_0_to_7": by_size,
        "total_reachable_leave_multisets": sum(by_size),
        "local_klv2_exists": table_exists,
        "local_klv2_bytes": path.stat().st_size if table_exists else None,
        "lookup_sample_seed": SAMPLE_SEED,
        "lookup_sample_size": SAMPLE_SIZE if table_exists else 0,
        "lookup_sample_coverage": hits / SAMPLE_SIZE if table_exists else None,
        "note": "No KLV2 values, path, or content hash are written to this artifact.",
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
