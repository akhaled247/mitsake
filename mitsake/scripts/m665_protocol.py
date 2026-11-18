"""Prepare, freeze, collect, and ID-audit M665 endgame-discovery inputs."""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import importlib.util
from importlib import metadata
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "mitsake"
OUT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-665_data"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.8"
MACONDO_EXE = MACONDO_DIR / "macondo.exe"
MACONDO_GADDAG = MACONDO_DIR / "data" / "lexica" / "gaddag"
M595_FREEZE = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-595_implementation_freeze.json"
CORRECTION = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-665_source_correction_amendment.md"
SEED_DOMAIN = "M665:game-seed"
THREADS = 8
CAP_SECONDS = 3600.0
SPLITS = {"development": (20295028, 400), "heldout": (20295428, 600)}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def seed_bytes(seed: int) -> bytes:
    return hashlib.sha256(f"{SEED_DOMAIN}:{seed}".encode("utf-8")).digest()


def game_uid(seed: int) -> str:
    return "seed:" + base64.urlsafe_b64encode(seed_bytes(seed)).decode("ascii").rstrip("=")


def repo_item(path: Path) -> dict[str, str]:
    return {"path": path.resolve().relative_to(REPO).as_posix(), "sha256": sha256(path)}


def _runtime_artifacts() -> list[dict[str, str]]:
    spec = importlib.util.find_spec("scrabble_native")
    if spec is None:
        return []
    candidates = [Path(spec.origin)] if spec.origin else []
    if spec.submodule_search_locations:
        candidates.extend(Path(spec.submodule_search_locations[0]).glob("scrabble_native*.pyd"))
    return [
        {"absolute_path": str(path), "sha256": sha256(path)}
        for path in sorted({item.resolve() for item in candidates if item.is_file()})
    ]


def _source_paths() -> list[Path]:
    paths = [
        Path(__file__).resolve(), ROOT / "scripts" / "m665_endgame.py",
        ROOT / "tests" / "test_m665_endgame.py",
        ROOT / "scrabble_engine" / "agents.py",
        ROOT / "scrabble_engine" / "board.py",
        ROOT / "scrabble_engine" / "endgame.py",
        ROOT / "scrabble_engine" / "game.py",
        ROOT / "scrabble_engine" / "lexicon.py",
        ROOT / "scrabble_engine" / "macondo_move.py",
        ROOT / "scrabble_engine" / "macondo_match.py",
        ROOT / "scrabble_engine" / "moves.py",
        ROOT / "scrabble_engine" / "move_gen_context.py",
        ROOT / "scrabble_engine" / "native_bridge.py",
        ROOT / "scrabble_engine" / "rules.py",
        ROOT / "scrabble_engine" / "search_stats.py",
        ROOT / "scrabble_engine" / "tiles.py",
        ROOT / "scripts" / "m657_dataset.py",
        ROOT / "pyproject.toml",
        ROOT / "scrabble_native" / "Cargo.toml",
        ROOT / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "scrabble_native" / "src" / "lib.rs",
        ROOT / "scrabble_native" / "src" / "movegen.rs",
        ROOT / "scrabble_native" / "src" / "search.rs",
        ROOT / "lexicons" / "nwl23.txt",
        REPO / "mitsake" / ".venv" / "pyvenv.cfg",
        REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-665_threshold8_exact_endgame_preregistration.md",
        REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-665_budget_amendment.md",
        CORRECTION,
        REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-665_post_M664_three_family_slate.md",
        REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-595_implementation_freeze.json",
        REPO / "docs" / "spec" / "RESEARCH-DIVERSITY-POLICY.md",
        REPO / "docs" / "plan" / "benchmark-seeds.md",
        REPO / "CONSTRAINTS.md",
    ]
    m619 = ROOT / "scripts" / "m619_adversarial_position_discovery.py"
    paths.append(m619)  # independent exact-oracle implementation lineage; M665 does not import its cohort
    paths.extend((ROOT / "scrabble_engine").glob("*.py"))
    paths.extend((ROOT / "scrabble_native" / "src").glob("*.rs"))
    cargo_lock = ROOT / "scrabble_native" / "Cargo.lock"
    if cargo_lock.is_file():
        paths.append(cargo_lock)
    module = importlib.util.find_spec("scrabble_native")
    if module and module.origin:
        origin = Path(module.origin).resolve()
        if origin.is_relative_to(REPO.resolve()):
            paths.append(origin)
            if module.submodule_search_locations:
                paths.extend(Path(module.submodule_search_locations[0]).glob("scrabble_native*.pyd"))
    return sorted({path.resolve() for path in paths}, key=lambda item: item.as_posix())


def prepare(out_dir: Path = OUT) -> dict[str, Any]:
    if out_dir.exists():
        raise FileExistsError(f"refusing to overwrite M665 output directory: {out_dir}")
    out_dir.mkdir(parents=True)
    split_rows = {}
    for split, (start, count) in SPLITS.items():
        folder = out_dir / split
        folder.mkdir()
        seed_path = folder / "seeds.txt"
        seed_path.write_text(
            "# M665 SHA256-derived deterministic Macondo seeds\n" + "\n".join(
                base64.urlsafe_b64encode(seed_bytes(seed)).decode("ascii").rstrip("=")
                for seed in range(start, start + count)
            ) + "\n", encoding="ascii",
        )
        config = {
            "description": f"M665 {split} NWL23 HASTY_BOT state discovery",
            "experimentId": f"M665-{split}", "lexicon": "NWL23",
            "letterDistribution": "English", "numGames": count, "threads": THREADS,
            "outputDir": ".", "block": True,
            "seedFile": str(seed_path.resolve()), "deterministic": True,
            "gamePairs": False,
            "player1": {"botCode": "HASTY_BOT"}, "player2": {"botCode": "HASTY_BOT"},
        }
        config_path = folder / "autoplay.config.json"
        config_path.write_text(json.dumps(config, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        split_rows[split] = {
            "seed_start": start, "seed_count": count,
            "seed_file": repo_item(seed_path), "config_file": repo_item(config_path),
        }
    manifest = {
        "experiment_id": "M-665", "status": "PREPARED_NOT_COLLECTED",
        "seed_derivation": "base64url(SHA256(UTF8('M665:game-seed:<decimal-id>'))) without padding",
        "threads": THREADS, "cap_seconds": CAP_SECONDS, "splits": split_rows,
    }
    (out_dir / "collection_inputs.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def freeze(out_dir: Path = OUT) -> dict[str, Any]:
    target = out_dir / "implementation_freeze.json"
    if target.exists():
        raise FileExistsError("refusing to replace M665 implementation freeze")
    inputs_path = out_dir / "collection_inputs.json"
    inputs = json.loads(inputs_path.read_text(encoding="utf-8"))
    if inputs.get("status") != "PREPARED_NOT_COLLECTED":
        raise ValueError("M665 collection inputs are not prepared")
    if not M595_FREEZE.is_file() or json.loads(M595_FREEZE.read_text(encoding="utf-8")).get("status") not in {
        "PRE_RUN_IMPLEMENTATION_FREEZE", "PASS", "FROZEN_BEFORE_COLLECTION",
    }:
        raise ValueError("M595 reference package freeze is missing or invalid")
    source_files = [repo_item(path) for path in _source_paths()]
    macondo = {
        "executable": repo_item(MACONDO_EXE),
        "nwl23_kwg": repo_item(MACONDO_GADDAG / "NWL23.kwg"),
        "nwl23_klv2": repo_item(MACONDO_GADDAG / "NWL23.klv2"),
    }
    commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    manifest = {
        "experiment_id": "M-665", "status": "FROZEN_BEFORE_COLLECTION_AND_VALUE_ACCESS",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source_files": source_files, "native_runtime_artifacts": _runtime_artifacts(),
        "macondo": macondo, "macondo_source_commit": commit,
        "m595_reference_freeze": repo_item(M595_FREEZE),
        "collection_inputs": repo_item(inputs_path),
        "development_seed_range": [SPLITS["development"][0], sum(SPLITS["development"]) - 1],
        "heldout_seed_range": [SPLITS["heldout"][0], sum(SPLITS["heldout"]) - 1],
        "python": sys.version, "python_implementation": platform.python_implementation(),
        "numpy_version": metadata.version("numpy"),
        "scrabble_engine": os.environ.get("SCRABBLE_ENGINE", "rust"),
        "heldout_values_read": False,
    }
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def active_freeze_path(out_dir: Path = OUT) -> Path:
    retry5 = out_dir / "corrected_implementation_freeze_retry5.json"
    retry4 = out_dir / "corrected_implementation_freeze_retry4.json"
    retry3 = out_dir / "corrected_implementation_freeze_retry3.json"
    retry2 = out_dir / "corrected_implementation_freeze_retry2.json"
    corrected = out_dir / "corrected_implementation_freeze.json"
    return retry5 if retry5.is_file() else retry4 if retry4.is_file() else retry3 if retry3.is_file() else retry2 if retry2.is_file() else corrected if corrected.is_file() else out_dir / "implementation_freeze.json"


def _freeze_lineage_hashes(path: Path) -> set[str]:
    lineage = set()
    current = path
    while current.is_file() and current not in lineage:
        digest = sha256(current)
        lineage.add(digest)
        data = json.loads(current.read_text(encoding="utf-8"))
        parent = data.get("supersedes_freeze", {}).get("path")
        if not parent:
            break
        current = REPO / parent
    return lineage


def freeze_correction(out_dir: Path = OUT, attempt: str = "retry2") -> dict[str, Any]:
    target = out_dir / f"corrected_implementation_freeze_{attempt}.json"
    if target.exists():
        raise FileExistsError("refusing to replace M665 correction freeze")
    original_path = out_dir / "implementation_freeze.json"
    previous_path = active_freeze_path(out_dir)
    prior_lineage = _freeze_lineage_hashes(previous_path)
    raw_path = out_dir / "raw_input_freeze.json"
    original = json.loads(original_path.read_text(encoding="utf-8"))
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    if original.get("status") != "FROZEN_BEFORE_COLLECTION_AND_VALUE_ACCESS":
        raise ValueError("original M665 implementation freeze is missing")
    if raw.get("status") != "FROZEN_BEFORE_ROOT_VALUE_ACCESS" or raw.get("heldout_values_read") is not False:
        raise ValueError("M665 raw inputs are not frozen before values")
    for item in raw["data_files"]:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M665 raw input changed: {item['path']}")
    if not CORRECTION.is_file():
        raise FileNotFoundError(CORRECTION)
    for item in original["macondo"].values():
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M665 Macondo artifact changed: {item['path']}")
    for split in json.loads((out_dir / "collection_inputs.json").read_text(encoding="utf-8"))["splits"].values():
        for item in (split["seed_file"], split["config_file"]):
            path = REPO / item["path"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"M665 collection input changed: {item['path']}")
    manifest = {
        "experiment_id": "M-665", "status": "CORRECTED_FROZEN_BEFORE_ROOT_VALUE_ACCESS",
        "supersedes_implementation_freeze_sha256": sha256(original_path),
        "supersedes_freeze": repo_item(previous_path),
        "raw_input_freeze": repo_item(raw_path),
        "correction_amendment": repo_item(CORRECTION),
        "source_files": [repo_item(path) for path in _source_paths()],
        "native_runtime_artifacts": _runtime_artifacts(),
        "prebuilt_public_roots": [],
        "heldout_values_read": False,
        "reason": "correct Macondo starter-seat assumption in public replay; raw logs and study design unchanged",
    }
    for split in SPLITS:
        roots_path = out_dir / split / "roots.json"
        if roots_path.is_file():
            roots = json.loads(roots_path.read_text(encoding="utf-8"))
            if roots.get("values_read") is not False or roots.get("status") != "ROOTS_FROZEN_NO_VALUES":
                raise ValueError(f"M665 {split} roots already have value access")
            if roots.get("source_freeze_sha256") not in prior_lineage:
                raise ValueError(f"M665 {split} roots are outside the frozen source lineage")
            manifest["prebuilt_public_roots"].append(repo_item(roots_path))
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def verify(out_dir: Path = OUT) -> dict[str, Any]:
    freeze_path = active_freeze_path(out_dir)
    manifest = json.loads(freeze_path.read_text(encoding="utf-8"))
    authority = manifest
    if manifest.get("status") == "CORRECTED_FROZEN_BEFORE_ROOT_VALUE_ACCESS":
        original_path = out_dir / "implementation_freeze.json"
        authority = json.loads(original_path.read_text(encoding="utf-8"))
        previous = REPO / manifest["supersedes_freeze"]["path"]
        if not previous.is_file() or sha256(previous) != manifest["supersedes_freeze"]["sha256"]:
            raise ValueError("M665 superseded freeze changed")
        raw_path = out_dir / "raw_input_freeze.json"
        if sha256(original_path) != manifest["supersedes_implementation_freeze_sha256"]:
            raise ValueError("M665 original implementation freeze changed")
        if sha256(raw_path) != manifest["raw_input_freeze"]["sha256"]:
            raise ValueError("M665 raw input freeze changed")
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
        for item in raw["data_files"]:
            path = REPO / item["path"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"M665 raw input changed: {item['path']}")
        for item in manifest.get("prebuilt_public_roots", []):
            path = REPO / item["path"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"M665 public roots changed: {item['path']}")
    elif manifest.get("status") != "FROZEN_BEFORE_COLLECTION_AND_VALUE_ACCESS":
        raise ValueError("invalid M665 implementation freeze")
    for item in manifest["source_files"]:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M665 frozen source changed: {item['path']}")
    for item in manifest.get("native_runtime_artifacts", []):
        path = Path(item["absolute_path"])
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError("M665 native runtime artifact changed")
    for name, item in authority["macondo"].items():
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M665 Macondo artifact changed: {name}")
    inputs = json.loads((out_dir / "collection_inputs.json").read_text(encoding="utf-8"))
    for split in inputs["splits"].values():
        for item in (split["seed_file"], split["config_file"]):
            path = REPO / item["path"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"M665 seed/config changed: {item['path']}")
    if sha256(M595_FREEZE) != authority["m595_reference_freeze"]["sha256"]:
        raise ValueError("M595 reference freeze changed")
    commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != authority["macondo_source_commit"]:
        raise ValueError("pinned Macondo source commit changed")
    return manifest


def collect(split: str, out_dir: Path = OUT) -> dict[str, Any]:
    if split not in SPLITS:
        raise ValueError(f"unknown M665 split: {split}")
    freeze_manifest = verify(out_dir)
    folder = out_dir / split
    stdout_path = folder / "macondo.stdout.log"
    if stdout_path.exists():
        raise FileExistsError(f"M665 {split} collection already attempted; retire this seed block")
    label = "development" if split == "development" else "heldout"
    expected_count = SPLITS[split][1]
    env = os.environ.copy()
    env["GOMAXPROCS"] = str(THREADS)
    command = f'autoplay "{(folder / "autoplay.config.json").resolve()}"'
    started = time.monotonic()
    with stdout_path.open("wb") as output:
        process = subprocess.Popen([str(MACONDO_EXE), command], cwd=folder,
                                   stdout=output, stderr=subprocess.STDOUT, env=env)
        try:
            process.communicate(timeout=CAP_SECONDS)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            raise TimeoutError(f"M665 {label} collection exceeded cap; retire seed block")
    if process.returncode != 0:
        raise RuntimeError(f"M665 {label} Macondo exited {process.returncode}; retire seed block")
    turn_path = folder / f"M665-{split}.txt"
    game_path = folder / f"games-M665-{split}.txt"
    if not turn_path.is_file() or not game_path.is_file():
        raise FileNotFoundError("M665 collection did not produce both expected logs")
    result = {
        "experiment_id": "M-665", "split": split, "status": "COLLECTED_UNAUDITED",
        "requested_games": expected_count, "implementation_freeze_sha256": sha256(out_dir / "implementation_freeze.json"),
        "turn_log_sha256": sha256(turn_path), "game_log_sha256": sha256(game_path),
        "stdout_sha256": sha256(stdout_path), "elapsed_seconds": time.monotonic() - started,
        "values_read": False,
    }
    report_path = folder / "collection_result.json"
    report_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def audit_ids(split: str, out_dir: Path = OUT) -> dict[str, Any]:
    if split not in SPLITS:
        raise ValueError(f"unknown M665 split: {split}")
    verify(out_dir)
    folder = out_dir / split
    turn_path = folder / f"M665-{split}.txt"
    game_path = folder / f"games-M665-{split}.txt"
    if not all(path.is_file() for path in (turn_path, game_path)):
        raise FileNotFoundError("M665 collection logs are missing")
    start, count = SPLITS[split]
    expected = {game_uid(seed) for seed in range(start, start + count)}
    with game_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or reader.fieldnames[0] != "gameID":
            raise ValueError("M665 game-log ID header mismatch")
        game_ids = [row["gameID"] for row in reader]
    if len(game_ids) != count or len(set(game_ids)) != count or set(game_ids) != expected:
        raise ValueError("M665 game IDs do not exactly match reserved seeds")
    turn_ids: set[str] = set()
    turn_rows = 0
    with turn_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or reader.fieldnames[:2] != ["playerID", "gameID"]:
            raise ValueError("M665 turn-log ID header mismatch")
        for row in reader:
            uid = row["gameID"]
            if uid not in expected:
                raise ValueError(f"unexpected M665 turn game ID {uid!r}")
            turn_ids.add(uid)
            turn_rows += 1
    if turn_ids != expected or turn_rows < count:
        raise ValueError("M665 turn-log game coverage mismatch")
    result = {
        "experiment_id": "M-665", "split": split, "status": "PASS",
        "games": count, "turn_rows": turn_rows, "exact_seed_coverage": True,
        "values_read": False, "turn_log_sha256": sha256(turn_path),
        "game_log_sha256": sha256(game_path),
    }
    audit_path = folder / "id_only_audit.json"
    if audit_path.exists():
        raise FileExistsError("refusing to overwrite M665 ID-only audit")
    audit_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def freeze_raw_inputs(out_dir: Path = OUT) -> dict[str, Any]:
    verify(out_dir)
    inputs = []
    for split in SPLITS:
        folder = out_dir / split
        audit_path = folder / "id_only_audit.json"
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        if audit.get("status") != "PASS" or audit.get("values_read") is not False:
            raise ValueError(f"M665 {split} ID-only audit must pass")
        for path in (folder / f"M665-{split}.txt", folder / f"games-M665-{split}.txt",
                     folder / "autoplay.config.json", folder / "seeds.txt", audit_path,
                     folder / "collection_result.json", folder / "macondo.stdout.log"):
            inputs.append(repo_item(path))
    result = {
        "experiment_id": "M-665", "status": "FROZEN_BEFORE_ROOT_VALUE_ACCESS",
        "data_files": inputs, "development_values_read": False, "heldout_values_read": False,
    }
    target = out_dir / "raw_input_freeze.json"
    if target.exists():
        raise FileExistsError("refusing to replace M665 raw-input freeze")
    target.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "freeze", "freeze-correction", "freeze-correction-retry2", "freeze-correction-retry3", "freeze-correction-retry4", "freeze-correction-retry5", "verify", "collect-development", "collect-heldout", "audit-development", "audit-heldout", "freeze-raw"))
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare()
    elif args.command == "freeze":
        result = freeze()
    elif args.command.startswith("freeze-correction"):
        attempt = next((name for name in ("retry5", "retry4", "retry3", "retry2", "retry1") if args.command.endswith(name)), "retry1")
        result = freeze_correction(attempt=attempt)
    elif args.command == "verify":
        result = verify()
    elif args.command.startswith("collect-"):
        result = collect(args.command.removeprefix("collect-"))
    elif args.command.startswith("audit-"):
        result = audit_ids(args.command.removeprefix("audit-"))
    else:
        result = freeze_raw_inputs()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
