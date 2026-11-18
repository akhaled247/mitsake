"""Freeze and verify M674 code, source cohort, and development analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE_FREEZE = EXP / "M-674_implementation_freeze.json"
COHORT_FREEZE = EXP / "M-674_cohort_freeze.json"
DEVELOPMENT_FREEZE = EXP / "M-674_development_results_freeze.json"

SEEDS = {
    "macondo-hasty": list(range(20296208, 20296218)),
    "macondo-simming": list(range(20296218, 20296228)),
    "macondo-elite": list(range(20296228, 20296238)),
}
SOURCE_PATHS = [
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m674_run_collection.py",
    "mitsake/scripts/m674_evaluate_cohort.py",
    "mitsake/scripts/m674_analyze.py",
    "mitsake/scripts/m674_freeze.py",
    "mitsake/scripts/m674_run_evaluation.py",
    "mitsake/scrabble_engine/robust_reply_racing.py",
    "mitsake/scrabble_engine/robust_reply_racing_experiment.py",
    "mitsake/scrabble_engine/robust_reply_collection.py",
    "mitsake/scrabble_engine/robust_reply_experiment.py",
    "mitsake/scrabble_engine/robust_reply_diagnostic.py",
    "mitsake/scrabble_engine/robust_reply_policy.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/benchmark_seeds.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/tests/test_robust_reply_racing.py",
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
    "ai-vault-scrabble/AI_Vault/experiments/M-674_regret_bound_racing_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-674_collection_amendment_01.md",
    ".tools/macondo-v0.13.9/macondo.exe",
    ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
    ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
]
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


def _save(path: Path, value: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def _source_records() -> list[dict]:
    records = []
    for relative in SOURCE_PATHS:
        path = REPO / relative
        if not path.is_file():
            raise FileNotFoundError(f"M674 freeze input missing: {relative}")
        records.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    return records


def freeze_source() -> None:
    from scripts.m673_freeze import verify_source as verify_m673_source

    if SOURCE_FREEZE.exists():
        raise RuntimeError("M674 source freeze already exists")
    dependency = verify_m673_source()
    from scrabble_engine.benchmark_seeds import validate_panel_seeds

    for seeds in SEEDS.values():
        error = validate_panel_seeds(seeds[0], len(seeds))
        if error:
            raise RuntimeError(f"M674 seed block fails validation: {error}")
    data = {
        "experiment": "M674",
        "kind": "implementation_and_runtime_source",
        "m673_dependency_freeze_sha256": dependency["freeze_sha256"],
        "seeds": SEEDS,
        "environment": ENVIRONMENT,
        "files": _source_records(),
    }
    _save(SOURCE_FREEZE, data)
    data["freeze_sha256"] = digest(SOURCE_FREEZE)
    print(json.dumps({"path": str(SOURCE_FREEZE), **data}, indent=2))


def verify_source() -> dict:
    from scripts.m673_freeze import verify_source as verify_m673_source

    data = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8"))
    dependency = verify_m673_source()
    if data.get("m673_dependency_freeze_sha256") != dependency["freeze_sha256"]:
        raise RuntimeError("M674 dependency on M673 source changed")
    if data.get("seeds") != SEEDS:
        raise RuntimeError("M674 seed reservation differs from source freeze")
    if data.get("environment") != ENVIRONMENT:
        raise RuntimeError("M674 source environment changed")
    for item in data["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M674 frozen source changed: {item['path']}")
    data["freeze_sha256"] = digest(SOURCE_FREEZE)
    return data


def freeze_cohort() -> None:
    source = verify_source()
    if COHORT_FREEZE.exists():
        raise RuntimeError("M674 cohort freeze already exists")
    artifacts = [EXP / "M-674_collection_manifest.json", EXP / "M-674_position_cohort.json"]
    for profile in SEEDS:
        prefix = EXP / f"M-674_source_{profile}"
        artifacts.extend([
            prefix.with_name(prefix.name + "_turns.jsonl"),
            prefix.with_name(prefix.name + "_panel.json"),
            prefix.with_name(prefix.name + "_console.log"),
        ])
    files = []
    for path in artifacts:
        if not path.is_file():
            raise FileNotFoundError(f"M674 cohort input missing: {path.name}")
        files.append({
            "path": str(path.relative_to(REPO)),
            "bytes": path.stat().st_size,
            "sha256": digest(path),
        })
    cohort = json.loads((EXP / "M-674_position_cohort.json").read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_COMPLETE_OUTCOMES_UNOPENED":
        raise RuntimeError("M674 cohort is not complete and sealed")
    if len(cohort.get("positions", [])) != 30 or cohort.get("split_counts") != {"development": 15, "heldout": 15}:
        raise RuntimeError("M674 cohort does not meet registered count/split")
    data = {
        "experiment": "M674",
        "kind": "position_cohort",
        "source_freeze_sha256": source["freeze_sha256"],
        "files": files,
        "positions": 30,
        "split_counts": cohort["split_counts"],
    }
    _save(COHORT_FREEZE, data)
    data["freeze_sha256"] = digest(COHORT_FREEZE)
    print(json.dumps({"path": str(COHORT_FREEZE), **data}, indent=2))


def verify_cohort() -> dict:
    source = verify_source()
    freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    if freeze.get("source_freeze_sha256") != source["freeze_sha256"]:
        raise RuntimeError("M674 cohort references another source freeze")
    for item in freeze["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M674 frozen cohort file changed: {item['path']}")
    freeze["freeze_sha256"] = digest(COHORT_FREEZE)
    return freeze


def freeze_development() -> None:
    cohort = verify_cohort()
    if DEVELOPMENT_FREEZE.exists():
        raise RuntimeError("M674 development freeze already exists")
    files = [
        EXP / "M-674_development_utilities.json",
        EXP / "M-674_development_analysis.json",
        ROOT / "scripts" / "m674_analyze.py",
    ]
    records = []
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(f"M674 development file missing: {path.name}")
        records.append({
            "path": str(path.relative_to(REPO)),
            "bytes": path.stat().st_size,
            "sha256": digest(path),
        })
    analysis = json.loads(files[1].read_text(encoding="utf-8"))
    if analysis.get("stage") != "development":
        raise RuntimeError("M674 development freeze cannot contain heldout analysis")
    data = {
        "experiment": "M674",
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
        raise RuntimeError("M674 development freeze references another cohort")
    for item in freeze["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M674 frozen development file changed: {item['path']}")
    freeze["freeze_sha256"] = digest(DEVELOPMENT_FREEZE)
    return freeze


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("source", "cohort", "development"))
    kind = parser.parse_args().kind
    {"source": freeze_source, "cohort": freeze_cohort, "development": freeze_development}[kind]()


if __name__ == "__main__":
    main()
