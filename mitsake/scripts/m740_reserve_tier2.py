"""One-shot local M740 exact-oracle fixture seed reservation."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LEDGER = ROOT / "docs" / "plan" / "benchmark-seeds.md"
OUT = EXP / "M-740_tier2_fixture_reservation.json"
SEED = 7400001


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("M740 Tier2 fixture reservation already exists")
    prereg = EXP / "M-740_qd_heldout_champion_regret_preregistration.md"
    amendment = EXP / "M-740_preregistration_amendment01_fixture_and_champion.md"
    tier1 = EXP / "M-740_tier1_results.json"
    if json.loads(tier1.read_text(encoding="utf-8")).get("status") != "PASS":
        raise SystemExit("M740 Tier1 must pass before Tier2 reservation")
    if OUT.exists() or not LEDGER.is_file():
        raise SystemExit("reservation collision or ledger missing")
    ledger = LEDGER.read_bytes()
    if re.search(rf"(?<!\d){SEED}(?!\d)".encode("ascii"), ledger):
        raise SystemExit("fixture seed already occurs in authoritative seed ledger")
    record = {
        "experiment": "M740", "stage": "Tier2 fixture",
        "status": "RESERVED_PRE_INVOCATION", "fixture_seed": SEED,
        "seed_frame": [SEED, SEED], "one_shot": True,
        "replacement_seed": False,
        "preregistration_sha256": sha(prereg),
        "amendment_sha256": sha(amendment),
        "tier1_result_sha256": sha(tier1),
        "source_sha256": {
            "m740_qd.py": sha(ROOT / "mitsake/scrabble_engine/m740_qd.py"),
            "m740_tier2_fixture.py": sha(ROOT / "mitsake/scripts/m740_tier2_fixture.py"),
        },
        "meaning": "deterministic low-bag exact feasibility only; retain no regret or score values",
        "collision_audit": "zero exact seed match in benchmark-seeds.md",
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, indent=2) + "\n")
    entry = (
        "\n\n**M740 Tier2 fixture reservation (2026-11-19):** After Tier1 PASS and preregistration amendment 01, "
        "reserve one-shot local fixture seed 7400001 for deterministic low-bag exact feasibility/physical-index parity. "
        "No regret values retained; no source/Macondo seed. No replacement. See `M-740_tier2_fixture_reservation.json`.\n"
    )
    with LEDGER.open("ab") as stream:
        stream.write(entry.encode("utf-8"))
        stream.flush()
    print(json.dumps({"status": record["status"], "fixture_seed": SEED,
                      "tier1_sha256": record["tier1_result_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
