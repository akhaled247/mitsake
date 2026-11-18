"""Reserve preregistered M728 Macondo seed blocks after verified freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-728_implementation_freeze.json"
TIER2 = EXP / "M-728_tier2_runtime.json"
OUTPUT = EXP / "M-728_seed_reservation.json"
RANGES = {"macondo-hasty": [20296758, 20296787], "macondo-simming": [20296788, 20296817]}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    recorded = freeze.pop("freeze_sha256", None)
    expected = hashlib.sha256(json.dumps(freeze, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if freeze.get("status") != "FROZEN_PRE_COLLECTION" or recorded != expected:
        raise RuntimeError("M728 implementation freeze failed checksum/status verification")
    return freeze


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    freeze = verify_freeze()
    runtime = json.loads(TIER2.read_text(encoding="utf-8"))
    if runtime.get("tier2_pass") is not True or sha(TIER2) != freeze.get("tier2_runtime_sha256"):
        raise RuntimeError("M728 Tier2 runtime artifact differs from frozen passing result")
    if freeze.get("target_seed_ranges") != RANGES:
        raise RuntimeError("M728 seed ranges differ from preregistration/freeze")
    # Repository source audits confirm M725 ended at 20296757 and these blocks
    # have no existing reservation or disposition artifact.
    body = {
        "experiment": "M728",
        "status": "RESERVED_PRE_COLLECTION",
        "seed_ranges": RANGES,
        "games_per_profile": 30,
        "arms_per_seed": 4,
        "implementation_freeze_sha256": sha(FREEZE),
        "tier2_runtime_sha256": sha(TIER2),
        "prior_seed_overlap": False,
        "target_data_collected": False,
    }
    body["reservation_sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUTPUT.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    print(f"reservation_sha256={body['reservation_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
