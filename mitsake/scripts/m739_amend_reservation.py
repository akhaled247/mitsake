"""Link the still-unused M739 dev reservation to source freeze v02."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LEDGER = ROOT / "docs" / "plan" / "benchmark-seeds.md"
BASE = EXP / "M-739_development_seed_reservation.json"
FREEZE = EXP / "M-739_implementation_freeze_v02.json"
OUT = EXP / "M-739_development_seed_reservation_amendment01.json"
SEEDS = {"macondo-hasty": [20297000, 20297019], "macondo-simming": [20297020, 20297039]}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("reservation amendment already exists")
    for stem in ("M-739_development_collection_manifest.json", "M-739_development_collection_events.jsonl",
                 "M-739_development_collection_summary.json"):
        if (EXP / stem).exists():
            raise SystemExit("collection artifact exists; seed use status needs reconciliation")
    base, freeze = json.loads(BASE.read_text(encoding="utf-8")), json.loads(FREEZE.read_text(encoding="utf-8"))
    if base.get("status") != "RESERVED_PRE_COLLECTION" or freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("base reservation or v02 freeze invalid")
    if base.get("stage_seeds") != SEEDS or freeze.get("stage_seeds", {}).get("development") != SEEDS:
        raise SystemExit("reservation and freeze seed frames differ")
    if not (EXP / "M-739_implementation_freeze.json").is_file():
        raise SystemExit("superseded freeze record missing")
    record = {
        "experiment": "M739", "stage": "development",
        "status": "RESERVATION_CONFIRMED_PRE_COLLECTION",
        "amendment": 1,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "reason": "initial extension-path preflight stopped before any child, target seed, or output; freeze v02 corrects compiled-module resolution",
        "base_reservation_sha256": sha(BASE),
        "superseded_freeze_sha256": sha(EXP / "M-739_implementation_freeze.json"),
        "freeze_sha256": freeze["freeze_sha256"],
        "stage_seeds": SEEDS,
        "no_target_invoked": True,
        "no_output_created_by_failed_preflight": True,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, indent=2) + "\n")
    audit = {
        "experiment": "M739", "base_reservation_sha256": sha(BASE),
        "reservation_amendment_sha256": sha(OUT), "active_freeze_sha256": freeze["freeze_sha256"],
        "target_outputs_absent": True, "target_seeds_invoked": False,
        "next_action": "repeat freeze/reservation/hash preflight; then one-shot development collection",
    }
    audit_path = EXP / "M-739_development_seed_audit_v02.json"
    with audit_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(audit, indent=2) + "\n")
    with LEDGER.open("ab") as stream:
        entry = (
            "\n\n**M739 reservation amendment 01 (2026-11-19):** Collector preflight compared the Python package initializer path "
            "with the compiled extension path and stopped before starting a child or creating outputs; no seed was invoked. "
            "Preserve freeze v01 and the failed attempt. The collector now resolves the compiled submodule, Tier1/Tier2 passed "
            "again, and freeze v02 is `" + freeze["freeze_sha256"] + "`. The original development reservation 20297000-20297039 "
            "remains the same; amendment `M-739_development_seed_reservation_amendment01.json` links it to v02.\n"
        )
        stream.write(entry.encode("utf-8"))
        stream.flush()
    print(json.dumps({"status": record["status"], "seeds_unchanged": True,
                      "freeze_sha256": freeze["freeze_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
