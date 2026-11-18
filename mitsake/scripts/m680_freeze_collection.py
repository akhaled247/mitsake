"""Freeze the complete M680 pre-collection executable/data contract."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-680_implementation_freeze.json"
MACONDO = ROOT / ".tools/macondo-v0.13.9"
HELPER = ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
RUNTIME_FREEZE = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-680_runtime_freeze_v2.json"
RUNTIME_RESULT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-680_corrected_local_runtime.json"
SOURCES = (
    ROOT / "mitsake/scrabble_engine/exact_rack_belief.py",
    ROOT / "mitsake/scrabble_engine/m680_composition_belief.py",
    ROOT / "mitsake/scrabble_engine/native_bridge.py",
    ROOT / "mitsake/scrabble_engine/opponent_belief.py",
    ROOT / "mitsake/scrabble_engine/macondo_match.py",
    ROOT / "mitsake/scrabble_engine/macondo_opponents.py",
    ROOT / "mitsake/scrabble_engine/macondo_client.py",
    ROOT / "mitsake/scrabble_engine/game.py",
    ROOT / "mitsake/scrabble_engine/moves.py",
    ROOT / "mitsake/scrabble_engine/rules.py",
    ROOT / "mitsake/scrabble_engine/tiles.py",
    ROOT / "mitsake/scrabble_engine/lexicon.py",
    ROOT / "mitsake/scrabble_engine/agents.py",
    ROOT / "mitsake/scrabble_native/src/lib.rs",
    ROOT / "mitsake/scrabble_native/src/movegen.rs",
    ROOT / "mitsake/scripts/m680_collect.py",
    ROOT / "mitsake/scripts/m680_predict.py",
    ROOT / "mitsake/scripts/m680_score.py",
    ROOT / "mitsake/scripts/m680_freeze_collection.py",
    ROOT / "mitsake/tests/test_m680_exact_composition.py",
    ROOT / "mitsake/tests/test_m679_shared_superrack.py",
    ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-680_exact_low_bag_composition_preregistration.md",
    ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-680_correctness_amendment_01.md",
    RUNTIME_FREEZE,
    RUNTIME_RESULT,
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def row(path: Path) -> dict:
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
            "sha256": digest(path)}


def main():
    if OUT.exists():
        raise SystemExit("refusing to overwrite M680 implementation freeze")
    expected_python = (ENGINE / ".venv/Scripts/python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit("use the pinned mitsake virtualenv")
    for path in (*SOURCES, HELPER, ONNX, MACONDO / "macondo.exe",
                 MACONDO / "data/lexica/NWL23.wmp",
                 MACONDO / "data/lexica/gaddag/NWL23.kwg",
                 MACONDO / "data/lexica/gaddag/NWL23.klv2"):
        if not path.is_file():
            raise SystemExit(f"required frozen input missing: {path}")
    import scrabble_native
    from scrabble_engine.lexicon import default_lexicon_path
    from scrabble_engine.macondo_opponents import (
        assert_panel_ready, get_macondo_opponent, require_cgp_bot_helper,
    )

    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("native extension missing")
    native = Path(native_spec.origin).resolve()
    if not hasattr(scrabble_native, "softmax_action_probabilities_shared_superrack"):
        raise SystemExit("frozen M679 likelihood export missing")
    os.environ["MACONDO_CGP_BOT_EXE"] = str(HELPER)
    opponent = get_macondo_opponent("macondo-simming")
    assert_panel_ready(opponent)
    if require_cgp_bot_helper(MACONDO) != HELPER:
        raise SystemExit("unexpected Macondo CGP helper path")
    lexicon = default_lexicon_path()
    if not lexicon.is_file():
        raise SystemExit("NWL23 engine lexicon missing")
    if json.loads(RUNTIME_FREEZE.read_text(encoding="utf-8")).get("status") != "FROZEN_PRE_LOCAL_RUNTIME":
        raise SystemExit("corrected local runtime freeze missing")
    runtime = json.loads(RUNTIME_RESULT.read_text(encoding="utf-8"))
    if runtime.get("status") != "COMPLETE_LABEL_BLIND_LOCAL_FEASIBILITY" or runtime.get("valid_states", 0) < 20:
        raise SystemExit("corrected local feasibility result missing or incomplete")

    all_inputs = list(SOURCES) + [native, HELPER, ONNX, MACONDO / "macondo.exe",
        MACONDO / "data/lexica/NWL23.wmp", MACONDO / "data/lexica/gaddag/NWL23.kwg",
        MACONDO / "data/lexica/gaddag/NWL23.klv2", lexicon]
    payload = {
        "experiment_id": "M-680", "status": "FROZEN_PRE_COLLECTION",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "seed_range": [20296238, 20296418], "games": 180,
        "split_game_indices": {"development": [0, 60], "validation": [60, 120], "heldout": [120, 180]},
        "opponent": {"id": opponent.opponent_id, "bot_code": opponent.bot_code,
                     "macondo_version": "v0.13.9", "lexicon": "NWL23",
                     "threads": 1, "helper_context_seconds": 12,
                     "helper_master_seed": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe"},
        "collector": {"max_turns": 120, "wall_cap_seconds": 7200,
                      "search_candidates": 12, "search_trials": 8,
                      "search_depth": 2, "rollout_ms": 1200,
                      "candidate_pool": "equity_score_union",
                      "reply_eval": "max_score", "utility": "legacy"},
        "prediction": {"temperature": 6.0, "gamma": 1.0,
                       "particle_budget": 64, "control_cap_ms": 500,
                       "exact_cap_ms": 1200, "max_worlds": 250000},
        "analysis": {"bootstrap_replicates": 20000, "bootstrap_seed": 68050001},
        "python_executable": str(expected_python), "python_version": sys.version,
        "platform": platform.platform(), "native_extension": str(native),
        "native_extension_sha256": digest(native),
        "frozen_files": [row(path) for path in all_inputs],
        "runtime_freeze_sha256": digest(RUNTIME_FREEZE),
        "corrected_local_result_sha256": digest(RUNTIME_RESULT),
    }
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "frozen_files": len(all_inputs),
                      "macondo_seed_range": payload["seed_range"],
                      "freeze_sha256": digest(OUT)}, indent=2))


if __name__ == "__main__":
    main()
