"""One-shot M667 collection with physically separate development/held-out streams."""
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
DATA = EXP / "M-667_data"
PYTHON = ENGINE / ".venv/Scripts/python.exe"
MACONDO = ROOT / ".tools/macondo-v0.13.9"
BOT = ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
FREEZE = EXP / "M-667_implementation_freeze.json"
MANIFEST = EXP / "M-667_collection_manifest.json"
PANEL_PATHS = {
    "development": DATA / "M-667_development_panel.json",
    "heldout": DATA / "M-667_heldout_panel.json",
}
TURN_PATHS = {
    "development": DATA / "M-667_development_turns.jsonl",
    "heldout": DATA / "M-667_heldout_turns.jsonl",
}
LOG = DATA / "M-667_collection.log"
SEED_START = 20296048
GAME_COUNT = 80
DEV_COUNT = 40


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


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
    if lexicon.name.lower() != "nwl23":
        raise RuntimeError(f"expected NWL23, got {lexicon.name}")
    opponent = get_macondo_opponent("macondo-simming")
    assert_panel_ready(opponent)
    helper = require_cgp_bot_helper(MACONDO)
    games = {"development": [], "heldout": []}
    with TURN_PATHS["development"].open("x", encoding="utf-8", newline="\n") as dev_turns, \
            TURN_PATHS["heldout"].open("x", encoding="utf-8", newline="\n") as test_turns:
        for index in range(GAME_COUNT):
            seed = SEED_START + index
            stage = "development" if index < DEV_COUNT else "heldout"
            destination = dev_turns if stage == "development" else test_turns
            observed_turn_count = 0

            def observe(event: dict, *, stream=destination) -> None:
                nonlocal observed_turn_count
                observed_turn_count += 1
                stream.write(json.dumps({"schema_version": 1, "experiment_id": "M-667", **event},
                                        separators=(",", ":")) + "\n")
                stream.flush()

            row = play_search_vs_macondo(
                lexicon, seed, game_index=index, macondo_exe=MACONDO / "macondo.exe", macondo_cwd=MACONDO,
                lua_script=None, opponent_id=opponent.opponent_id, opponent_spec=opponent,
                cgp_bot_exe=helper, max_turns=16, search_candidates=12, search_trials=8,
                search_rollout_depth=2, search_rollout_depth_ms_cap=1200,
                search_candidate_pool="equity_score_union", search_reply_eval="max_score",
                search_rollout_utility="legacy", turn_observer=observe,
                turn_observer_capture_macondo_rack=True,
            )
            row.update({"game_index": index, "seed": seed, "turn_count": observed_turn_count})
            games[stage].append(row)
            print(json.dumps({"game": index + 1, "seed": seed,
                              "truncated": row["truncated"], "elapsed": row["wall_seconds"]}), flush=True)
    for stage, panel_path in PANEL_PATHS.items():
        panel_path.write_text(json.dumps({"experiment_id": "M-667", "stage": stage,
                                         "games": games[stage]}, indent=2) + "\n",
                              encoding="utf-8")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker()
        return
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_COLLECTION_AND_SCORING":
        raise SystemExit("invalid M667 implementation freeze")
    if frozen.get("seed_range") != [SEED_START, SEED_START + GAME_COUNT - 1]:
        raise SystemExit("M667 freeze seed range mismatch")
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise SystemExit(f"frozen input mismatch: {item['path']}")
    expected = [MANIFEST, LOG, *PANEL_PATHS.values(), *TURN_PATHS.values()]
    if any(path.exists() for path in expected):
        raise SystemExit("refusing to overwrite M667 artifacts")
    DATA.mkdir(parents=True, exist_ok=False)
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_EXE": str(BOT),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "12", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
                "MACONDO_ONNXRUNTIME_LIB": str(ONNX)})
    manifest = {"experiment_id": "M-667", "status": "RUNNING",
                "seed_range": [SEED_START, SEED_START + GAME_COUNT - 1],
                "development_seeds": [SEED_START, SEED_START + DEV_COUNT - 1],
                "heldout_seeds": [SEED_START + DEV_COUNT, SEED_START + GAME_COUNT - 1],
                "max_turns": 16, "deadline_seconds": 3600, "freeze_sha256": digest(FREEZE)}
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
            code = process.wait(timeout=3600)
        except subprocess.TimeoutExpired:
            stop_tree(process)
            manifest.update(status="INCOMPLETE_SEED_BLOCK_RETIRED",
                            failure="3,600-second one-attempt cap; all seeds retired",
                            elapsed_seconds=time.monotonic() - started)
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit("M667 collection cap; process tree stopped; preserve partial artifacts; retire block")
    manifest["elapsed_seconds"] = time.monotonic() - started
    if (code != 0 or any(not path.is_file() for path in PANEL_PATHS.values())
            or any(not path.is_file() for path in TURN_PATHS.values())):
        manifest.update(status="INCOMPLETE_SEED_BLOCK_RETIRED",
                        failure=f"worker exit {code}; preserve partial artifacts and retire block")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M667 worker failed ({code}); preserve artifacts and retire seed block")
    manifest.update(status="COMPLETE", games=GAME_COUNT)
    for name, path in (("development_panel", PANEL_PATHS["development"]),
                       ("heldout_panel", PANEL_PATHS["heldout"]),
                       ("development_turns", TURN_PATHS["development"]),
                       ("heldout_turns", TURN_PATHS["heldout"]), ("log", LOG)):
        manifest[name] = {"path": str(path.relative_to(ROOT)), "sha256": digest(path),
                          "bytes": path.stat().st_size}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "COMPLETE", "elapsed_seconds": manifest["elapsed_seconds"],
                      "games": GAME_COUNT}, indent=2))


if __name__ == "__main__":
    main()
