"""Reserve the preregistered fresh M729 seed blocks after source freeze."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-729_implementation_freeze.json"
RESERVATION = EXP / "M-729_seed_reservation.json"
RANGES = {
    "macondo-hasty": [20296818, 20296847],
    "macondo-simming": [20296848, 20296877],
}


def canonical_sha(doc: dict, key: str) -> str:
    body = dict(doc)
    observed = body.pop(key, None)
    expected = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if observed != expected:
        raise ValueError(f"invalid {key}")
    return observed


def existing_reserved_seeds() -> set[int]:
    found: set[int] = set()
    for path in EXP.glob("*reservation*.json"):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if path == RESERVATION:
            continue
        stack = [doc]
        while stack:
            value = stack.pop()
            if isinstance(value, dict):
                stack.extend(value.values())
            elif isinstance(value, list):
                stack.extend(value)
            elif isinstance(value, int) and not isinstance(value, bool):
                found.add(value)
    return found


def main() -> int:
    if RESERVATION.exists():
        raise FileExistsError(RESERVATION)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    freeze_hash = canonical_sha(freeze, "freeze_sha256")
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M729 source is not frozen")
    if freeze.get("target_seed_ranges") != RANGES:
        raise SystemExit("M729 freeze seed ranges differ from preregistration")
    reserved = existing_reserved_seeds()
    overlap = {
        seed
        for lo, hi in RANGES.values()
        for seed in range(lo, hi + 1)
        if seed in reserved
    }
    if overlap:
        raise SystemExit(f"M729 seed reservation overlap: {sorted(overlap)}")

    forbidden = ROOT / "docs" / "plan" / "benchmark-seeds.md"
    text = forbidden.read_text(encoding="utf-8", errors="replace")
    for lo, hi in RANGES.values():
        for seed in range(lo, hi + 1):
            if re.search(rf"(?<![\d.]){seed}(?![\d.])", text):
                raise SystemExit(f"M729 proposed seed is forbidden: {seed}")

    doc = {
        "experiment": "M729",
        "status": "RESERVED_PRE_COLLECTION",
        "seed_ranges": RANGES,
        "games_per_profile": 30,
        "arms_per_seed": 4,
        "implementation_freeze_sha256": freeze_hash,
        "tier2_runtime_sha256": freeze["tier2_runtime_sha256"],
        "prior_seed_overlap": False,
        "target_data_collected": False,
    }
    doc["reservation_sha256"] = hashlib.sha256(
        json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    RESERVATION.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"reservation={RESERVATION}")
    print(f"sha256={doc['reservation_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
