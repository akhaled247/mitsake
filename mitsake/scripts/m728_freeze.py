"""Freeze M728 implementation and pinned runtime before any target seed."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-728_implementation_freeze.json"
TIER2 = EXP / "M-728_tier2_runtime.json"
M704 = EXP / "M-704_selected_model_freeze.json"
EXPECTED_M704 = "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177"

SOURCE_FILES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m728_runtime_preflight.py",
    "mitsake/scripts/m728_collect.py",
    "mitsake/scripts/m728_freeze.py",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/tests/test_m706_profile_reply.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-728_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-728_tier1_results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-728_tier2_runtime.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-704_selected_model_freeze.json",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    runtime = json.loads(TIER2.read_text(encoding="utf-8"))
    if runtime.get("experiment") != "M728" or runtime.get("tier2_pass") is not True:
        raise RuntimeError("M728 Tier2 runtime gate has not passed")
    model = json.loads(M704.read_text(encoding="utf-8"))
    if model.get("model_freeze_sha256") != EXPECTED_M704:
        raise RuntimeError("M704 model freeze checksum mismatch")
    import scrabble_native

    native = Path(scrabble_native.scrabble_native.__file__).resolve()
    files = []
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        files.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha(path)})
    binaries = (
        (native, "mitsake/.venv/Lib/site-packages/scrabble_native/" + native.name),
        (ROOT / ".tools/macondo-v0.13.9/macondo.exe", ".tools/macondo-v0.13.9/macondo.exe"),
        (ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe", ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"),
        (ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll", ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"),
        (ROOT / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg", ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg"),
        (ENGINE / "lexicons/nwl23.txt", "mitsake/lexicons/nwl23.txt"),
    )
    binary_files = []
    for path, rel in binaries:
        if not path.is_file():
            raise FileNotFoundError(path)
        binary_files.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha(path)})
    freeze = {
        "experiment": "M728",
        "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Opponent action or reply policy",
        "family_streak": 1,
        "tier2_runtime_sha256": sha(TIER2),
        "m704_selected_model_sha256": EXPECTED_M704,
        "temperature_maps": {"macondo-hasty": [2, 2], "macondo-simming": [6, 6], "shared": [4, 4]},
        "arms": ["max_score", "shared_t4", "hasty_t2", "simming_t6"],
        "search": {"candidates": 12, "trials": 8, "depth": 2,
                   "candidate_pool": "equity_score_union", "rollout_ms_cap": 6000,
                   "rollout_utility": "legacy", "engine": "rust"},
        "target_seed_ranges": {"macondo-hasty": [20296758, 20296787],
                               "macondo-simming": [20296788, 20296817]},
        "python": sys.version,
        "platform": platform.platform(),
        "frozen_files": files,
        "binary_files": binary_files,
        "target_data_collected": False,
    }
    freeze["freeze_sha256"] = hashlib.sha256(
        json.dumps(freeze, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(f"freeze_sha256={freeze['freeze_sha256']}")
    print(f"files={len(files)} binaries={len(binary_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
