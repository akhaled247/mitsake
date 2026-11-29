"""One-shot, timing-only shared-position baseline for the integration phase."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import notation


LOCAL_FIXTURE_SEEDS = (7510001, 7510002, 7510003, 7510004)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def cgp_simming(cgp: str, helper: Path, macondo_root: Path) -> dict:
    env = os.environ.copy()
    env["CGP_FILE"] = ""
    env["MACONDO_BOT_CODE"] = "SIMMING_BOT"
    env["MACONDO_DIR"] = str(macondo_root)
    env["MACONDO_BOT_TIMEOUT_SEC"] = "600"
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cgp", encoding="utf-8") as handle:
        handle.write(cgp)
        cgp_path = Path(handle.name)
    env["CGP_FILE"] = str(cgp_path)
    started = time.perf_counter()
    child_cpu = 0.0
    process = subprocess.Popen(
        [str(helper)], cwd=macondo_root, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    child = psutil.Process(process.pid)
    try:
        while process.poll() is None:
            try:
                times = child.cpu_times()
                child_cpu = times.user + times.system
            except psutil.Error:
                pass
            if time.perf_counter() - started > 600:
                process.kill()
                raise TimeoutError("Macondo timing helper exceeded 600 seconds")
            time.sleep(0.02)
        stdout, stderr = process.communicate()
        try:
            times = child.cpu_times()
            child_cpu = times.user + times.system
        except psutil.Error:
            pass
    finally:
        cgp_path.unlink(missing_ok=True)
    wall = time.perf_counter() - started
    if process.returncode != 0:
        raise RuntimeError(
            f"Macondo helper exit {process.returncode}: {(stdout + stderr)[-2000:]}"
        )
    play = next((line.split("PLAY:", 1)[1].strip() for line in (stdout + stderr).splitlines()
                 if line.strip().startswith("PLAY:")), None)
    if not play:
        raise RuntimeError(f"Macondo helper returned no PLAY line: {(stdout + stderr)[-2000:]}")
    return {"play": play, "wall_seconds": wall, "process_cpu_seconds": child_cpu,
            "exit_code": process.returncode}


def fixture_game(lexicon, seed: int) -> Game:
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    return game


def measure(game: Game, seed: int, helper: Path, macondo_root: Path) -> dict:
    view = game.public_view(0)
    agent = SearchAgent(seed=seed)
    agent.choose(view)  # Unmeasured Python/native initialization and warmup.
    samples = []
    chosen = None
    for _ in range(3):
        wall_start = time.perf_counter()
        cpu_start = time.process_time()
        move = agent.choose(view)
        samples.append({
            "wall_seconds": time.perf_counter() - wall_start,
            "process_cpu_seconds": time.process_time() - cpu_start,
            "notation": notation(view.board, move),
            "root_legal_moves": agent.last_stats.root_legal_moves if agent.last_stats else None,
            "rollout_count": agent.last_stats.simulations if agent.last_stats else None,
        })
        chosen = move
    legal_game = copy.deepcopy(game)
    legal_game.apply(chosen)

    cgp = game_to_cgp(game, on_turn=0, lexicon="NWL23", hide_opponent_rack=True)
    macondo = cgp_simming(cgp, helper, macondo_root)
    macondo_move = parse_macondo_play_line(view.board, macondo["play"], view.lexicon)
    legal_macondo_game = copy.deepcopy(game)
    legal_macondo_game.apply(macondo_move)
    return {
        "fixture_seed": seed,
        "turn": game.turn,
        "bag_count": len(game.bag),
        "scores": list(game.scores),
        "rack": "".join(tile.letter.lower() if tile.is_blank else tile.letter for tile in game.racks[0]),
        "mitsake": {"workers": 1, "samples": samples,
                    "legal": True},
        "macondo": {**macondo, "workers_expected_from_source": psutil.cpu_count(logical=True),
                    "legal": True},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-out", required=True, type=Path)
    parser.add_argument("--helper", type=Path, default=ROOT.parent / ".tools" / "macondo-cgp-bot-v0.13.9.exe")
    parser.add_argument("--macondo-root", type=Path, default=ROOT.parent / ".tools" / "macondo-v0.13.9")
    args = parser.parse_args()
    helper = args.helper.resolve()
    macondo_root = args.macondo_root.resolve()
    lexicon = get_cached_lexicon(str((ROOT / "lexicons" / "nwl23.txt").resolve()))
    records = []
    for seed in LOCAL_FIXTURE_SEEDS:
        records.append(measure(fixture_game(lexicon, seed), seed, helper, macondo_root))
    report = {
        "experiment_id": "M-751",
        "classification": "timing feasibility only; no strength inference",
        "utc_date": time.strftime("%Y-%m-%d", time.gmtime()),
        "host": {"platform": platform.platform(), "logical_cpus": psutil.cpu_count(logical=True)},
        "mitsake": {"root": str(ROOT), "backend": os.environ.get("SCRABBLE_ENGINE", "rust"),
                    "defaults": {"candidates": 6, "trials": 4, "depth": 1}},
        "macondo": {"helper": str(helper), "helper_sha256": sha256(helper),
                    "binary_label": "Macondo CGP helper v0.13.9, source revision d27488954d531b90a8911a65254953400e0b6239",
                    "macondo_dependency_source": "8a2a24b89445e52162b37ff850e2c1f944fca797",
                    "worker_policy": "runtime.NumCPU unless BotConfig.SimThreads is nonzero",
                    "stopping": "Stop99; stop checks every 128 iterations; ceiling 2000 + 625*simPlies",
                    "data_root": str(macondo_root), "data_files": {}},
        "position_protocol": "four local NWL23 games, each four legal Greedy plies from deterministic start seed; CGP hides opponent rack; same state to both engines",
        "positions": records,
    }
    for name in ("NWL23.kwg", "NWL23.klv2", "NWL23.klv"):
        for path in macondo_root.rglob(name):
            report["macondo"]["data_files"][name] = {"path": str(path), "sha256": sha256(path)}
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-751", "json": str(args.json_out),
                      "positions": len(records), "macondo_wall_seconds": [r["macondo"]["wall_seconds"] for r in records]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
