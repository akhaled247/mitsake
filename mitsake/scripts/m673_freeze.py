"""Create and verify source, cohort, and development-result freezes for M673."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE_FREEZE = EXP / "M-673_implementation_freeze.json"
COHORT_FREEZE = EXP / "M-673_cohort_freeze.json"
DEVELOPMENT_FREEZE = EXP / "M-673_development_results_freeze.json"

SOURCE_PATHS = [
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m673_run_collection.py",
    "mitsake/scripts/m673_evaluate_cohort.py",
    "mitsake/scripts/m673_analyze.py",
    "mitsake/scripts/m673_freeze.py",
    "mitsake/scripts/m673_run_evaluation.py",
    "mitsake/scripts/m673_runtime_pilot.py",
    "mitsake/scripts/m673_parallel_adapter_probe.py",
    "mitsake/scrabble_engine/robust_reply_collection.py",
    "mitsake/scrabble_engine/robust_reply_experiment.py",
    "mitsake/scrabble_engine/robust_reply_policy.py",
    "mitsake/scrabble_engine/robust_reply_diagnostic.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/tests/test_robust_reply_policy.py",
    "mitsake/tests/test_robust_reply_diagnostic.py",
    "mitsake/tests/test_robust_reply_collection.py",
    "mitsake/tests/test_robust_reply_experiment.py",
    "mitsake/tests/test_m673_analyze.py",
    "mitsake/tests/test_m387_transition_bridge.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/pyproject.toml",
    "mitsake/lexicons/nwl23.txt",
    "mitsake/macondo_lua/cgp_hasty_move.lua",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
]
SEEDS = {
    "macondo-hasty": list(range(20296178, 20296188)),
    "macondo-simming": list(range(20296188, 20296198)),
    "macondo-elite": list(range(20296198, 20296208)),
}
ENVIRONMENT = {
    "SCRABBLE_ENGINE": "rust",
    "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
    "MACONDO_DEFAULT_LEXICON": "NWL23",
    "MACONDO_CGP_BOT_TIMEOUT_SIM": "24",
    "MACONDO_CGP_BOT_TIMEOUT": "180",
    "MACONDO_BOT_SIM_THREADS": "1",
    "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
    "MACONDO_CGP_BOT_EXE": ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    "MACONDO_ONNXRUNTIME_LIB": ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
}


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _save(path: Path, data: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def _source_files() -> list[dict]:
    records = []
    for relative in SOURCE_PATHS:
        path = REPO / relative
        if not path.is_file():
            raise FileNotFoundError(f"M673 freeze input missing: {relative}")
        records.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    return records


def verify_source() -> dict:
    freeze = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("experiment") != "M673" or freeze.get("kind") != "implementation_source":
        raise RuntimeError("M673 implementation freeze has wrong identity")
    for item in freeze["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M673 frozen input changed: {item['path']}")
    freeze["freeze_sha256"] = digest(SOURCE_FREEZE)
    return freeze


def freeze_source() -> None:
    if SOURCE_FREEZE.exists():
        raise RuntimeError("M673 implementation freeze already exists")
    files = _source_files()
    data = {
        "experiment": "M673",
        "kind": "implementation_source",
        "created_before_source_game_collection": True,
        "files": files,
        "seeds": SEEDS,
        "environment": ENVIRONMENT,
        "position_collection": {
            "macondo_directory": ".tools/macondo-v0.13.9",
            "opponent_profiles": list(SEEDS),
            "games_per_profile": 10,
            "collector_wall_cap_seconds": 2700,
            "capture_search_rack_only": True,
            "capture_macondo_rack": False,
            "search": {
                "candidates": 6,
                "trials": 4,
                "rollout_depth": 1,
                "rollout_depth_ms_cap": 1200,
                "exact_endgame_tile_threshold": 6,
                "reply_eval": "max_score",
                "rollout_utility": "legacy",
                "candidate_pool": "equity",
            },
        },
        "evaluation": {
            "workers": 4,
            "wall_cap_seconds": 10800,
            "root_count": 30,
            "budget_per_root": {"baseline_worlds": 96, "treatment_worlds": 32, "reference_worlds": 256},
        },
    }
    _save(SOURCE_FREEZE, data)
    data["freeze_sha256"] = digest(SOURCE_FREEZE)
    print(json.dumps({"path": str(SOURCE_FREEZE), **data}, indent=2))


def freeze_cohort() -> None:
    source = verify_source()
    if COHORT_FREEZE.exists():
        raise RuntimeError("M673 cohort freeze already exists")
    artifacts = [EXP / "M-673_position_cohort.json"]
    for profile in SEEDS:
        prefix = EXP / f"M-673_source_{profile}"
        artifacts.extend([
            prefix.with_name(prefix.name + "_turns.jsonl"),
            prefix.with_name(prefix.name + "_panel.json"),
            prefix.with_name(prefix.name + "_console.log"),
        ])
    records = []
    for path in artifacts:
        if not path.is_file():
            raise FileNotFoundError(f"M673 cohort artifact missing: {path.name}")
        records.append({"path": str(path.relative_to(REPO)), "bytes": path.stat().st_size, "sha256": digest(path)})
    cohort = json.loads(artifacts[0].read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_COMPLETE_OUTCOMES_UNOPENED":
        raise RuntimeError("M673 cohort is not complete and sealed")
    data = {
        "experiment": "M673",
        "kind": "position_cohort",
        "source_freeze_sha256": source["freeze_sha256"],
        "files": records,
        "positions": len(cohort["positions"]),
        "split_counts": cohort["split_counts"],
    }
    _save(COHORT_FREEZE, data)
    data["freeze_sha256"] = digest(COHORT_FREEZE)
    print(json.dumps({"path": str(COHORT_FREEZE), **data}, indent=2))


def verify_cohort() -> dict:
    source = verify_source()
    freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("source_freeze_sha256") != source["freeze_sha256"]:
        raise RuntimeError("M673 cohort freeze refers to a different implementation")
    for item in freeze["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M673 cohort input changed: {item['path']}")
    freeze["freeze_sha256"] = digest(COHORT_FREEZE)
    return freeze


def freeze_development() -> None:
    cohort = verify_cohort()
    if DEVELOPMENT_FREEZE.exists():
        raise RuntimeError("M673 development-results freeze already exists")
    files = [
        EXP / "M-673_development_utilities.json",
        EXP / "M-673_development_analysis.json",
        ROOT / "scripts" / "m673_analyze.py",
    ]
    records = []
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(f"M673 development result missing: {path.name}")
        records.append({"path": str(path.relative_to(REPO)), "bytes": path.stat().st_size, "sha256": digest(path)})
    analysis = json.loads(files[1].read_text(encoding="utf-8"))
    if analysis.get("stage") != "development":
        raise RuntimeError("M673 development freeze cannot include held-out analysis")
    data = {
        "experiment": "M673",
        "kind": "development_analysis_and_implementation_freeze",
        "cohort_freeze_sha256": cohort["freeze_sha256"],
        "files": records,
    }
    _save(DEVELOPMENT_FREEZE, data)
    data["freeze_sha256"] = digest(DEVELOPMENT_FREEZE)
    print(json.dumps({"path": str(DEVELOPMENT_FREEZE), **data}, indent=2))


def verify_development() -> dict:
    cohort = verify_cohort()
    freeze = json.loads(DEVELOPMENT_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("cohort_freeze_sha256") != cohort["freeze_sha256"]:
        raise RuntimeError("M673 development freeze refers to a different cohort")
    for item in freeze["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M673 development frozen file changed: {item['path']}")
    freeze["freeze_sha256"] = digest(DEVELOPMENT_FREEZE)
    return freeze


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("source", "verify-source", "cohort", "verify-cohort", "development", "verify-development"))
    mode = parser.parse_args().mode
    if mode == "source":
        freeze_source()
    elif mode == "verify-source":
        print(json.dumps(verify_source(), indent=2))
    elif mode == "cohort":
        freeze_cohort()
    elif mode == "verify-cohort":
        print(json.dumps(verify_cohort(), indent=2))
    elif mode == "development":
        freeze_development()
    else:
        print(json.dumps(verify_development(), indent=2))


if __name__ == "__main__":
    main()
