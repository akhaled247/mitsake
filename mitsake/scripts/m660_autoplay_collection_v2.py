"""Frozen M660 validation-only Macondo dataset collection."""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "mitsake"
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = VAULT / "M-660_factorized_action_policy_preregistration.md"
AMENDMENT = VAULT / "M-660_fresh_validation_split_amendment.md"
SEED_REGISTRY = REPO / "docs" / "plan" / "benchmark-seeds.md"
MACONDO = REPO / ".tools" / "macondo-v0.13.8"
MACONDO_EXE = MACONDO / "macondo.exe"
MACONDO_SOURCE = REPO / ".tools" / "macondo-src"
OUT = VAULT / "M-660_validation_v2_data"
SEED_START, SEED_COUNT, THREADS, CAP_SECONDS = 20293828, 300, 8, 3600
RUN_ID = "M660-validation-v2"
COMMIT = "d69baf9821d3a954c6da968e5daca20d8e20f07d"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def seed_bytes(seed_id: int) -> bytes:
    return hashlib.sha256(f"mitsake:M660:game-seed:{seed_id}".encode()).digest()


def game_id(seed_id: int) -> str:
    raw = base64.urlsafe_b64encode(seed_bytes(seed_id)).decode().rstrip("=")
    return "seed:" + raw


def setup(out_dir: Path) -> None:
    if out_dir.exists():
        raise FileExistsError(f"refusing to reuse collection directory: {out_dir}")
    out_dir.mkdir(parents=True)
    seeds = out_dir / "seeds.txt"
    seeds.write_text(
        "# M660 fresh validation v2 seeds; base64url(SHA256(domain-separated decimal ID))\n" +
        "\n".join(base64.urlsafe_b64encode(seed_bytes(i)).decode().rstrip("=")
                  for i in range(SEED_START, SEED_START + SEED_COUNT)) + "\n",
        encoding="ascii",
    )
    config = {
        "description": "M660 fresh validation v2 data; HASTY_BOT self-play; labels unopened until model freeze",
        "experimentId": RUN_ID, "lexicon": "NWL23", "letterDistribution": "English",
        "numGames": SEED_COUNT, "threads": THREADS, "outputDir": ".", "block": True,
        "seedFile": str(seeds.resolve()), "deterministic": True, "gamePairs": False,
        "player1": {"botCode": "HASTY_BOT"}, "player2": {"botCode": "HASTY_BOT"},
    }
    config_path = out_dir / "autoplay.config.json"
    config_path.write_text(json.dumps(config, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    metadata = {
        "experiment_id": RUN_ID, "status": "PREPARED_NOT_COLLECTED",
        "seed_start": SEED_START, "seed_count": SEED_COUNT,
        "seed_derivation": "SHA256(UTF8('mitsake:M660:game-seed:<decimal-id>'))",
        "seed_file_sha256": sha256(seeds), "config_file_sha256": sha256(config_path),
        "threads": THREADS, "cap_seconds": CAP_SECONDS,
    }
    (out_dir / "collection_inputs.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def freeze(out_dir: Path) -> None:
    meta_path = out_dir / "collection_inputs.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta["status"] != "PREPARED_NOT_COLLECTED":
        raise ValueError("collection is not in PREPARED_NOT_COLLECTED state")
    if sha256(out_dir / "seeds.txt") != meta["seed_file_sha256"]:
        raise ValueError("seed file changed")
    if sha256(out_dir / "autoplay.config.json") != meta["config_file_sha256"]:
        raise ValueError("autoplay config changed")
    commit = subprocess.check_output(["git", "-C", str(MACONDO_SOURCE), "rev-parse", "HEAD"], text=True).strip()
    if commit != COMMIT:
        raise RuntimeError(f"Macondo source commit mismatch: {commit}")
    lex = MACONDO / "data" / "lexica" / "gaddag"
    files = [Path(__file__).resolve(), PREREG, AMENDMENT, SEED_REGISTRY, out_dir / "seeds.txt",
             out_dir / "autoplay.config.json", meta_path]
    manifest = {
        "experiment_id": RUN_ID, "status": "FROZEN_BEFORE_COLLECTION",
        "outcomes_read": False, "source_commit": commit,
        "source_sha256": {str(p.relative_to(REPO)): sha256(p) for p in files},
        "macondo_executable_sha256": sha256(MACONDO_EXE),
        "nwl23_kwg_sha256": sha256(lex / "NWL23.kwg"),
        "nwl23_klv2_sha256": sha256(lex / "NWL23.klv2"),
        "seed_start": SEED_START, "seed_count": SEED_COUNT, "threads": THREADS,
        "cap_seconds": CAP_SECONDS,
    }
    path = out_dir / "implementation_freeze.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def validate(out_dir: Path) -> dict:
    expected = {game_id(i) for i in range(SEED_START, SEED_START + SEED_COUNT)}
    turn_path, game_path, log_path = (out_dir / f"{RUN_ID}.txt",
                                      out_dir / f"games-{RUN_ID}.txt",
                                      out_dir / "macondo.stdout.log")
    if not all(p.is_file() for p in (turn_path, game_path, log_path)):
        return {"status": "FAIL", "reason": "missing_collection_output"}
    if f"Starting {SEED_COUNT} games" not in log_path.read_text(encoding="utf-8", errors="replace"):
        return {"status": "FAIL", "reason": "autoplay_not_acknowledged"}
    with game_path.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        header = next(rows, [])
        if not header or header[0] != "gameID":
            return {"status": "FAIL", "reason": "game_header_mismatch"}
        ids = [r[0] for r in rows if r]
    turns, count = set(), 0
    with turn_path.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        header = next(rows, [])
        if header[:2] != ["playerID", "gameID"]:
            return {"status": "FAIL", "reason": "turn_header_mismatch"}
        for row in rows:
            if len(row) < 2:
                return {"status": "FAIL", "reason": "malformed_turn_row"}
            turns.add(row[1]); count += 1
    if len(ids) != SEED_COUNT or len(set(ids)) != SEED_COUNT or set(ids) != expected:
        return {"status": "FAIL", "reason": "game_id_coverage_mismatch"}
    if count == 0 or turns != expected:
        return {"status": "FAIL", "reason": "turn_id_coverage_mismatch"}
    return {"status": "PASS", "games": len(ids), "turn_rows": count,
            "outcomes_read": False, "game_log_sha256": sha256(game_path),
            "turn_log_sha256": sha256(turn_path)}


def collect(out_dir: Path) -> None:
    freeze_path = out_dir / "implementation_freeze.json"
    frozen = json.loads(freeze_path.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_COLLECTION" or frozen.get("outcomes_read") is not False:
        raise ValueError("invalid M660 pre-collection freeze")
    commit = subprocess.check_output(["git", "-C", str(MACONDO_SOURCE), "rev-parse", "HEAD"], text=True).strip()
    if commit != frozen["source_commit"]:
        raise RuntimeError("Macondo source commit changed after freeze")
    for name, digest in frozen["source_sha256"].items():
        if sha256(REPO / name) != digest:
            raise RuntimeError(f"frozen source/input changed: {name}")
    if sha256(MACONDO_EXE) != frozen["macondo_executable_sha256"]:
        raise RuntimeError("Macondo executable changed")
    lex = MACONDO / "data" / "lexica" / "gaddag"
    if sha256(lex / "NWL23.kwg") != frozen["nwl23_kwg_sha256"] or sha256(lex / "NWL23.klv2") != frozen["nwl23_klv2_sha256"]:
        raise RuntimeError("Macondo lexicon/leave table changed")
    env = os.environ.copy(); env["GOMAXPROCS"] = str(THREADS)
    command = f'autoplay "{(out_dir / "autoplay.config.json").resolve()}"'
    log_path = out_dir / "macondo.stdout.log"
    start = time.monotonic()
    with log_path.open("wb") as log:
        proc = subprocess.Popen([str(MACONDO_EXE), command], cwd=out_dir,
                                stdout=log, stderr=subprocess.STDOUT, env=env)
        try:
            return_code = proc.wait(timeout=CAP_SECONDS)
        except subprocess.TimeoutExpired:
            proc.kill(); proc.wait()
            raise TimeoutError("M660 validation collection exceeded 3600 seconds")
    result = validate(out_dir)
    result.update({"experiment_id": RUN_ID, "return_code": return_code,
                   "elapsed_seconds": time.monotonic() - start,
                   "freeze_sha256": sha256(freeze_path),
                   "stdout_sha256": sha256(log_path), "seed_block_retired": True})
    (out_dir / "collection_result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS" or return_code != 0:
        raise RuntimeError("M660 validation collection failed; preserve and retire the seed block")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("setup", "freeze", "collect", "validate"))
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == "setup": setup(args.out)
    elif args.mode == "freeze": freeze(args.out)
    elif args.mode == "collect": collect(args.out)
    else: print(json.dumps(validate(args.out), indent=2))


if __name__ == "__main__":
    main()
