"""One-shot M732 panel collector; no live replace-on-write manifest is exposed."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
SUPERVISOR = ENGINE / "scripts" / "research_panel_runner.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
LEXICON = MACONDO / "data" / "lexica" / "gaddag" / "NWL23.kwg"
FREEZE = EXP / "M-732_implementation_freeze.json"
RESERVATION = EXP / "M-732_seed_reservation.json"
JOURNAL = EXP / "M-732_collection_events.jsonl"
MANIFEST = EXP / "M-732_collection_manifest.json"
WALL_CAP = 7200.0
PROFILES = (("macondo-hasty", 20296878), ("macondo-simming", 20296908))
ARMS = (
    ("max-score", "max_score", 10.0),
    ("shared-t4", "equity_softmax_stream", 4.0),
    ("hasty-t2", "equity_softmax_hasty_stream", 10.0),
    ("simming-t6", "equity_softmax_simming_stream", 10.0),
)
COMMON = (
    "--games", "30", "--search-trials", "8", "--search-candidates", "12",
    "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
    "--search-candidate-pool", "equity_score_union", "--search-rollout-utility", "legacy",
    "--search-warmup-native",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def append_event(event: dict) -> None:
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with JOURNAL.open("x" if not JOURNAL.exists() else "a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def arm_paths(profile: str, arm: str, base: int) -> dict[str, Path]:
    stem = f"M-732_{profile}_{arm}_{base}_30games"
    out = EXP / "bench-external"
    return {
        "panel": out / f"{stem}.json",
        "panel_log": out / f"{stem}.log",
        "supervisor_log": out / f"{stem}.supervisor.log",
        "worker_state": EXP / "worker-state" / f"{stem}.worker.json",
    }


def panel_command(profile: str, arm: str, reply_eval: str, tau: float, base: int, panel: Path) -> list[str]:
    return [
        str(PYTHON), "-u", str(PANEL), "--base-seed", str(base),
        "--json-out", str(panel), "--experiment-id", "M732",
        "--macondo-dir", str(MACONDO), "--macondo-opponent", profile,
        "--search-reply-eval", reply_eval, "--search-depth2-reply-tau", str(tau),
        *COMMON,
    ]


def terminate_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        proc.kill()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main() -> int:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise RuntimeError(f"wrong interpreter {sys.executable}")
    for path in (FREEZE, RESERVATION):
        if not path.is_file():
            raise FileNotFoundError(path)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION" or reservation.get("status") != "RESERVED_PRE_COLLECTION":
        raise RuntimeError("M732 freeze or reservation is not active")
    if reservation.get("implementation_freeze_sha256") != freeze.get("freeze_sha256"):
        raise RuntimeError("M732 reservation does not link to the implementation freeze")
    if reservation.get("seed_ranges") != {
        profile: [base, base + 29] for profile, base in PROFILES
    }:
        raise RuntimeError("M732 seed ranges differ from the frozen schedule")
    for entry in freeze.get("frozen_files", []) + freeze.get("binary_files", []):
        path = ROOT / entry["path"]
        if not path.is_file() or path.stat().st_size != entry["bytes"] or sha(path) != entry["sha256"]:
            raise RuntimeError(f"frozen input mismatch: {entry['path']}")
    if JOURNAL.exists() or MANIFEST.exists():
        raise FileExistsError("M732 collection already started; reconcile and retire, never relaunch")

    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_CGP_BOT_EXE": str(BOT),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
        "PYTHONUNBUFFERED": "1",
    })
    planned = []
    for profile, base in PROFILES:
        for arm, reply_eval, tau in ARMS:
            paths = arm_paths(profile, arm, base)
            row = {"profile": profile, "arm": arm, "seed_range": [base, base + 29],
                   **{key + "_path": str(value) for key, value in paths.items()}}
            if any(value.exists() for value in paths.values()):
                raise FileExistsError(f"M732 artifact already exists for {profile}/{arm}")
            row["command"] = panel_command(profile, arm, reply_eval, tau, base, paths["panel"])
            planned.append(row)

    started = time.monotonic()
    rows: list[dict] = []
    active: subprocess.Popen | None = None
    active_log = None
    status = "RUNNING"
    failure = None
    append_event({"experiment": "M732", "event": "COLLECTION_STARTED", "utc": utc_now(),
                  "collector_pid": os.getpid(), "wall_cap_seconds": WALL_CAP,
                  "freeze_sha256": sha(FREEZE), "reservation_sha256": sha(RESERVATION),
                  "plan": planned})
    try:
        for item in planned:
            remaining = WALL_CAP - (time.monotonic() - started)
            if remaining <= 0:
                raise TimeoutError("M732 total wall cap reached before next arm")
            row = dict(item, status="RUNNING", started_utc=utc_now())
            paths = {key: Path(item[key + "_path"]) for key in ("panel", "panel_log", "supervisor_log", "worker_state")}
            paths["supervisor_log"].parent.mkdir(parents=True, exist_ok=True)
            state_path = paths["worker_state"]
            panel_log = paths["panel_log"]
            supervisor_command = [str(PYTHON), "-u", str(SUPERVISOR),
                "--state", str(state_path), "--log", str(panel_log),
                "--timeout-seconds", str(remaining), "--heartbeat-seconds", "5",
                "--poll-seconds", "0.2", "--cwd", str(ENGINE), "--", *item["command"]]
            row["supervisor_command"] = supervisor_command
            append_event({"experiment": "M732", "event": "ARM_STARTED", "utc": utc_now(),
                          "profile": row["profile"], "arm": row["arm"], "supervisor_command": supervisor_command})
            active_log = paths["supervisor_log"].open("xb")
            active = subprocess.Popen(supervisor_command, cwd=ENGINE, env=env,
                stdout=active_log, stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
                start_new_session=os.name != "nt")
            row["supervisor_pid"] = active.pid
            append_event({"experiment": "M732", "event": "SUPERVISOR_PID", "utc": utc_now(),
                          "profile": row["profile"], "arm": row["arm"], "pid": active.pid})
            code = active.wait(timeout=max(1.0, remaining))
            active_log.close()
            active_log = None
            worker = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
            row.update(status="COMPLETE" if code == 0 and worker.get("status") == "COMPLETE" else "INCOMPLETE",
                       supervisor_exit_code=code, worker_status=worker.get("status"), completed_utc=utc_now())
            if row["status"] != "COMPLETE" or not paths["panel"].is_file():
                raise RuntimeError(f"supervised panel failed for {row['profile']}/{row['arm']}")
            row.update(panel_sha256=sha(paths["panel"]), panel_log_sha256=sha(panel_log),
                       supervisor_log_sha256=sha(paths["supervisor_log"]),
                       worker_state_sha256=sha(state_path))
            rows.append(row)
            append_event({"experiment": "M732", "event": "ARM_TERMINAL", "utc": utc_now(),
                          "profile": row["profile"], "arm": row["arm"], "status": row["status"],
                          "exit_code": code, "artifact_hashes": {key: row[key] for key in
                          ("panel_sha256", "panel_log_sha256", "supervisor_log_sha256", "worker_state_sha256")}})
            active = None
        status = "COMPLETE"
    except BaseException as error:
        failure = f"{type(error).__name__}: {error}"
        status = "INTERRUPTED" if isinstance(error, KeyboardInterrupt) else "INCOMPLETE"
        if active is not None and active.poll() is None:
            terminate_tree(active)
        if active_log is not None and not active_log.closed:
            active_log.close()
        append_event({"experiment": "M732", "event": "COLLECTION_FAILED", "utc": utc_now(),
                      "status": status, "failure": failure})
    manifest = {"experiment": "M732", "status": status, "failure": failure,
                "started_elapsed_monotonic": started, "elapsed_seconds": time.monotonic() - started,
                "wall_cap_seconds": WALL_CAP, "events_path": str(JOURNAL),
                "events_sha256": sha(JOURNAL), "implementation_freeze_sha256": sha(FREEZE),
                "seed_reservation_sha256": sha(RESERVATION), "arms": rows,
                "unstarted_arms_retired": len(rows) < len(planned), "finished_utc": utc_now()}
    with MANIFEST.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(manifest, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    return 0 if status == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
