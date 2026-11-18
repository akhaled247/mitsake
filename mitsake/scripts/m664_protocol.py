"""Prepare/freeze M664 inputs and collect fresh validation games exactly once."""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import importlib.util
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from importlib import metadata

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "mitsake"
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXPERIMENTS / "M-664_retry1_data"
MACONDO = REPO / ".tools" / "macondo-v0.13.8"
MACONDO_EXE = MACONDO / "macondo.exe"
MACONDO_DATA = MACONDO / "data" / "lexica" / "gaddag"
PREREG = EXPERIMENTS / "M-664_outcome_supervised_value_preregistration.md"
AMENDMENT = EXPERIMENTS / "M-664_sampling_amendment.md"
TRAINING_DATA = EXPERIMENTS / "M-658_stage0_retry1_data"
SEED_DERIVATION = "M664:game-seed"
SPLITS = {"validation": (20294728, 300), "test": (20294428, 300)}
THREADS = 8
CAP_SECONDS = 3600.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def seed_bytes(seed: int) -> bytes:
    return hashlib.sha256(f"{SEED_DERIVATION}:{seed}".encode("utf-8")).digest()


def game_uid(seed: int) -> str:
    return "seed:" + base64.urlsafe_b64encode(seed_bytes(seed)).decode("ascii").rstrip("=")


def _repo_item(path: Path) -> dict[str, str]:
    return {"path": path.resolve().relative_to(REPO).as_posix(), "sha256": sha256(path)}


def _source_paths() -> list[Path]:
    paths = [
        Path(__file__).resolve(), ROOT / "scripts" / "m664_outcome_data.py",
        ROOT / "scripts" / "m664_train_outcome_model.py",
        ROOT / "scripts" / "m664_test_analysis.py",
        ROOT / "tests" / "test_m664_outcome_data.py",
        ROOT / "tests" / "test_m664_outcome_trainer.py",
        ROOT / "tests" / "test_m664_protocol.py",
        ROOT / "tests" / "test_m664_test_analysis.py",
        ROOT / "scrabble_engine" / "factorized_value.py",
        ROOT / "scripts" / "m657_dataset.py",
        ROOT / "scripts" / "m659_cpu_feasibility.py",
        ROOT / "scrabble_engine" / "native_bridge.py",
        ROOT / "scrabble_engine" / "board.py",
        ROOT / "scrabble_engine" / "lexicon.py",
        ROOT / "scrabble_engine" / "macondo_move.py",
        ROOT / "scrabble_engine" / "move_gen_context.py",
        ROOT / "scrabble_engine" / "tiles.py",
        ROOT / "scrabble_engine" / "evaluate.py",
        ROOT / "scrabble_engine" / "moves.py",
        ROOT / "scrabble_engine" / "rules.py",
        ROOT / "pyproject.toml",
        ROOT / "scrabble_native" / "Cargo.toml",
        ROOT / "scrabble_native" / "src" / "lib.rs",
        ROOT / "scrabble_native" / "src" / "movegen.rs",
        ROOT / "lexicons" / "nwl23.txt",
        PREREG, AMENDMENT,
        REPO / "docs" / "spec" / "RESEARCH-DIVERSITY-POLICY.md",
        REPO / "docs" / "plan" / "benchmark-seeds.md",
        REPO / "CONSTRAINTS.md",
        EXPERIMENTS / "M-664_schema_label_feasibility_audit.md",
        EXPERIMENTS / "M-664_post_M663_three_family_slate.md",
        EXPERIMENTS / "M-664_external_research_audit.md",
        EXPERIMENTS / "M-664_sampling_amendment.md",
        EXPERIMENTS / "M-664_terminal_score_replay_amendment.md",
        EXPERIMENTS / "M-664_validation_retry1_amendment.md",
        EXPERIMENTS / "M-664_cpu_training_feasibility.md",
        EXPERIMENTS / "M-664_cpu_training_feasibility.json",
        EXPERIMENTS / "M-658_stage0_retry1_data" / "implementation_freeze.json",
        EXPERIMENTS / "M-658_stage0_retry1_data" / "pilot_result.json",
    ]
    module = importlib.util.find_spec("scrabble_native")
    if module and module.origin:
        origin = Path(module.origin).resolve()
        if origin.is_relative_to(REPO.resolve()):
            paths.append(origin)
            if module.submodule_search_locations:
                paths.extend(Path(module.submodule_search_locations[0]).glob("scrabble_native*.pyd"))
    unique = {path.resolve() for path in paths}
    return sorted(unique, key=lambda item: item.as_posix())


def _native_runtime_artifacts() -> list[dict[str, str]]:
    """Fingerprint the loaded native extension even when Python installed it outside this checkout."""
    module = importlib.util.find_spec("scrabble_native")
    if module is None:
        return []
    candidates = [Path(module.origin)] if module.origin else []
    if module.submodule_search_locations:
        candidates.extend(Path(module.submodule_search_locations[0]).glob("scrabble_native*.pyd"))
    result = []
    for path in sorted({candidate.resolve() for candidate in candidates if candidate.is_file()}):
        result.append({"absolute_path": str(path), "sha256": sha256(path)})
    return result


def prepare(out_dir: Path = OUT) -> dict[str, Any]:
    if out_dir.exists():
        raise FileExistsError(f"M664 output directory already exists: {out_dir}")
    out_dir.mkdir(parents=True)
    manifests = {}
    for split, (start, count) in SPLITS.items():
        split_dir = out_dir / split
        split_dir.mkdir()
        seed_file = split_dir / "seeds.txt"
        seed_file.write_text(
            "# M664 deterministic per-game seeds (base64url SHA256)\n" + "\n".join(
                base64.urlsafe_b64encode(seed_bytes(seed)).decode("ascii").rstrip("=")
                for seed in range(start, start + count)
            ) + "\n", encoding="ascii",
        )
        config = {
            "description": f"M664 {split} NWL23 HASTY_BOT-vs-HASTY_BOT outcome dataset",
            "experimentId": f"M664-{split}", "lexicon": "NWL23",
            "letterDistribution": "English", "numGames": count, "threads": THREADS,
            "outputDir": ".", "block": True,
            "seedFile": str(seed_file.resolve()), "deterministic": True,
            "gamePairs": False,
            "player1": {"botCode": "HASTY_BOT"}, "player2": {"botCode": "HASTY_BOT"},
        }
        config_path = split_dir / "autoplay.config.json"
        config_path.write_text(json.dumps(config, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        manifests[split] = {
            "seed_start": start, "seed_count": count,
            "seed_file": _repo_item(seed_file), "config_file": _repo_item(config_path),
        }
    result = {
        "experiment_id": "M-664", "status": "PREPARED_NOT_COLLECTED",
        "seed_derivation": "SHA256(UTF8('M664:game-seed:<decimal-id>'))",
        "threads": THREADS, "cap_seconds": CAP_SECONDS, "splits": manifests,
    }
    path = out_dir / "collection_inputs.json"
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def freeze(out_dir: Path = OUT) -> dict[str, Any]:
    freeze_path = out_dir / "implementation_freeze.json"
    if freeze_path.exists():
        raise FileExistsError(f"refusing to replace M664 implementation freeze: {freeze_path}")
    inputs_path = out_dir / "collection_inputs.json"
    inputs = json.loads(inputs_path.read_text(encoding="utf-8"))
    if inputs.get("status") != "PREPARED_NOT_COLLECTED":
        raise ValueError("M664 seed/config inputs are not in the prepared state")
    pilot = json.loads((TRAINING_DATA / "pilot_result.json").read_text(encoding="utf-8"))
    if pilot.get("status") != "PASS" or pilot.get("outcomes_read") is not False:
        raise ValueError("M658 training pilot metadata does not certify the ID-only infrastructure run")
    for name, filename, key in (
        ("turn_log_sha256", "M658-stage0-retry1.txt", "turn_log_sha256"),
        ("game_log_sha256", "games-M658-stage0-retry1.txt", "game_log_sha256"),
    ):
        if sha256(TRAINING_DATA / filename) != pilot.get(key):
            raise ValueError(f"M658 {name} differs from its frozen pilot result")
    source_files = [_repo_item(path) for path in _source_paths()]
    training_files = [
        _repo_item(TRAINING_DATA / "M658-stage0-retry1.txt"),
        _repo_item(TRAINING_DATA / "games-M658-stage0-retry1.txt"),
        _repo_item(TRAINING_DATA / "pilot_result.json"),
    ]
    macondo = {
        "executable": _repo_item(MACONDO_EXE),
        "nwl23_kwg": _repo_item(MACONDO_DATA / "NWL23.kwg"),
        "nwl23_klv2": _repo_item(MACONDO_DATA / "NWL23.klv2"),
    }
    commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    manifest = {
        "experiment_id": "M-664", "status": "FROZEN_BEFORE_COLLECTION_AND_LABEL_ACCESS",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source_files": source_files, "m658_training_files": training_files,
        "native_runtime_artifacts": _native_runtime_artifacts(),
        "macondo": macondo, "macondo_source_commit": commit,
        "collection_inputs": _repo_item(inputs_path),
        "environment": {
            "python": sys.version,
            "python_implementation": platform.python_implementation(),
            "torch": metadata.version("torch"), "numpy": metadata.version("numpy"),
            "device": "cuda" if __import__("torch").cuda.is_available() else "cpu",
        },
        "validation_labels_read": False, "test_labels_read": False,
    }
    freeze_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def verify_implementation(out_dir: Path = OUT) -> dict[str, Any]:
    manifest = json.loads((out_dir / "implementation_freeze.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "FROZEN_BEFORE_COLLECTION_AND_LABEL_ACCESS":
        raise ValueError("invalid M664 implementation freeze")
    for item in manifest["source_files"] + manifest["m658_training_files"]:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 frozen source/input changed: {item['path']}")
    for item in manifest.get("native_runtime_artifacts", []):
        path = Path(item["absolute_path"])
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError("M664 native runtime artifact changed")
    collection_inputs_path = REPO / manifest["collection_inputs"]["path"]
    if sha256(collection_inputs_path) != manifest["collection_inputs"]["sha256"]:
        raise ValueError("M664 collection-input manifest changed")
    collection_inputs = json.loads(collection_inputs_path.read_text(encoding="utf-8"))
    for split in collection_inputs["splits"].values():
        for item in (split["seed_file"], split["config_file"]):
            path = REPO / item["path"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"M664 seed/config input changed: {item['path']}")
    for name, item in manifest["macondo"].items():
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 Macondo input changed: {name}")
    commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != manifest["macondo_source_commit"]:
        raise ValueError("pinned Macondo source commit changed")
    return manifest


def validate_ids(split: str, out_dir: Path = OUT) -> dict[str, Any]:
    if split not in SPLITS:
        raise ValueError("only reserved validation/test splits are supported")
    _, count = SPLITS[split]
    folder = out_dir / split
    turn_path = folder / f"M664-{split}.txt"
    game_path = folder / f"games-M664-{split}.txt"
    stdout_path = folder / "macondo.stdout.log"
    if not all(path.is_file() for path in (turn_path, game_path, stdout_path)):
        raise FileNotFoundError("incomplete M664 Macondo outputs")
    if f"Starting {count} games" not in stdout_path.read_text(encoding="utf-8", errors="replace"):
        raise ValueError("Macondo autoplay did not acknowledge the requested game count")
    expected = {game_uid(seed) for seed in range(*_seed_range(split))}
    with game_path.open(encoding="utf-8-sig", newline="") as stream:
        game_reader = csv.reader(stream)
        header = next(game_reader, [])
        if not header or header[0] != "gameID":
            raise ValueError("M664 game-summary header mismatch")
        game_ids = [row[0] for row in game_reader if row]
    with turn_path.open(encoding="utf-8-sig", newline="") as stream:
        turn_reader = csv.reader(stream)
        header = next(turn_reader, [])
        if header[:2] != ["playerID", "gameID"]:
            raise ValueError("M664 turn-log ID header mismatch")
        turn_ids = set()
        turn_rows = 0
        for row in turn_reader:
            if len(row) < 2:
                raise ValueError("malformed M664 turn row")
            turn_ids.add(row[1])
            turn_rows += 1
    if len(game_ids) != count or len(set(game_ids)) != count or set(game_ids) != expected:
        raise ValueError("M664 game IDs differ from the frozen seed block")
    if turn_rows == 0 or turn_ids != expected:
        raise ValueError("M664 turn IDs fail exact game coverage")
    return {"status": "PASS", "split": split, "games": count, "turn_rows": turn_rows,
            "exact_seed_coverage": True, "turn_log_sha256": sha256(turn_path),
            "game_log_sha256": sha256(game_path), "stdout_sha256": sha256(stdout_path),
            "outcomes_read": False}


def _seed_range(split: str) -> tuple[int, int]:
    start, count = SPLITS[split]
    return start, start + count


def collect_validation(out_dir: Path = OUT) -> dict[str, Any]:
    frozen = verify_implementation(out_dir)
    validation_dir = out_dir / "validation"
    stdout_path = validation_dir / "macondo.stdout.log"
    if stdout_path.exists():
        raise FileExistsError("M664 validation collection already attempted; block is retired")
    command = f'autoplay "{(validation_dir / "autoplay.config.json").resolve()}"'
    env = os.environ.copy()
    env["GOMAXPROCS"] = str(THREADS)
    started = time.monotonic()
    with stdout_path.open("wb") as output:
        process = subprocess.Popen([str(MACONDO_EXE), command], cwd=validation_dir,
                                   stdout=output, stderr=subprocess.STDOUT, env=env)
        try:
            process.communicate(timeout=CAP_SECONDS)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            raise TimeoutError("M664 validation collection exceeded 3600s; seed block retired")
    if process.returncode != 0:
        raise RuntimeError(f"M664 Macondo exited {process.returncode}; seed block retired")
    audit = validate_ids("validation", out_dir)
    audit["elapsed_seconds"] = time.monotonic() - started
    audit["implementation_freeze_sha256"] = sha256(out_dir / "implementation_freeze.json")
    audit["status"] = "PASS" if audit["games"] == 300 else "FAIL"
    result_path = validation_dir / "id_only_audit.json"
    result_path.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return audit


def freeze_data_inputs(out_dir: Path = OUT) -> dict[str, Any]:
    verify_implementation(out_dir)
    validation_audit = json.loads((out_dir / "validation" / "id_only_audit.json").read_text(encoding="utf-8"))
    if validation_audit.get("status") != "PASS" or validation_audit.get("outcomes_read") is not False:
        raise ValueError("validation ID-only audit must pass before data input freeze")
    pilot = json.loads((TRAINING_DATA / "pilot_result.json").read_text(encoding="utf-8"))
    if pilot.get("status") != "PASS" or pilot.get("outcomes_read") is not False:
        raise ValueError("M658 pilot must remain ID-only and infrastructure-valid")
    paths = [
        TRAINING_DATA / "M658-stage0-retry1.txt", TRAINING_DATA / "games-M658-stage0-retry1.txt",
        TRAINING_DATA / "pilot_result.json",
        out_dir / "validation" / "M664-validation.txt",
        out_dir / "validation" / "games-M664-validation.txt",
        out_dir / "validation" / "autoplay.config.json",
        out_dir / "validation" / "seeds.txt",
        out_dir / "validation" / "id_only_audit.json",
    ]
    manifest = {
        "experiment_id": "M-664", "status": "FROZEN_BEFORE_TRAINING_LABEL_ACCESS",
        "data_files": [_repo_item(path) for path in paths],
        "validation_labels_read": False, "test_labels_read": False,
        "validation_games": 300,
    }
    output = out_dir / "training_input_freeze.json"
    if output.exists():
        raise FileExistsError("refusing to replace M664 training input freeze")
    output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def freeze_test(out_dir: Path = OUT) -> dict[str, Any]:
    """Bind the selected checkpoint, analysis pipeline, and test inputs before test collection/access."""
    implementation = verify_implementation(out_dir)
    result_path = EXPERIMENTS / "M-664_training_results.json"
    result = json.loads(result_path.read_text(encoding="utf-8"))
    if result.get("status") != "COMPLETE" or not result.get("selected_checkpoint"):
        raise ValueError("M664 training must complete and select a checkpoint before test freeze")
    checkpoint = Path(result["selected_checkpoint"])
    train_inputs = json.loads((out_dir / "training_input_freeze.json").read_text(encoding="utf-8"))
    if train_inputs.get("status") != "FROZEN_BEFORE_TRAINING_LABEL_ACCESS":
        raise ValueError("training input freeze is invalid")
    for item in train_inputs.get("data_files", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 training/validation data changed: {item['path']}")
    baseline = EXPERIMENTS / "M-664_checkpoints" / "M664_baseline.pt"
    artifacts = [
        result_path, checkpoint, baseline,
        OUT / "training.npz", OUT / "training.audit.json",
        OUT / "validation.npz", OUT / "validation.audit.json",
        OUT / "training_input_freeze.json", out_dir / "implementation_freeze.json",
    ]
    artifacts.extend(REPO / item["path"] for item in implementation["macondo"].values())
    test_manifest = json.loads((out_dir / "collection_inputs.json").read_text(encoding="utf-8"))["splits"]["test"]
    artifacts.extend([REPO / test_manifest["seed_file"]["path"], REPO / test_manifest["config_file"]["path"]])
    for path in artifacts:
        if not path.is_file():
            raise FileNotFoundError(f"required frozen M664 artifact missing: {path}")
    destination = out_dir / "test_freeze.json"
    if destination.exists():
        raise FileExistsError("refusing to replace M664 sealed-test freeze")
    frozen = {
        "experiment_id": "M-664", "status": "FROZEN_BEFORE_TEST_LABEL_ACCESS",
        "source_files": implementation["source_files"],
        "frozen_artifacts": [_repo_item(path) for path in artifacts],
        "selected_checkpoint_sha256": sha256(checkpoint),
        "training_result_sha256": sha256(result_path),
        "macondo_source_commit": implementation["macondo_source_commit"],
        "test_seed_config": test_manifest,
        "test_labels_read": False,
    }
    destination.write_text(json.dumps(frozen, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return frozen


def collect_test(out_dir: Path = OUT) -> dict[str, Any]:
    frozen = json.loads((out_dir / "test_freeze.json").read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS" or frozen.get("test_labels_read") is not False:
        raise ValueError("M664 test collection requires a pre-label-access freeze")
    for item in frozen["source_files"] + frozen["frozen_artifacts"]:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 test freeze changed: {item['path']}")
    commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != frozen["macondo_source_commit"]:
        raise ValueError("M664 test Macondo source commit differs from frozen input")
    test_dir = out_dir / "test"
    stdout_path = test_dir / "macondo.stdout.log"
    if stdout_path.exists():
        raise FileExistsError("M664 test collection already attempted; seed block is retired")
    command = f'autoplay "{(test_dir / "autoplay.config.json").resolve()}"'
    env = os.environ.copy()
    env["GOMAXPROCS"] = str(THREADS)
    started = time.monotonic()
    with stdout_path.open("wb") as output:
        process = subprocess.Popen([str(MACONDO_EXE), command], cwd=test_dir,
                                   stdout=output, stderr=subprocess.STDOUT, env=env)
        try:
            process.communicate(timeout=CAP_SECONDS)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            raise TimeoutError("M664 test collection exceeded 3600s; seed block retired")
    if process.returncode != 0:
        raise RuntimeError(f"M664 test Macondo exited {process.returncode}; seed block retired")
    audit = validate_ids("test", out_dir)
    audit["elapsed_seconds"] = time.monotonic() - started
    audit["test_freeze_sha256"] = sha256(out_dir / "test_freeze.json")
    (test_dir / "id_only_audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return audit


def freeze_test_inputs(out_dir: Path = OUT) -> dict[str, Any]:
    frozen = json.loads((out_dir / "test_freeze.json").read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS":
        raise ValueError("M664 test freeze missing")
    for item in frozen.get("source_files", []) + frozen.get("frozen_artifacts", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 pre-test freeze changed: {item['path']}")
    audit_path = out_dir / "test" / "id_only_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("status") != "PASS" or audit.get("outcomes_read") is not False:
        raise ValueError("M664 test ID-only coverage audit must pass before label access")
    paths = [
        TRAINING_DATA / "M658-stage0-retry1.txt", TRAINING_DATA / "games-M658-stage0-retry1.txt",
        out_dir / "validation" / "M664-validation.txt", out_dir / "validation" / "games-M664-validation.txt",
        out_dir / "validation" / "autoplay.config.json", out_dir / "validation" / "seeds.txt",
        out_dir / "validation" / "id_only_audit.json",
        out_dir / "test" / "M664-test.txt", out_dir / "test" / "games-M664-test.txt",
        out_dir / "test" / "autoplay.config.json", out_dir / "test" / "seeds.txt", audit_path,
        out_dir / "training.npz", out_dir / "training.audit.json",
        out_dir / "validation.npz", out_dir / "validation.audit.json",
        out_dir / "training_input_freeze.json", out_dir / "test_freeze.json",
    ]
    manifest = {
        "experiment_id": "M-664", "status": "FROZEN_BEFORE_TEST_LABEL_ACCESS",
        "data_files": [_repo_item(path) for path in paths],
        "test_games": 300, "test_labels_read": False,
        "selected_checkpoint_sha256": frozen["selected_checkpoint_sha256"],
        "training_result_sha256": frozen["training_result_sha256"],
    }
    target = out_dir / "test_input_freeze.json"
    if target.exists():
        raise FileExistsError("refusing to replace M664 test data freeze")
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "freeze", "verify", "collect-validation", "audit-validation", "freeze-data", "freeze-test", "collect-test", "freeze-test-data"))
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare()
    elif args.command == "freeze":
        result = freeze()
    elif args.command == "verify":
        result = verify_implementation()
    elif args.command == "collect-validation":
        result = collect_validation()
    elif args.command == "audit-validation":
        result = validate_ids("validation")
    elif args.command == "freeze-data":
        result = freeze_data_inputs()
    elif args.command == "freeze-test":
        result = freeze_test()
    elif args.command == "collect-test":
        result = collect_test()
    else:
        result = freeze_test_inputs()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
