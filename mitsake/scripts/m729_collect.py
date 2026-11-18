"""One-shot M729 Macondo panel collector; refuses retries and seed reuse."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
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
FREEZE = EXP / "M-729_implementation_freeze.json"
RESERVATION = EXP / "M-729_seed_reservation.json"
FREEZE_AMENDMENT = EXP / "M-729_implementation_freeze_amendment01.json"
RESERVATION_AMENDMENT = EXP / "M-729_seed_reservation_amendment01.json"
MANIFEST = EXP / "M-729_collection_manifest.json"
WALL_CAP = 7200.0
PROFILES = (("macondo-hasty", 20296818), ("macondo-simming", 20296848))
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


def atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            json.dump(value, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def canonical_sha(doc: dict, key: str) -> str:
    body = dict(doc)
    observed = body.pop(key, None)
    expected = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if observed != expected:
        raise ValueError(f"invalid {key}")
    return observed


def verify_amendment_links(freeze: dict, reservation: dict, freeze_amendment: dict,
                           reservation_amendment: dict) -> None:
    canonical_sha(freeze, "freeze_sha256")
    canonical_sha(reservation, "reservation_sha256")
    canonical_sha(freeze_amendment, "amendment_sha256")
    canonical_sha(reservation_amendment, "amendment_sha256")
    if reservation.get("implementation_freeze_sha256") != freeze["freeze_sha256"]:
        raise RuntimeError("M729 reservation is not linked to the source freeze")
    if freeze_amendment.get("base_freeze_sha256") != freeze["freeze_sha256"]:
        raise RuntimeError("M729 source amendment is not linked to the base freeze")
    if reservation_amendment.get("base_reservation_sha256") != reservation["reservation_sha256"]:
        raise RuntimeError("M729 reservation amendment is not linked to the base reservation")
    if reservation_amendment.get("implementation_freeze_amendment_sha256") != freeze_amendment["amendment_sha256"]:
        raise RuntimeError("M729 reservation amendment is not linked to the source amendment")


def stop_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
    else:
        proc.kill()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def verify_inputs() -> tuple[dict, dict]:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise RuntimeError(f"wrong interpreter {sys.executable}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    freeze_amendment = json.loads(FREEZE_AMENDMENT.read_text(encoding="utf-8"))
    reservation_amendment = json.loads(RESERVATION_AMENDMENT.read_text(encoding="utf-8"))
    verify_amendment_links(freeze, reservation, freeze_amendment, reservation_amendment)
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise RuntimeError("M729 source freeze is not active")
    if reservation.get("status") != "RESERVED_PRE_COLLECTION":
        raise RuntimeError("M729 seeds are not reserved")
    if reservation.get("seed_ranges") != {
        profile: [base, base + 29] for profile, base in PROFILES
    }:
        raise RuntimeError("M729 seed ranges differ from the frozen schedule")
    if not freeze.get("tier2_runtime_sha256"):
        raise RuntimeError("M729 freeze lacks Tier 2 evidence")
    amended_paths = {entry["path"] for entry in freeze_amendment["frozen_files"]}
    frozen_files = [entry for entry in freeze["frozen_files"] if entry["path"] not in amended_paths]
    frozen_files.extend(freeze_amendment["frozen_files"])
    for entry in frozen_files + freeze["binary_files"]:
        path = ROOT / entry["path"]
        if not path.is_file() or path.stat().st_size != entry.get("bytes", path.stat().st_size):
            raise RuntimeError(f"missing or size-mismatched frozen input: {entry['path']}")
        if sha(path) != entry["sha256"]:
            raise RuntimeError(f"frozen input changed: {entry['path']}")
    for path in (PANEL, SUPERVISOR, MACONDO / "macondo.exe", BOT, ONNX, LEXICON):
        if not path.is_file():
            raise FileNotFoundError(path)
    return freeze, reservation


def arm_paths(profile: str, arm: str, base: int) -> dict[str, Path]:
    stem = f"M-729_{profile}_{arm}_{base}_30games"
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
        "--json-out", str(panel), "--experiment-id", "M729",
        "--macondo-dir", str(MACONDO), "--macondo-opponent", profile,
        "--search-reply-eval", reply_eval, "--search-depth2-reply-tau", str(tau),
        *COMMON,
    ]


def main() -> int:
    freeze, reservation = verify_inputs()
    if MANIFEST.exists():
        raise FileExistsError("M729 collection was already started; reconcile it, never relaunch")

    planned = []
    for profile, base in PROFILES:
        for arm, reply_eval, tau in ARMS:
            paths = arm_paths(profile, arm, base)
            command = panel_command(profile, arm, reply_eval, tau, base, paths["panel"])
            planned.append({
                "profile": profile, "arm": arm, "seed_range": [base, base + 29],
                "status": "NOT_STARTED", "command": command,
                "panel_path": str(paths["panel"]), "panel_log_path": str(paths["panel_log"]),
                "supervisor_log_path": str(paths["supervisor_log"]),
                "worker_state_path": str(paths["worker_state"]),
            })
            if any(path.exists() for path in paths.values()):
                raise FileExistsError(f"M729 artifact already exists for {profile}/{arm}")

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
    manifest = {
        "experiment": "M729", "status": "RUNNING", "arms": planned,
        "collector_pid": os.getpid(), "started_monotonic": time.monotonic(),
        "heartbeat_monotonic": time.monotonic(), "wall_cap_seconds": WALL_CAP,
        "implementation_freeze_sha256": sha(FREEZE),
        "seed_reservation_sha256": sha(RESERVATION),
        "implementation_freeze_amendment_sha256": sha(FREEZE_AMENDMENT),
        "seed_reservation_amendment_sha256": sha(RESERVATION_AMENDMENT),
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot", "lexicon": "NWL23",
        "schedule": "profile blocks; same 30 seeds across four arms; EX043 alternates search seat by game index",
        "retry_policy": "one shot; any existing manifest or arm artifact prevents relaunch",
    }
    atomic_json(MANIFEST, manifest)
    started = time.monotonic()
    active: subprocess.Popen | None = None
    active_log = None
    try:
        for row in manifest["arms"]:
            elapsed = time.monotonic() - started
            remaining = WALL_CAP - elapsed
            if remaining <= 0:
                raise TimeoutError("M729 total wall cap reached before next arm")
            panel = Path(row["panel_path"])
            state_path = Path(row["worker_state_path"])
            supervisor_log = Path(row["supervisor_log_path"])
            panel_log = Path(row["panel_log_path"])
            row.update(status="RUNNING", started_monotonic=time.monotonic())
            manifest["current_arm"] = f"{row['profile']}/{row['arm']}"
            manifest["heartbeat_monotonic"] = time.monotonic()
            atomic_json(MANIFEST, manifest)
            supervisor_log.parent.mkdir(parents=True, exist_ok=True)
            active_log = supervisor_log.open("xb")
            supervisor_command = [
                str(PYTHON), "-u", str(SUPERVISOR),
                "--state", str(state_path), "--log", str(panel_log),
                "--timeout-seconds", str(remaining), "--heartbeat-seconds", "5",
                "--poll-seconds", "0.2", "--cwd", str(ENGINE), "--",
                *row["command"],
            ]
            active = subprocess.Popen(
                supervisor_command, cwd=ENGINE, env=env, stdout=active_log,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
                start_new_session=os.name != "nt",
            )
            row["supervisor_pid"] = active.pid
            last_heartbeat = time.monotonic()
            while True:
                code = active.poll()
                now = time.monotonic()
                if code is not None:
                    break
                if now - started >= WALL_CAP:
                    stop_tree(active)
                    code = 124
                    break
                if now - last_heartbeat >= 5.0:
                    manifest["heartbeat_monotonic"] = now
                    row["heartbeat_monotonic"] = now
                    atomic_json(MANIFEST, manifest)
                    last_heartbeat = now
                time.sleep(0.25)
            active_log.close()
            active_log = None
            worker = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
            row.update(
                status=("COMPLETE" if code == 0 and worker.get("status") == "COMPLETE" else "INCOMPLETE"),
                supervisor_exit_code=code, worker_status=worker.get("status"),
                completed_monotonic=time.monotonic(),
            )
            if row["status"] != "COMPLETE" or not panel.is_file():
                manifest.update(status="INCOMPLETE", failed_arm=manifest["current_arm"],
                                failure="supervised panel did not complete with a panel artifact",
                                elapsed_seconds=time.monotonic() - started)
                atomic_json(MANIFEST, manifest)
                raise RuntimeError(manifest["failure"])
            panel_data = json.loads(panel.read_text(encoding="utf-8"))
            if not isinstance(panel_data, dict):
                raise RuntimeError("M729 panel JSON root is not an object")
            row.update(
                panel_sha256=sha(panel), panel_log_sha256=sha(panel_log),
                supervisor_log_sha256=sha(supervisor_log), worker_state_sha256=sha(state_path),
                panel_games=panel_data.get("games_completed", panel_data.get("games")),
            )
            manifest["heartbeat_monotonic"] = time.monotonic()
            atomic_json(MANIFEST, manifest)
            active = None
        manifest.update(status="COMPLETE", elapsed_seconds=time.monotonic() - started,
                        heartbeat_monotonic=time.monotonic())
        manifest.pop("current_arm", None)
        atomic_json(MANIFEST, manifest)
    except BaseException as error:
        if active is not None and active.poll() is None:
            stop_tree(active)
        if active_log is not None and not active_log.closed:
            active_log.close()
        if manifest.get("status") == "RUNNING":
            manifest.update(status="INTERRUPTED" if isinstance(error, KeyboardInterrupt) else "INCOMPLETE",
                            failure=f"{type(error).__name__}: {error}",
                            elapsed_seconds=time.monotonic() - started,
                            heartbeat_monotonic=time.monotonic())
            atomic_json(MANIFEST, manifest)
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
