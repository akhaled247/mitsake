"""Freeze M694 public cohort membership before any value calculation."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(stage: str) -> None:
    if stage not in {"development", "heldout"}:
        raise SystemExit("stage must be development or heldout")
    if stage == "heldout":
        dev_path = EXP / "M-694_development_cohort.json"
        dev = json.loads(dev_path.read_text(encoding="utf-8"))
        dev_freeze = json.loads((EXP / "M-694_development_cohort_freeze.json").read_text(encoding="utf-8"))
        if (dev.get("status") != "QUOTA_COMPLETE" or len(dev.get("roots", [])) != 10
                or dev_freeze.get("cohort_sha256") != digest(dev_path)):
            raise RuntimeError("M694 heldout freeze requires frozen ten-root development split")
    cohort_path = EXP / f"M-694_{stage}_cohort.json"
    out = EXP / f"M-694_{stage}_cohort_freeze.json"
    if out.exists():
        raise FileExistsError(out)
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    body = dict(cohort)
    recorded = body.pop("cohort_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    roots = cohort.get("roots", [])
    if recorded != actual or cohort.get("status") != "QUOTA_COMPLETE" or len(roots) != 10:
        raise RuntimeError("M694 cohort checksum/status/quota invalid")
    if cohort.get("hidden_rack_or_bag_order_serialized") is not False:
        raise RuntimeError("M694 cohort does not certify public-only serialization")
    seen = set()
    for root in roots:
        state = root["public_state"]
        forbidden = {"opponent_rack", "opponent_tiles", "hidden_rack", "actual_rack",
                     "ordered_bag", "bag_order", "rack_label"}
        if forbidden.intersection(state):
            raise RuntimeError("M694 public root contains a forbidden hidden-state field")
        sid = (int(root["source_seed"]), int(root["turn_index"]))
        if sid in seen or int(state["source_seed"]) != sid[0] or int(state["turn_index"]) != sid[1]:
            raise RuntimeError("M694 root identity is duplicated or inconsistent")
        seen.add(sid)
        if int(state["legal_play_count"]) not in range(4, 41) or int(state["bag_count"]) not in (1, 2, 3):
            raise RuntimeError("M694 root is outside frozen eligibility")
        root_sha = hashlib.sha256(json.dumps(
            state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        if root_sha != root["public_root_sha256"]:
            raise RuntimeError("M694 public root hash mismatch")
    expected_frame = [6940201, 6940450] if stage == "development" else [6941001, 6941250]
    if cohort.get("seed_frame") != expected_frame:
        raise RuntimeError("M694 cohort seed frame mismatch")
    payload = {
        "experiment": "M694", "stage": stage, "status": "FROZEN_PUBLIC_COHORT",
        "cohort_file_sha256": digest(cohort_path), "cohort_sha256": recorded,
        "implementation_freeze_sha256": cohort["implementation_freeze_sha256"],
        "seed_frame": expected_frame, "root_count": len(roots),
        "root_ids": [{"source_seed": r["source_seed"], "turn_index": r["turn_index"],
                      "public_root_sha256": r["public_root_sha256"]} for r in roots],
        "hidden_rack_or_bag_order_present": False,
        "algorithm_values_computed": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": stage, "root_count": len(roots),
                      "cohort_sha256": recorded, "freeze_sha256": payload["freeze_sha256"]}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: m694_freeze_cohort.py development|heldout")
    freeze(sys.argv[1])
