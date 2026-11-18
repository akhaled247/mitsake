"""Freeze M729 source and pinned runtime after Tier 1/Tier 2, before reservation."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-729_implementation_freeze.json"
TIER2 = EXP / "M-729_tier2_runtime.json"
PREDECESSOR = EXP / "M-728_implementation_freeze.json"
SOURCES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/research_supervisor.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m729_runtime_preflight.py",
    "mitsake/scripts/m729_collect.py",
    "mitsake/scripts/m729_reconcile.py",
    "mitsake/scripts/m729_freeze.py",
    "mitsake/scripts/m729_reserve_seeds.py",
    "mitsake/scripts/research_panel_runner.py",
    "mitsake/tests/test_m706_profile_reply.py",
    "mitsake/tests/test_macondo_cgp_bot.py",
    "mitsake/tests/test_research_supervisor.py",
    "mitsake/tests/test_m729_collection.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-729_profile_reply_policy_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-729_tier1_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-729_tier2_runtime.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-728_failure_repair_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-728_failure_repair_freeze_amendment01.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-704_selected_model_freeze.json",
)
BINARIES = (
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
    "mitsake/lexicons/nwl23.txt",
)
SEED_RANGES = {
    "macondo-hasty": [20296818, 20296847],
    "macondo-simming": [20296848, 20296877],
}
M704_MODEL_SHA256 = "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_entry(relative: str) -> dict:
    path = ROOT / relative
    if not path.is_file():
        raise FileNotFoundError(path)
    return {"path": relative, "bytes": path.stat().st_size, "sha256": sha(path)}


def canonical_hash(doc: dict, key: str) -> str:
    body = dict(doc)
    observed = body.pop(key, None)
    expected = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if observed != expected:
        raise ValueError(f"invalid {key}")
    return observed


def main() -> int:
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    tier2 = json.loads(TIER2.read_text(encoding="utf-8"))
    if tier2.get("experiment") != "M729" or tier2.get("tier2_pass") is not True:
        raise SystemExit("M729 Tier 2 runtime gate did not pass")
    if tier2.get("run_count") != 80 or not tier2.get("all_legal") or tier2.get("over_cap_count") != 0:
        raise SystemExit("M729 Tier 2 integrity fields are incomplete")
    predecessor = json.loads(PREDECESSOR.read_text(encoding="utf-8"))
    predecessor_hash = canonical_hash(predecessor, "freeze_sha256")
    model = json.loads((EXP / "M-704_selected_model_freeze.json").read_text(encoding="utf-8"))
    if model.get("model_freeze_sha256") != M704_MODEL_SHA256:
        raise SystemExit("M704 selected model hash differs from preregistration")

    prereg = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-729_profile_reply_policy_preregistration.md"
    doc = {
        "experiment": "M729",
        "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Opponent action or reply policy",
        "family_streak": 2,
        "same_family_exception": "M728 collection failed before any treatment arm; no algorithm data exist to tune",
        "preregistration_sha256": sha(prereg),
        "m728_freeze_sha256": predecessor_hash,
        "m704_selected_model_sha256": M704_MODEL_SHA256,
        "tier2_runtime_sha256": sha(TIER2),
        "target_seed_ranges": SEED_RANGES,
        "arms_per_seed": 4,
        "games_per_profile": 30,
        "search": {
            "candidates": 12, "trials": 8, "depth": 2,
            "candidate_pool": "equity_score_union", "rollout_ms_cap": 6000,
            "rollout_utility": "legacy", "engine": "rust",
        },
        "python": sys.version,
        "platform": platform.platform(),
        "frozen_files": [file_entry(path) for path in SOURCES],
        "binary_files": [file_entry(path) for path in BINARIES],
        "target_data_collected": False,
    }
    doc["freeze_sha256"] = hashlib.sha256(
        json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    FREEZE.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"freeze={FREEZE}")
    print(f"sha256={doc['freeze_sha256']}")
    print(f"source_files={len(SOURCES)} binary_files={len(BINARIES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
