"""M1451 scoped integrity audit per protocol amendment 01 (read-only)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M1451_source_freeze.json"
OUT = EXP / "M1451_scoped_integrity_audit.json"
ALLOWED_UNRELATED_MISMATCHES = {
    "mitsake/scripts/m1446_interrupted_integrity_audit.py": (
        "d5e11279ab7085d0d4412adb717415f04c58865e019ef281b1817d9613dbf0e6",
        "818b3b453f5a4e719a045324ea15a1db4bb36e71230e759c8984cd295b9fe671",
    )
}
PINNED_PYD_SHA256 = "465e3613b92a62a40420bf8445b20e2b4716659b4f180d3513bcf065e4247d45"
KLV2_REL = ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2"
KLV2_SHA256 = "c9526d6e2e4bd7735e9542dc257a337064ee776048c81773625c4bbfb18cb02a"
EXTRA_EXPECTED_FIELDS = {
    "search_exact_endgame_keep_completed_action": False,
    "search_bagless_horizon_endgame": False,
    "search_bagless_horizon_workers": 1,
    "search_adaptive_late_game_depth": False,
    "search_parallel_rollouts": False,
    "search_complete_game_rollouts": False,
    "search_gumbel_root_policy_improvement": False,
    "search_depth2_symmetric_root_support": False,
    "search_incremental_cross_masks": False,
    "search_bingo_quiescence_extension": False,
    "search_bingo_threat_extension": False,
    "search_lead_flip_extension": False,
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    mismatches = []
    allowed_seen = {}
    for rel, expected in freeze["source_sha256"].items():
        path = REPO / rel
        actual = sha(path) if path.is_file() else None
        if actual == expected:
            continue
        if rel in ALLOWED_UNRELATED_MISMATCHES:
            old, new = ALLOWED_UNRELATED_MISMATCHES[rel]
            if expected == old and actual == new:
                allowed_seen[rel] = {"manifest": old, "current": new}
                continue
        mismatches.append({"path": rel, "manifest": expected, "current": actual})
    import scrabble_native

    pyd_path = Path(scrabble_native.scrabble_native.__file__).resolve()
    pyd_sha = sha(pyd_path)
    klv2_path = REPO / KLV2_REL
    klv2_sha = sha(klv2_path) if klv2_path.is_file() else None
    manifest_klv2 = freeze["source_sha256"].get(KLV2_REL)
    checks = {
        "scoped_manifest_mismatches": mismatches,
        "allowed_unrelated_mismatches": allowed_seen,
        "pyd_path": str(pyd_path),
        "pyd_sha256": pyd_sha,
        "pyd_matches_pinned": pyd_sha == PINNED_PYD_SHA256,
        "klv2_sha256": klv2_sha,
        "klv2_matches_frozen_manifest": klv2_sha == KLV2_SHA256 == manifest_klv2,
        "arms": {},
    }
    ok = not mismatches and pyd_sha == PINNED_PYD_SHA256 and (
        klv2_sha == KLV2_SHA256 == manifest_klv2
    )
    for prefix in ("smoke", "main"):
        arms = {}
        for arm in ("control", "candidate"):
            panel_path = EXP / f"M1451_{prefix}_{arm}_panel.json"
            if not panel_path.is_file():
                continue
            panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
            expected_utility = (
                "legacy_minus_opponent_leave" if arm == "candidate" else "legacy"
            )
            arm_checks = {
                "panel_sha256": sha(panel_path),
                "search_rollout_utility_ok": panel.get("search_rollout_utility") == expected_utility,
                "klv2_loaded": panel.get("search_nwl23_klv2_loaded"),
                "klv2_sha_ok": panel.get("search_nwl23_klv2_sha256") == KLV2_SHA256,
                "extra_config_ok": all(
                    panel.get(key) == value for key, value in EXTRA_EXPECTED_FIELDS.items()
                ),
                "extra_config_mismatches": {
                    key: panel.get(key)
                    for key, value in EXTRA_EXPECTED_FIELDS.items()
                    if panel.get(key) != value
                },
            }
            arms[arm] = arm_checks
            ok = ok and all(
                arm_checks[key]
                for key in (
                    "search_rollout_utility_ok",
                    "klv2_sha_ok",
                    "extra_config_ok",
                )
            ) and arm_checks["klv2_loaded"] is True
        if arms:
            checks["arms"][prefix] = arms
    checks["ok"] = ok
    OUT.write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(checks, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
