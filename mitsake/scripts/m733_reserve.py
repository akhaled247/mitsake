"""Reserve M733's frozen local source frame after implementation freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-733_implementation_freeze.json"
OUT = EXP / "M-733_seed_reservation.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reserve() -> dict:
    if OUT.exists():
        raise FileExistsError("M733 seed reservation already exists")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    recorded = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_COLLECTION" or recorded != canonical_sha(body):
        raise RuntimeError("M733 implementation freeze is invalid")
    low, high = frozen["source_frame"]
    if [low, high] != [7330201, 7330600]:
        raise RuntimeError("M733 source frame differs from preregistration")
    ledger = LEDGER.read_bytes()
    if b"7330201-7330600" in ledger:
        raise RuntimeError("M733 source frame appears already recorded; inspect seed ledger")
    reservation = {
        "experiment": "M733", "status": "RESERVED_UNUSED",
        "seed_domain": "local NWL23 source-game generator",
        "source_frame": [low, high], "eligible_root_quota": 60,
        "attempt_policy": "one-shot; retire full frame after any collector invocation",
        "fixture_seeds_retired": [7330001, 7330002],
        "implementation_freeze_sha256": recorded,
        "ledger_sha256_before_reservation": sha(LEDGER),
    }
    reservation["reservation_sha256"] = canonical_sha(reservation)
    OUT.write_text(json.dumps(reservation, indent=2) + "\n", encoding="utf-8")
    ledger_entry = (
        "\n**M733 source reservation (2026-11-19):** After implementation freeze "
        f"`{recorded}`, reserve local source seeds {low}-{high} for one 60-root "
        "disagreement-discovery cohort. One-shot; retire the full frame after any "
        "collector invocation. No Macondo seeds used. See `M-733_seed_reservation.json`.\n"
    )
    with LEDGER.open("ab") as stream:
        stream.write(ledger_entry.encode("ascii"))
    return reservation


if __name__ == "__main__":
    print(json.dumps(reserve(), indent=2))
