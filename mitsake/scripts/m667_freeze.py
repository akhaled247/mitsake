"""Run M667 precollection gates and create its immutable source/runtime freeze."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-667_implementation_freeze.json"
SEED_START = 20296048
SEED_END = 20296127


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def tracked_inputs() -> list[Path]:
    paths = {
        ROOT / "docs/spec/RESEARCH-DIVERSITY-POLICY.md",
        ROOT / "docs/plan/benchmark-seeds.md",
        EXP / "M-667_online_bayesian_action_model_preregistration.md",
        EXP / "M-667_seed_reservation.md",
        EXP / "M-667_split_stream_amendment.md",
        ROOT / "mitsake/scripts/m667_freeze.py",
        ROOT / "mitsake/scripts/m667_collect.py",
        ROOT / "mitsake/scripts/m667_score.py",
        ROOT / "mitsake/scripts/m632_score_phase_policy.py",
        ROOT / "mitsake/scrabble_engine/bayesian_action_mixture.py",
        ROOT / "mitsake/scrabble_engine/klv2_reader.py",
        ROOT / "mitsake/lexicons/nwl23.txt",
    }
    paths.update((ROOT / "mitsake/scrabble_engine").glob("*.py"))
    paths.update((ROOT / "mitsake/scrabble_native/src").glob("*.rs"))
    paths.update((ROOT / "mitsake/tests").glob("test_*m667*.py"))
    paths.update((ROOT / "mitsake/tests").glob("test_bayesian_action_mixture.py"))
    paths.update({
        ROOT / ".tools/macondo-v0.13.9/macondo.exe",
        ROOT / ".tools/macondo-v0.13.9/data/lexica/NWL23.wmp",
        ROOT / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.kwg",
        ROOT / ".tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2",
        ROOT / ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2",
        ROOT / ".tools/macondo-v0.13.9/data/letterdistributions/english",
        ROOT / ".tools/macondo-v0.13.9/data/strategy/default/winpct.csv",
        ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
        ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll",
    })
    onnx_model = ROOT / ".tools/macondo-v0.13.9/data/strategy/default/models/macondo-tf/1/model.onnx"
    paths.add(onnx_model)
    return sorted(paths)


def main() -> int:
    if FREEZE.exists():
        raise FileExistsError(f"refusing to overwrite {FREEZE}")
    seed_ledger = (ROOT / "docs/plan/benchmark-seeds.md").read_text(encoding="utf-8")
    if "20296028-20296047" not in seed_ledger:
        raise RuntimeError("M666 retirement/reservation boundary is absent from the live seed ledger")
    prereg = (EXP / "M-667_online_bayesian_action_model_preregistration.md").read_text(encoding="utf-8")
    if "20296048" not in prereg or "20296127" not in prereg:
        raise RuntimeError("M667 seed range is absent from the preregistration")
    reservation = (EXP / "M-667_seed_reservation.md").read_text(encoding="utf-8")
    if any(value not in reservation for value in ("20296048-20296127", "20296048-20296087", "20296088-20296127")):
        raise RuntimeError("M667 seed reservation does not match the frozen split")

    command = [str(ENGINE / ".venv/Scripts/python.exe"), "-m", "pytest",
               "tests/test_bayesian_action_mixture.py", "tests/test_m667_score.py",
               "tests/test_m666_analyze.py", "--tb=line", "--override-ini", "addopts=", "-q"]
    test = subprocess.run(command, cwd=ENGINE, text=True, capture_output=True, check=False)
    if test.returncode:
        raise RuntimeError(f"precollection test gate failed ({test.returncode}):\n{test.stdout}\n{test.stderr}")

    sys.path.insert(0, str(ENGINE))
    import numpy
    import scrabble_native.scrabble_native as native_extension
    from scrabble_engine.klv2_reader import DEFAULT_KLV2, lexicon_uses_klv2
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if lexicon.name.lower() != "nwl23" or not lexicon_uses_klv2(lexicon.name):
        raise RuntimeError("NWL23/KLv2 runtime preflight failed")
    native = Path(native_extension.__file__).resolve()
    paths = tracked_inputs()
    paths.append(native)
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"frozen input missing: {missing}")
    root_resolved = ROOT.resolve()
    files = []
    for path in sorted(set(paths)):
        try:
            display = str(path.resolve().relative_to(root_resolved))
        except ValueError:
            display = str(path.resolve())
        files.append({"path": display, "sha256": digest(path), "bytes": path.stat().st_size})

    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                          capture_output=True, check=True).stdout.strip()
    freeze = {
        "experiment_id": "M-667",
        "status": "FROZEN_BEFORE_COLLECTION_AND_SCORING",
        "created_utc": "2026-11-16",
        "seed_range": [SEED_START, SEED_END],
        "development": {"game_indices": [0, 39], "seed_range": [20296048, 20296087]},
        "heldout": {"game_indices": [40, 79], "seed_range": [20296088, 20296127]},
        "games": 80,
        "max_turns": 16,
        "deadline_seconds": 3600,
        "collection_attempts": 1,
        "python_executable": str(ENGINE / ".venv/Scripts/python.exe"),
        "python": sys.version,
        "platform": platform.platform(),
        "packages": {
            "numpy": numpy.__version__,
            "pytest": importlib.metadata.version("pytest"),
        },
        "native_extension": str(native),
        "active_lexicon": str(default_lexicon_path()),
        "active_klv2": str(DEFAULT_KLV2),
        "opponent": "Macondo v0.13.9 SIMMING_BOT / NWL23 / one thread",
        "collector": {
            "search_candidates": 12,
            "search_trials": 8,
            "search_rollout_depth": 2,
            "search_rollout_depth_ms_cap": 1200,
            "search_candidate_pool": "equity_score_union",
            "search_reply_eval": "max_score",
            "search_rollout_utility": "legacy",
            "seat_assignment": "alternating by game index; no rack-preserving swaps",
            "capture": "acting Macondo rack only",
            "turn_streams": "separate development and heldout files",
        },
        "scoring": {
            "gamma_grid": [0.75, 1.0, 1.25, 1.5, 2.0],
            "baseline_gamma": 1.25,
            "temperature": 6.0,
            "eligible": "legal Macondo play and bag_count_before >= 10",
            "heldout_minimum": {"game_groups": 30, "actions": 250},
            "mean_gain_minimum_nats_per_action": 0.01,
            "bootstrap": {"replicates": 10000, "seed": 6675001, "cluster": "game"},
        },
        "test_gate": {"command": command, "returncode": test.returncode,
                      "stdout": test.stdout.strip(), "stderr": test.stderr.strip()},
        "git_head": head,
        "worktree_dirty": True,
        "frozen_files": files,
    }
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "frozen_files": len(files),
                      "tests": test.stdout.strip(), "freeze": str(FREEZE.relative_to(ROOT))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
