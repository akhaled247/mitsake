"""Create the one-shot M721 target-seed reservation after verified freeze."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-721_implementation_freeze.json"
PREREG = EXP / "M-721_pairwise_ranker_searchagent_transfer_preregistration.md"
OUT = EXP / "M-721_seed_reservation.json"
FRAME = (7210201, 7210500)
sys.path.insert(0, str(ROOT / "mitsake"))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_sha(value: dict) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M721 seed reservation")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(freeze)
    freeze_sha = body.pop("freeze_sha256", None)
    if (freeze.get("status") != "FROZEN_PRE_COLLECTION"
            or freeze_sha != canonical_sha(body)
            or freeze.get("target_seed_frame") != list(FRAME)
            or freeze.get("preregistration_sha256") != sha(PREREG.read_bytes())):
        raise RuntimeError("M721 preregistration/freeze linkage invalid")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    error = validate_panel_seeds(FRAME[0], FRAME[1] - FRAME[0] + 1)
    if error:
        raise RuntimeError(error)
    report = {
        "experiment": "M721", "status": "RESERVED_PRE_COLLECTION",
        "seed_frame": list(FRAME), "root_quota": 20, "minimum_roots": 16,
        "max_source_games": 300,
        "implementation_freeze_sha256": sha(FREEZE.read_bytes()),
        "tier1_validation_sha256": freeze["tier1_sha256"],
        "runtime_probe_sha256": freeze["runtime_probe_sha256"],
        "frozen_preregistration": PREREG.name,
        "seedfree_numeric_values_used_for_selection_or_tuning": False,
        "prior_heldout_roots_or_values_reused": False,
    }
    report["reservation_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "seed_frame": FRAME,
                      "reservation_sha256": report["reservation_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
