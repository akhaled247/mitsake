"""Audit seed collisions and reserve only the M739 development frame."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LEDGER = ROOT / "docs" / "plan" / "benchmark-seeds.md"
FREEZE = EXP / "M-739_implementation_freeze.json"
OUT = EXP / "M-739_development_seed_reservation.json"
SEEDS = list(range(20297000, 20297040))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("M739 development reservation already exists")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M739 source freeze is not active")
    if not LEDGER.is_file():
        raise SystemExit("authoritative seed ledger missing")
    rg = shutil.which("rg")
    if not rg:
        raise SystemExit("ripgrep required for exact-seed collision audit")
    expression = "|".join(str(seed) for seed in SEEDS)
    scan = subprocess.run(
        [rg, "-l", "-w", "--glob", "!M-739_*", expression,
         str(ROOT / "docs" / "plan" / "benchmark-seeds.md"),
         str(EXP)], capture_output=True, text=True,
    )
    if scan.returncode not in (0, 1):
        raise SystemExit(f"collision scan failed: {scan.stderr}")
    hits = [line for line in scan.stdout.splitlines() if line.strip()]
    if hits:
        raise SystemExit("seed collision found; no reservation made: " + ", ".join(hits[:20]))

    record = {
        "experiment": "M739", "stage": "development",
        "status": "RESERVED_PRE_COLLECTION",
        "reserved_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "stage_seeds": {
            "macondo-hasty": [20297000, 20297019],
            "macondo-simming": [20297020, 20297039],
        },
        "games_per_profile": 20,
        "freeze_sha256": freeze["freeze_sha256"],
        "seed_ledger_sha256_before_append": sha(LEDGER),
        "collision_scan": {
            "scope": ["docs/plan/benchmark-seeds.md", "AI_Vault/experiments/**"],
            "exact_seed_ids_checked": len(SEEDS),
            "matches": [],
            "tool": "ripgrep -l -w",
        },
        "confirmation": "20297040-20297079 remains unreserved and sealed pending development gate",
        "one_shot": True,
        "replacement_seeds": False,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, indent=2) + "\n")
    ledger_entry = (
        "\n\n**M739 development seed reservation (2026-11-19):** After preregistration amendments 01-06, "
        "Tier 1/2 PASS, implementation freeze `" + freeze["freeze_sha256"] + "`, and zero-hit exact collision audit, "
        "reserve HASTY 20297000-20297019 and SIMMING 20297020-20297039 for one-shot action-choice collection. "
        "Confirmation 20297040-20297079 remains unreserved and sealed. No M734/M737 proposed frames or historical "
        "turn data are reused. No replacement seeds. Reservation: `M-739_development_seed_reservation.json`.\n"
    )
    with LEDGER.open("ab") as stream:
        stream.write(ledger_entry.encode("utf-8"))
        stream.flush()
    record["seed_ledger_sha256_after_append"] = sha(LEDGER)
    # Add the post-append hash to a separate audit so the reservation's
    # pre-reservation ledger digest remains a valid immutable input.
    audit_path = EXP / "M-739_development_seed_audit.json"
    with audit_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps({
            "reservation_sha256": sha(OUT),
            "seed_ledger_sha256_before_append": record["seed_ledger_sha256_before_append"],
            "seed_ledger_sha256_after_append": record["seed_ledger_sha256_after_append"],
            "exact_collisions": [],
        }, indent=2) + "\n")
    print(json.dumps({"status": record["status"], "reserved": record["stage_seeds"],
                      "collision_hits": len(hits)}, indent=2))


if __name__ == "__main__":
    main()
