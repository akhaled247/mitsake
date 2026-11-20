"""One-shot M739 source-choice collection with append-only worker events."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TOOLS = ROOT / ".tools"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
FREEZE = EXP / "M-739_implementation_freeze_v02.json"
WALL_CAP_SECONDS = 3600
SEEDS = {
    "development": {"macondo-hasty": 20297000, "macondo-simming": 20297020},
    "confirmation": {"macondo-hasty": 20297040, "macondo-simming": 20297060},
}
PANEL_ARGS = (
    "--games", "20", "--search-trials", "8", "--search-candidates", "12",
    "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
    "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
    "--search-rollout-utility", "legacy", "--search-warmup-native",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def append_event(path: Path, event: dict) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(event, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def stop_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def load_and_verify_freeze(stage: str) -> dict:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong interpreter: {sys.executable}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M739 freeze is not in pre-collection state")
    for rel, expected in freeze["source_sha256"].items():
        if sha(ROOT / rel) != expected:
            raise SystemExit(f"frozen source changed: {rel}")
    for rel, expected in freeze["binary_sha256"].items():
        if sha(ROOT / rel) != expected:
            raise SystemExit(f"frozen binary changed: {rel}")
    if freeze.get("stage_seeds", {}).get(stage) != {
        profile: [base, base + 19] for profile, base in SEEDS[stage].items()
    }:
        raise SystemExit("stage seed map differs from implementation freeze")
    reservation = EXP / f"M-739_{stage}_seed_reservation.json"
    if not reservation.is_file():
        raise SystemExit(f"missing explicit {stage} seed reservation")
    record = json.loads(reservation.read_text(encoding="utf-8"))
    if record.get("status") != "RESERVED_PRE_COLLECTION" or record.get("stage_seeds") != freeze["stage_seeds"][stage]:
        raise SystemExit("seed reservation does not match frozen stage")
    if stage == "confirmation":
        dev = EXP / "M-739_development_analysis.json"
        if not dev.is_file() or json.loads(dev.read_text(encoding="utf-8")).get("status") != "PASS_ADVANCE_TO_CONFIRMATION":
            raise SystemExit("confirmation is sealed until development advances")
    if stage == "development":
        amendment_path = EXP / "M-739_development_seed_reservation_amendment01.json"
        if not amendment_path.is_file():
            raise SystemExit("missing post-preflight seed reservation amendment")
        amendment = json.loads(amendment_path.read_text(encoding="utf-8"))
        base_reservation = EXP / "M-739_development_seed_reservation.json"
        if (amendment.get("status") != "RESERVATION_CONFIRMED_PRE_COLLECTION"
                or amendment.get("base_reservation_sha256") != sha(base_reservation)
                or amendment.get("freeze_sha256") != freeze.get("freeze_sha256")
                or amendment.get("stage_seeds") != freeze["stage_seeds"][stage]):
            raise SystemExit("seed reservation amendment does not match source freeze")
    return freeze


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=tuple(SEEDS))
    args = parser.parse_args()
    stage = args.stage
    freeze = load_and_verify_freeze(stage)
    stem = f"M-739_{stage}"
    manifest_path = EXP / f"{stem}_collection_manifest.json"
    event_path = EXP / f"{stem}_collection_events.jsonl"
    summary_path = EXP / f"{stem}_collection_summary.json"
    if any(path.exists() for path in (manifest_path, event_path, summary_path)):
        raise SystemExit("stage collection artifacts already exist; no retry is allowed")
    targets = []
    for profile, base in SEEDS[stage].items():
        prefix = f"{stem}_{profile}_{base}_20games"
        targets.extend(EXP / "bench-external" / f"{prefix}{suffix}"
                       for suffix in (".json", "_turns.jsonl", ".log"))
    if any(path.exists() for path in targets):
        raise SystemExit("one or more target output paths already exist")

    import scrabble_native  # noqa: PLC0415

    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    extension = Path(spec.origin).resolve() if spec and spec.origin else None
    if extension is None:
        raise SystemExit("compiled native extension could not be resolved")
    expected_extension = freeze["native_extension_path"]
    if str(extension) != expected_extension:
        raise SystemExit("loaded native extension differs from freeze")
    for symbol in freeze["native_exports_verified"]:
        if not hasattr(scrabble_native, symbol):
            raise SystemExit(f"native export missing: {symbol}")

    manifest = {
        "experiment": "M739", "stage": stage, "status": "RUN_PLAN_FROZEN",
        "freeze_sha256": freeze["freeze_sha256"],
        "seed_reservation_sha256": sha(EXP / f"M-739_{stage}_seed_reservation.json"),
        "stage_seeds": freeze["stage_seeds"][stage],
        "wall_cap_seconds": WALL_CAP_SECONDS,
        "policy": "one-shot; any launched profile failure retires the whole stage; no replacement",
    }
    with manifest_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(manifest, indent=2) + "\n")
        stream.flush()
        os.fsync(stream.fileno())

    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_CGP_BOT_EXE": str(TOOLS / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "MACONDO_ONNXRUNTIME_LIB": str(TOOLS / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"),
    })
    started = time.monotonic()
    outcomes = []
    status = "COMPLETE"
    failure = None
    for profile, base in SEEDS[stage].items():
        prefix = f"M-739_{stage}_{profile}_{base}_20games"
        panel = EXP / "bench-external" / f"{prefix}.json"
        turns = EXP / "bench-external" / f"{prefix}_turns.jsonl"
        log = EXP / "bench-external" / f"{prefix}.log"
        command = [str(PYTHON), str(PANEL), "--base-seed", str(base),
                   "--json-out", str(panel), "--turn-jsonl-out", str(turns),
                   "--include-macondo-rack-in-turns", "--macondo-dir",
                   str(TOOLS / "macondo-v0.13.9"), "--macondo-opponent", profile,
                   "--experiment-id", f"M-739-{stage}", *PANEL_ARGS]
        append_event(event_path, {"event": "PROFILE_STARTED", "profile": profile,
                                  "seed_range": [base, base + 19], "pid_parent": os.getpid(),
                                  "elapsed_seconds": time.monotonic() - started})
        with log.open("xb") as output:
            options = {"cwd": ENGINE, "env": env, "stdout": output,
                       "stderr": subprocess.STDOUT}
            if os.name == "nt":
                options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
            else:
                options["start_new_session"] = True
            proc = subprocess.Popen(command, **options)
            remaining = max(0.0, WALL_CAP_SECONDS - (time.monotonic() - started))
            try:
                exit_code = proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                stop_tree(proc)
                exit_code = 124
        outcome = {"profile": profile, "seed_range": [base, base + 19],
                   "exit_code": exit_code, "command": command}
        if exit_code == 0 and panel.is_file() and turns.is_file():
            outcome["artifacts"] = {
                "panel": {"path": str(panel.relative_to(ROOT)), "sha256": sha(panel), "bytes": panel.stat().st_size},
                "turns": {"path": str(turns.relative_to(ROOT)), "sha256": sha(turns), "bytes": turns.stat().st_size},
                "log": {"path": str(log.relative_to(ROOT)), "sha256": sha(log), "bytes": log.stat().st_size},
            }
            outcome["status"] = "COMPLETE"
            outcomes.append(outcome)
            append_event(event_path, {"event": "PROFILE_COMPLETED", **outcome,
                                      "elapsed_seconds": time.monotonic() - started})
        else:
            outcome["status"] = "INCOMPLETE"
            outcomes.append(outcome)
            append_event(event_path, {"event": "PROFILE_FAILED", **outcome,
                                      "elapsed_seconds": time.monotonic() - started})
            status, failure = "INCOMPLETE", f"{profile} failed or omitted required outputs"
            break
    summary = {"experiment": "M739", "stage": stage, "status": status,
               "failure": failure, "elapsed_seconds": time.monotonic() - started,
               "wall_cap_seconds": WALL_CAP_SECONDS, "profiles": outcomes,
               "events_sha256": sha(event_path), "manifest_sha256": sha(manifest_path)}
    with summary_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(summary, indent=2) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps(summary, indent=2))
    if status != "COMPLETE":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
