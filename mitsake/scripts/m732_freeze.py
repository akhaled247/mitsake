"""Create the pre-reservation M732 source/runtime freeze after Tier 1 and 2."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-732_implementation_freeze.json"
PREREG = EXP / "M-732_profile_reply_fresh_confirmation_preregistration.md"
TIER2 = EXP / "M-732_tier2_runtime.json"
MODEL = EXP / "M-704_selected_model_freeze.json"
FROZEN = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/macondo_client.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/research_supervisor.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/research_panel_runner.py",
    "mitsake/scripts/m732_collect.py",
    "mitsake/scripts/m732_analyze.py",
    "mitsake/scripts/m732_runtime_preflight.py",
    "mitsake/scripts/m732_freeze.py",
    "mitsake/scripts/m732_reconcile.py",
    "mitsake/tests/test_m732_collection.py",
    "mitsake/tests/test_m729_collection.py",
    "mitsake/tests/test_research_supervisor.py",
    "mitsake/tests/test_research_fileio.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-732_profile_reply_fresh_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-732_tier2_runtime.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-732_tier1_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-732_seed_collision_audit.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-704_selected_model_freeze.json",
    "docs/plan/benchmark-opponents.md",
)
BINARIES = (
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
    "mitsake/lexicons/nwl23.txt",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_digest(doc: dict, field: str) -> str:
    body = dict(doc)
    observed = body.pop(field, None)
    expected = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if observed != expected:
        raise RuntimeError(f"invalid {field} in M704 map artifact")
    return observed


def main() -> int:
    if OUT.exists():
        raise FileExistsError(OUT)
    prereg_bytes = PREREG.read_bytes()
    tier2 = json.loads(TIER2.read_text(encoding="utf-8"))
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    model_sha = canonical_digest(model, "model_freeze_sha256")
    if model_sha != "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177":
        raise RuntimeError("M704 selected model differs from the registered map")
    ratios = tier2["median_trial_throughput_ratio_vs_max_score"]
    if (tier2.get("experiment") != "M732" or not tier2.get("tier2_pass")
            or tier2.get("run_count") != 80 or not tier2.get("all_legal")
            or tier2.get("over_cap_count") != 0 or any(value < 0.80 for value in ratios.values())):
        raise RuntimeError("M732 Tier 2 evidence does not pass the preregistered gate")
    frozen_files = []
    for relative in FROZEN:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        frozen_files.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    binary_files = []
    for relative in BINARIES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        binary_files.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    body = {
        "experiment": "M732", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Opponent action or reply policy", "family_streak": 1,
        "preregistration_sha256": hashlib.sha256(prereg_bytes).hexdigest(),
        "tier2_runtime_sha256": digest(TIER2), "m704_selected_model_sha256": model_sha,
        "target_seed_ranges": {"macondo-hasty": [20296878, 20296907],
                                "macondo-simming": [20296908, 20296937]},
        "games_per_profile": 30, "arms_per_seed": 4,
        "search": {"candidates": 12, "trials": 8, "depth": 2,
                   "candidate_pool": "equity_score_union", "rollout_ms_cap": 6000,
                   "rollout_utility": "legacy", "engine": "rust"},
        "python": sys.version, "platform": platform.platform(),
        "frozen_files": frozen_files, "binary_files": binary_files,
        "target_data_collected": False,
    }
    body["freeze_sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    OUT.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": body["status"], "freeze_sha256": body["freeze_sha256"],
                      "source_files": len(frozen_files), "binary_files": len(binary_files),
                      "tier2_runtime_sha256": body["tier2_runtime_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
