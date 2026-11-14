"""Compare M507's eight-world response estimate with a 512-world reference."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
import random
import subprocess
import statistics
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    pack_board_cells,
    pack_cross_masks,
    scored_tuple_to_move,
)
from scrabble_engine.tiles import Tile
import scrabble_native

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
GAMES = 8
SEEDS = tuple(range(5_071_200, 5_071_208))
PLY_INDICES = (6, 18)
REFERENCE_WORLDS = 512
WALL_CAP_SECONDS = 300.0
BOOTSTRAP_SEED = 5_082_026
def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tokens(counter: Counter) -> list[str]:
    return [token for token, count in sorted(counter.items()) for _ in range(count)]


def _sample_worlds(pool: list[str], state_index: int) -> list[list[str]]:
    rng = random.Random(5_081_000 + state_index)
    worlds: list[list[str]] = []
    for _ in range(REFERENCE_WORLDS):
        order = pool.copy()
        rng.shuffle(order)
        worlds.append(order)
    return worlds


def _public_states(lexicon) -> list[dict]:
    states = []
    greedy = GreedyAgent()
    for game_index, seed in enumerate(SEEDS):
        game = Game.new(lexicon, seed=seed)
        for ply in range(max(PLY_INDICES) + 1):
            if ply in PLY_INDICES:
                if game.turn != 0:
                    raise AssertionError("frozen public-state ply must belong to player 0")
                view = game.public_view(0)
                # Store only PublicView fields; never read Game.racks or Game.bag here.
                states.append({
                    "game_index": game_index,
                    "seed": seed,
                    "ply": ply,
                    "board": view.board,
                    "rack": list(view.rack),
                    "unseen": Counter(view.unseen),
                    "scores": view.scores,
                    "bag_count": view.bag_count,
                    "opponent_rack_size": view.opponent_rack_size,
                    "root_move": greedy.choose(view),
                })
            move = greedy.choose(game.public_view())
            game.apply(move)
    if len(states) != GAMES * len(PLY_INDICES):
        raise AssertionError(f"expected 16 public states, found {len(states)}")
    return states


def _evaluate_state(state: dict, lexicon, state_index: int, deadline: float) -> dict:
    public_unseen = Counter(state["unseen"])
    unseen_tokens = _tokens(public_unseen)
    if len(unseen_tokens) < state["opponent_rack_size"]:
        raise ValueError("public unseen multiset is smaller than opponent rack")
    rack_rng = random.Random(5_080_000 + state_index)
    opponent_tokens = rack_rng.sample(unseen_tokens, state["opponent_rack_size"])
    residual = public_unseen.copy()
    residual.subtract(opponent_tokens)
    residual = +residual
    residual_pool = _tokens(residual)
    worlds = _sample_worlds(residual_pool, state_index)
    if any(Counter(order) != Counter(residual_pool) for order in worlds):
        raise AssertionError("a reference order does not preserve residual-bag composition")
    opponent_counts = Counter(opponent_tokens)
    own_counts = Counter("?" if tile.is_blank else tile.letter for tile in state["rack"])
    root_move = state["root_move"]
    if root_move.kind != "play":
        raise ValueError(f"registered Greedy root action is {root_move.kind}, not a play")
    board = state["board"].copy()
    for placement in root_move.placements:
        token = "?" if placement.is_blank else placement.letter
        if own_counts[token] <= 0:
            raise ValueError("root placement is inconsistent with the acting rack")
        own_counts[token] -= 1
        if own_counts[token] == 0:
            del own_counts[token]
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    packed_board = pack_board_cells(board)
    masks = pack_cross_masks(board, lexicon)
    bag = [(token, count) for token, count in sorted(residual.items())]
    _ensure_trie(lexicon)

    def evaluate(orders: list[list[str]]) -> tuple[list[dict], int]:
        rows, selected = scrabble_native.counter_search_expected_reply_values(
            packed_board,
            [opponent_counts.get(chr(65 + i), 0) for i in range(26)] + [opponent_counts.get("?", 0)],
            [own_counts.get(chr(65 + i), 0) for i in range(26)] + [own_counts.get("?", 0)],
            bag,
            masks,
            orders,
        )
        decoded = []
        for packed, value in rows:
            move = scored_tuple_to_move(packed)
            decoded.append({
                "placement_key": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
                "reply_score": move.score,
                "value": value,
            })
        return decoded, selected

    start8 = time.perf_counter()
    eight_rows, eight_selected = evaluate(worlds[:8])
    elapsed8 = time.perf_counter() - start8
    if time.perf_counter() >= deadline:
        raise TimeoutError("wall cap reached after eight-world evaluation")
    start512 = time.perf_counter()
    reference_rows, reference_selected = evaluate(worlds)
    elapsed512 = time.perf_counter() - start512
    key8 = [row["placement_key"] for row in eight_rows]
    key512 = [row["placement_key"] for row in reference_rows]
    if key8 != key512:
        raise AssertionError("native candidate support differs by world count")
    if eight_selected is None or reference_selected is None:
        raise AssertionError("nonempty public state produced no selected reply")
    errors = [abs(eight_rows[i]["value"] - reference_rows[i]["value"]) for i in range(len(key8))]
    # Reference regret is evaluated on the 512-world values, not on the pilot values.
    regret = reference_rows[eight_selected]["value"] - reference_rows[reference_selected]["value"]
    return {
        "game_index": state["game_index"],
        "seed": state["seed"],
        "ply": state["ply"],
        "board_rows": board.render().splitlines(),
        "acting_rack": "".join("?" if t.is_blank else t.letter for t in state["rack"]),
        "root_action_kind": root_move.kind,
        "root_action_score": root_move.score,
        "root_post_play_rack": "".join(token for token, count in sorted(own_counts.items()) for _ in range(count)),
        "public_unseen_count": len(unseen_tokens),
        "hypothetical_opponent_rack": "".join(opponent_tokens),
        "candidate_count": len(key8),
        "eight_selected_index": eight_selected,
        "reference_selected_index": reference_selected,
        "selected_reply_agreement": eight_selected == reference_selected,
        "reference_regret": regret,
        "mean_candidate_absolute_error": statistics.mean(errors) if errors else 0.0,
        "max_candidate_absolute_error": max(errors, default=0.0),
        "elapsed_8_seconds": elapsed8,
        "elapsed_512_seconds": elapsed512,
        "eight_values": [row["value"] for row in eight_rows],
        "reference_values": [row["value"] for row in reference_rows],
        "world_count": len(worlds),
        "unique_world_orders": len({tuple(order) for order in worlds}),
    }


def _cluster_bootstrap(rows: list[dict]) -> dict:
    by_game = {}
    for row in rows:
        by_game.setdefault(row["game_index"], []).append(row["reference_regret"])
    game_means = [statistics.mean(values) for _, values in sorted(by_game.items())]
    rng = random.Random(BOOTSTRAP_SEED)
    boot = []
    for _ in range(10_000):
        sample = [rng.choice(game_means) for _ in game_means]
        boot.append(statistics.mean(sample))
    boot.sort()
    return {
        "game_count": len(game_means),
        "game_mean_reference_regrets": game_means,
        "mean_reference_regret": statistics.mean(game_means),
        "bootstrap_95_percentile_interval": [boot[249], boot[9749]],
        "bootstrap_seed": BOOTSTRAP_SEED,
        "replicates": 10_000,
    }


def _write_checkpoint(output: Path, result: dict) -> None:
    temp = output.with_suffix(output.suffix + ".tmp")
    temp.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temp.replace(output)


def _worker(state_path: Path, state_index: int) -> None:
    with state_path.open("rb") as stream:
        state = pickle.load(stream)
    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    row = _evaluate_state(state, lexicon, state_index, time.perf_counter() + WALL_CAP_SECONDS)
    print(json.dumps(row), flush=True)


def run(output: Path) -> dict:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    started = time.perf_counter()
    deadline = started + WALL_CAP_SECONDS
    states = _public_states(lexicon)
    rows = []
    status = "COMPLETE"
    error = None
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="m508-public-state-") as temp_dir:
        temp_root = Path(temp_dir)
        for index, state in enumerate(states):
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                status = "INCOMPLETE_OR_INTEGRITY_FAILURE"
                error = "TimeoutError: registered 300-second wall cap reached before next state"
                break
            state_path = temp_root / f"state-{index:02d}.pkl"
            # The serialized payload was built exclusively from PublicView fields.
            state_path.write_bytes(pickle.dumps(state, protocol=pickle.HIGHEST_PROTOCOL))
            command = [sys.executable, str(Path(__file__).resolve()), "--worker-state", str(state_path), "--state-index", str(index)]
            env = os.environ.copy()
            env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
            print(f"M508 evaluating public state {index + 1}/{len(states)}", flush=True)
            proc = subprocess.Popen(
                command,
                cwd=ROOT,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                stdout, stderr = proc.communicate(timeout=remaining)
            except subprocess.TimeoutExpired:
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        check=False,
                    )
                else:
                    proc.kill()
                stdout, stderr = proc.communicate()
                status = "INCOMPLETE_OR_INTEGRITY_FAILURE"
                error = f"TimeoutError: worker {index} exceeded remaining {remaining:.3f}s; stderr={stderr[-500:]}"
                break
            if proc.returncode != 0:
                status = "INCOMPLETE_OR_INTEGRITY_FAILURE"
                error = f"Worker {index} exited {proc.returncode}; stderr={stderr[-1000:]}"
                break
            try:
                row = json.loads(stdout)
            except json.JSONDecodeError as exc:
                status = "INCOMPLETE_OR_INTEGRITY_FAILURE"
                error = f"Worker {index} returned invalid JSON: {exc}; stdout={stdout[-500:]}"
                break
            if row["game_index"] != state["game_index"] or row["ply"] != state["ply"]:
                status = "INCOMPLETE_OR_INTEGRITY_FAILURE"
                error = f"Worker {index} returned mismatched public-state identity"
                break
            rows.append(row)
            partial = {
                "experiment_id": "M-508",
                "status": "RUNNING",
                "game_seeds": list(SEEDS),
                "expected_public_states": len(states),
                "completed_public_states": len(rows),
                "wall_cap_seconds": WALL_CAP_SECONDS,
                "states": rows,
                "runner_sha256": _sha256(Path(__file__)),
            }
            _write_checkpoint(output, partial)

    elapsed = time.perf_counter() - started
    complete = status == "COMPLETE" and len(rows) == len(states)
    summary = {}
    if complete:
        summary = {
            "top_reply_agreement": statistics.mean(r["selected_reply_agreement"] for r in rows),
            "mean_reference_regret": statistics.mean(r["reference_regret"] for r in rows),
            "p95_reference_regret": sorted(r["reference_regret"] for r in rows)[15],
            "mean_candidate_absolute_error": statistics.mean(r["mean_candidate_absolute_error"] for r in rows),
            "median_elapsed_8_seconds": statistics.median(r["elapsed_8_seconds"] for r in rows),
            "median_elapsed_512_seconds": statistics.median(r["elapsed_512_seconds"] for r in rows),
            "cluster_bootstrap": _cluster_bootstrap(rows),
        }
    result = {
        "experiment_id": "M-508",
        "status": "DIAGNOSTIC_COMPLETE" if complete else status,
        "interpretation": "Estimator accuracy/cost diagnostic only; no competitive-strength inference.",
        "game_seeds": list(SEEDS),
        "ply_indices": list(PLY_INDICES),
        "expected_public_states": len(states),
        "completed_public_states": len(rows),
        "reference_worlds": REFERENCE_WORLDS,
        "wall_cap_seconds": WALL_CAP_SECONDS,
        "elapsed_seconds": elapsed,
        "error": error,
        "summary": summary,
        "states": rows,
        "runner_sha256": _sha256(Path(__file__)),
    }
    _write_checkpoint(output, result)
    print(json.dumps({k: v for k, v in result.items() if k != "states"}, indent=2), flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker-state", type=Path)
    parser.add_argument("--state-index", type=int, default=0)
    args = parser.parse_args()
    if args.worker_state is not None:
        _worker(args.worker_state, args.state_index)
    elif args.output is not None:
        run(args.output)
    else:
        parser.error("--output is required unless --worker-state is provided")
