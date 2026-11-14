"""Bounded native cost scaling on M508's timed-out public state."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import random
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

from scrabble_engine.game import Game
from scrabble_engine.agents import GreedyAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
STATE_SEED = 5_071_004
STATE_PLY = 18
RACK_SEED = 5_090_009
WORLD_SEED = 5_090_109
WORLD_COUNTS = (8, 16, 32, 64, 128, 256)
TOTAL_CAP_SECONDS = 240.0


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _public_state():
    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    game = Game.new(lexicon, seed=STATE_SEED)
    agent = GreedyAgent()
    for ply in range(STATE_PLY + 1):
        if ply == STATE_PLY:
            view = game.public_view(0)
            return {
                "seed": STATE_SEED,
                "ply": ply,
                "board": view.board,
                "rack": list(view.rack),
                "unseen": Counter(view.unseen),
                "opponent_rack_size": view.opponent_rack_size,
            }
        game.apply(agent.choose(game.public_view()))
    raise AssertionError("requested public state was not captured")


def _prepare_input(state: dict) -> dict:
    unseen = Counter(state["unseen"])
    pool = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    rack_rng = random.Random(RACK_SEED)
    opponent = rack_rng.sample(pool, state["opponent_rack_size"])
    residual = unseen.copy()
    residual.subtract(opponent)
    residual = +residual
    residual_pool = [token for token, count in sorted(residual.items()) for _ in range(count)]
    world_rng = random.Random(WORLD_SEED)
    worlds = []
    seen = set()
    while len(worlds) < max(WORLD_COUNTS):
        order = residual_pool.copy()
        world_rng.shuffle(order)
        key = tuple(order)
        if key not in seen:
            seen.add(key)
            worlds.append(order)
    return {
        "state": state,
        "opponent": opponent,
        "residual": [(token, count) for token, count in sorted(residual.items())],
        "worlds": worlds,
    }


def _worker(payload_path: Path, count: int) -> None:
    with payload_path.open("rb") as stream:
        payload = pickle.load(stream)
    from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, scored_tuple_to_move
    import scrabble_native

    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    state = payload["state"]
    _ensure_trie(lexicon)
    opponent_counts = Counter(payload["opponent"])
    own_counts = Counter("?" if tile.is_blank else tile.letter for tile in state["rack"])
    started = time.perf_counter()
    rows, selected = scrabble_native.counter_search_expected_reply_values(
        pack_board_cells(state["board"]),
        [opponent_counts.get(chr(65 + i), 0) for i in range(26)] + [opponent_counts.get("?", 0)],
        [own_counts.get(chr(65 + i), 0) for i in range(26)] + [own_counts.get("?", 0)],
        payload["residual"],
        pack_cross_masks(state["board"], lexicon),
        payload["worlds"][:count],
    )
    elapsed = time.perf_counter() - started
    keys = [
        [[p.row, p.col, p.letter, p.is_blank] for p in scored_tuple_to_move(packed).placements]
        for packed, _ in rows
    ]
    key_hash = hashlib.sha256(json.dumps(keys, separators=(",", ":")).encode()).hexdigest()
    print(json.dumps({
        "world_count": count,
        "elapsed_seconds": elapsed,
        "candidate_count": len(rows),
        "candidate_key_sha256": key_hash,
        "selected_available": selected is not None,
        "all_values_finite": all(math.isfinite(value) for _, value in rows),
    }), flush=True)


def _write(output: Path, result: dict) -> None:
    temp = output.with_suffix(output.suffix + ".tmp")
    temp.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temp.replace(output)


def run(output: Path) -> dict:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    started = time.perf_counter()
    deadline = started + TOTAL_CAP_SECONDS
    state = _public_state()
    payload = _prepare_input(state)
    rows = []
    status = "DIAGNOSTIC_COMPLETE"
    error = None
    with tempfile.TemporaryDirectory(prefix="m509-world-cost-") as temp_dir:
        payload_path = Path(temp_dir) / "public-payload.pkl"
        payload_path.write_bytes(pickle.dumps(payload, protocol=pickle.HIGHEST_PROTOCOL))
        for count in WORLD_COUNTS:
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                status = "INCOMPLETE_WALL_CAP"
                error = "240-second total cap reached before the next world count"
                break
            command = [sys.executable, str(Path(__file__).resolve()), "--worker-payload", str(payload_path), "--world-count", str(count)]
            env = os.environ.copy()
            env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
            print(f"M509 evaluating K={count}; remaining={remaining:.1f}s", flush=True)
            proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                stdout, stderr = proc.communicate(timeout=remaining)
            except subprocess.TimeoutExpired:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                else:
                    proc.kill()
                _, stderr = proc.communicate()
                status = "INCOMPLETE_WORKER_TIMEOUT"
                error = f"K={count} worker exceeded remaining {remaining:.3f}s; stderr={stderr[-500:]}"
                break
            if proc.returncode != 0:
                status = "INTEGRITY_FAILURE"
                error = f"K={count} worker exit {proc.returncode}; stderr={stderr[-1000:]}"
                break
            row = json.loads(stdout)
            if not row["all_values_finite"] or not row["selected_available"] or row["candidate_count"] != 3:
                status = "INTEGRITY_FAILURE"
                error = f"K={count} native output failed fixed candidate/value checks"
                break
            if rows and row["candidate_key_sha256"] != rows[0]["candidate_key_sha256"]:
                status = "INTEGRITY_FAILURE"
                error = f"K={count} candidate identity differs from earlier world count"
                break
            rows.append(row)
            _write(output, {
                "experiment_id": "M-509",
                "status": "RUNNING",
                "state": {"seed": STATE_SEED, "player": 0, "ply": STATE_PLY},
                "completed_world_counts": rows,
                "wall_cap_seconds": TOTAL_CAP_SECONDS,
                "runner_sha256": _sha(Path(__file__)),
            })
    result = {
        "experiment_id": "M-509",
        "status": status,
        "interpretation": "Single late-board runtime diagnostic; no move values or strength inference.",
        "state": {"seed": STATE_SEED, "player": 0, "ply": STATE_PLY},
        "world_counts": list(WORLD_COUNTS),
        "completed_world_counts": rows,
        "wall_cap_seconds": TOTAL_CAP_SECONDS,
        "elapsed_seconds": time.perf_counter() - started,
        "error": error,
        "runner_sha256": _sha(Path(__file__)),
    }
    _write(output, result)
    print(json.dumps({k: v for k, v in result.items() if k != "completed_world_counts"}, indent=2), flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker-payload", type=Path)
    parser.add_argument("--world-count", type=int, default=0)
    args = parser.parse_args()
    if args.worker_payload is not None:
        _worker(args.worker_payload, args.world_count)
    elif args.output is not None:
        run(args.output)
    else:
        parser.error("--output is required unless --worker-payload is provided")
