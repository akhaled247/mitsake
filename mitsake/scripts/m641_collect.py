"""Collect M641's frozen 80-game, 16-ply independent replication cohort."""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PYTHON = ENGINE / ".venv/Scripts/python.exe"
MACONDO = ROOT / ".tools/macondo-v0.13.9"
BOT = ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
FREEZE = EXP / "M-641_replication_freeze.json"
MANIFEST = EXP / "M-641_replication_collection_manifest.json"
PANEL = EXP / "bench-external/M-641_replication_20271063_80games.json"
TURNS = EXP / "bench-external/M-641_replication_20271063_80games_turns.jsonl"
LOG = EXP / "bench-external/M-641_replication_20271063_80games.log"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stop_tree(process: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def worker() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    sys.path.insert(0, str(ENGINE))
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.macondo_match import play_search_vs_macondo
    from scrabble_engine.macondo_opponents import assert_panel_ready, get_macondo_opponent, require_cgp_bot_helper

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opponent = get_macondo_opponent("macondo-simming")
    assert_panel_ready(opponent)
    helper = require_cgp_bot_helper(MACONDO)
    games = []
    with TURNS.open("x", encoding="utf-8", newline="\n") as turns:
        for index, seed in enumerate(range(20271063, 20271143)):
            def observe(event: dict) -> None:
                turns.write(json.dumps({"schema_version": 1, "experiment_id": "M-641", **event},
                                       separators=(",", ":")) + "\n")
                turns.flush()

            row = play_search_vs_macondo(
                lexicon, seed, game_index=index, macondo_exe=MACONDO / "macondo.exe", macondo_cwd=MACONDO,
                lua_script=None, opponent_id=opponent.opponent_id, opponent_spec=opponent,
                cgp_bot_exe=helper, max_turns=16, search_candidates=12, search_trials=8,
                search_rollout_depth=2, search_rollout_depth_ms_cap=1200,
                search_candidate_pool="equity_score_union", search_reply_eval="max_score",
                search_rollout_utility="legacy", turn_observer=observe,
                turn_observer_capture_macondo_rack=True,
            )
            row.update({"game_index": index, "seed": seed,
                        "turns_observed": 16 if row["truncated"] else None})
            games.append(row)
            print(json.dumps({"game": index + 1, "seed": seed, "truncated": row["truncated"],
                              "elapsed": row["wall_seconds"]}), flush=True)
    PANEL.write_text(json.dumps({"experiment_id": "M-641", "games": games}, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker()
        return
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if (frozen.get("status") != "FROZEN_PRE_COLLECTION" or frozen.get("stage") != "replication"
            or frozen.get("seed_range") != [20271063, 20271143] or frozen.get("games") != 80):
        raise SystemExit("invalid M641 replication freeze")
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise SystemExit(f"frozen input mismatch: {item['path']}")
    if any(path.exists() for path in (MANIFEST, PANEL, TURNS, LOG)):
        raise SystemExit("refusing to overwrite M641 replication artifacts")
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_EXE": str(BOT),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "12", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
                "MACONDO_ONNXRUNTIME_LIB": str(ONNX)})
    manifest = {"experiment_id": "M-641", "stage": "replication", "status": "RUNNING",
                "seed_range": [20271063, 20271143], "max_turns": 16, "deadline_seconds": 7200,
                "freeze_sha256": digest(FREEZE)}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    with LOG.open("xb") as log:
        kwargs = {"cwd": ENGINE, "env": env, "stdout": log, "stderr": subprocess.STDOUT}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        process = subprocess.Popen([str(PYTHON), str(Path(__file__).resolve()), "--worker"], **kwargs)
        try:
            code = process.wait(timeout=7200)
        except subprocess.TimeoutExpired:
            stop_tree(process)
            manifest.update(status="INCOMPLETE", failure="7200-second replication cap; seed block retired",
                            elapsed_seconds=time.monotonic() - started)
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit("M641 replication cap; process tree stopped; block retired")
    manifest["elapsed_seconds"] = time.monotonic() - started
    if code != 0 or not PANEL.is_file() or not TURNS.is_file():
        manifest.update(status="INCOMPLETE", failure=f"worker exit {code}; seed block retired")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M641 replication worker failed ({code}); preserve partial artifacts and retire block")
    manifest.update(status="COMPLETE", games=80)
    for name, path in (("panel", PANEL), ("turns", TURNS), ("log", LOG)):
        manifest[name] = {"path": str(path.relative_to(ROOT)), "sha256": digest(path), "bytes": path.stat().st_size}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "COMPLETE", "elapsed_seconds": manifest["elapsed_seconds"],
                      "turns_sha256": manifest["turns"]["sha256"]}, indent=2))


if __name__ == "__main__":
    main()
