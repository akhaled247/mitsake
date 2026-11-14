"""Evaluate paired-world reply-candidate racing on fresh public states."""

from __future__ import annotations

import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scrabble_native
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

SEEDS = tuple(range(5_071_320, 5_071_328))
PLIES = (6, 18)
REFERENCE_WORLDS = 512
RACE_WORLD_CAP = 8
WALL_CAP_SECONDS = 300.0
BOOTSTRAP_SEED = 5_162_027


def _tokens(counts: Counter) -> list[str]:
    return [token for token, count in sorted(counts.items()) for _ in range(count)]


def _public_states(lexicon) -> list[dict]:
    states = []
    greedy = GreedyAgent()
    for game_index, seed in enumerate(SEEDS):
        game = Game.new(lexicon, seed=seed)
        for ply in range(max(PLIES) + 1):
            if ply in PLIES:
                if game.turn != 0:
                    raise AssertionError("registered capture ply is not player 0's turn")
                view = game.public_view(0)
                root_move = greedy.choose(view)
                if root_move.kind != "play":
                    raise AssertionError(f"root action at seed={seed}, ply={ply} is {root_move.kind}")
                states.append({
                    "game_index": game_index,
                    "seed": seed,
                    "ply": ply,
                    "board": view.board,
                    "rack": list(view.rack),
                    "unseen": Counter(view.unseen),
                    "opponent_rack_size": view.opponent_rack_size,
                    "root_move": root_move,
                })
            game.apply(greedy.choose(game.public_view()))
    if len(states) != 16:
        raise AssertionError(f"expected 16 public states, got {len(states)}")
    return states


def _paired_se(values: list[float], leader_values: list[float]) -> tuple[float, float]:
    diffs = [x - y for x, y in zip(values, leader_values)]
    mean = statistics.mean(diffs)
    se = statistics.stdev(diffs) / (len(diffs) ** 0.5) if len(diffs) > 1 else float("inf")
    return mean, se


def _race(matrix: list[list[float]]) -> dict:
    active = list(range(len(matrix)))
    evaluated = 0
    for candidate in active:
        evaluated += 2
    n_worlds = 2
    while len(active) > 1 and n_worlds < RACE_WORLD_CAP:
        means = {i: statistics.mean(matrix[i][:n_worlds]) for i in active}
        leader = min(active, key=lambda i: means[i])
        leader_values = matrix[leader][:n_worlds]
        removed = []
        for candidate in active:
            if candidate == leader:
                continue
            disadvantage, se = _paired_se(matrix[candidate][:n_worlds], leader_values)
            if disadvantage > 2.0 * se:
                removed.append(candidate)
        if removed:
            active = [i for i in active if i not in removed]
            if len(active) == 1:
                break
        n_worlds += 1
        evaluated += len(active)
    means = {i: statistics.mean(matrix[i][:n_worlds]) for i in active}
    selected = min(active, key=lambda i: means[i])
    return {
        "selected_index": selected,
        "worlds_used": n_worlds,
        "active_at_stop": active,
        "candidate_world_evaluations": evaluated,
    }


def _state_values(state: dict, lexicon, state_index: int, deadline: float) -> dict:
    unseen = Counter(state["unseen"])
    unseen_tokens = _tokens(unseen)
    if len(unseen_tokens) < state["opponent_rack_size"]:
        raise AssertionError("public unseen multiset smaller than opponent rack")
    rack_rng = random.Random(5_161_000 + state_index)
    opponent_rack = rack_rng.sample(unseen_tokens, state["opponent_rack_size"])
    residual = unseen.copy()
    residual.subtract(opponent_rack)
    residual = +residual
    pool = _tokens(residual)
    world_rng = random.Random(5_162_000 + state_index)
    worlds = []
    for _ in range(REFERENCE_WORLDS):
        order = pool.copy()
        world_rng.shuffle(order)
        worlds.append(order)
    if any(Counter(order) != Counter(pool) for order in worlds):
        raise AssertionError("world sampling changed residual tile composition")

    own = Counter("?" if tile.is_blank else tile.letter for tile in state["rack"])
    board = state["board"].copy()
    move = state["root_move"]
    for placement in move.placements:
        key = "?" if placement.is_blank else placement.letter
        if own[key] <= 0:
            raise AssertionError("root play is inconsistent with public acting rack")
        own[key] -= 1
        if not own[key]:
            del own[key]
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    bag = [(token, count) for token, count in sorted(residual.items())]
    own_vec = [own.get(chr(65 + i), 0) for i in range(26)] + [own.get("?", 0)]
    opp_counts = Counter(opponent_rack)
    opp_vec = [opp_counts.get(chr(65 + i), 0) for i in range(26)] + [opp_counts.get("?", 0)]
    if time.perf_counter() >= deadline:
        raise TimeoutError("M516 300-second wall cap reached")
    started = time.perf_counter()
    rows = scrabble_native.counter_search_expected_reply_world_values(
        pack_board_cells(board),
        opp_vec,
        own_vec,
        bag,
        pack_cross_masks(board, lexicon),
        worlds,
    )
    elapsed = time.perf_counter() - started
    if time.perf_counter() >= deadline:
        raise TimeoutError("M516 300-second wall cap reached")
    keys = [
        [[p.row, p.col, p.letter, p.is_blank] for p in scored_tuple_to_move(row[0]).placements]
        for row in rows
    ]
    matrix = [[float(value) for value in row[1]] for row in rows]
    timings = [[float(value) for value in row[2]] for row in rows]
    if not matrix or any(len(row) != REFERENCE_WORLDS for row in matrix):
        raise AssertionError("native per-world output has inconsistent candidate/world support")
    if any(len(t) != REFERENCE_WORLDS for t in timings):
        raise AssertionError("native timing matrix does not align with value matrix")
    if any(not (-1e9 < value < 1e9) for row in matrix for value in row):
        raise AssertionError("native per-world reply value is nonfinite or out of range")
    if any(value < 0 or value >= 1e6 for row in timings for value in row):
        raise AssertionError("native per-world elapsed time is invalid")

    reference_means = [statistics.mean(row) for row in matrix]
    reference_selected = min(range(len(matrix)), key=lambda i: reference_means[i])
    race = _race(matrix)
    fixed = {}
    for k in (2, 4, 8):
        selected = min(range(len(matrix)), key=lambda i: statistics.mean(matrix[i][:k]))
        fixed[str(k)] = {
            "selected_index": selected,
            "regret": reference_means[selected] - reference_means[reference_selected],
            "agreement": selected == reference_selected,
            "candidate_world_evaluations": len(matrix) * k,
            "projected_kernel_ms": sum(timings[i][w] for i in range(len(matrix)) for w in range(k)),
        }
    race_selected = race["selected_index"]
    reference_best = reference_means[reference_selected]
    race_regret = reference_means[race_selected] - reference_best
    if race_regret < -1e-9:
        raise AssertionError("reference regret is negative; candidate identity/indexing is invalid")
    projected_race_ms = sum(
        timings[candidate][world]
        for candidate in range(len(matrix))
        for world in range(2)
    )
    for world in range(2, race["worlds_used"]):
        projected_race_ms += sum(timings[candidate][world] for candidate in race["active_at_stop"])
    return {
        "game_index": state["game_index"],
        "seed": state["seed"],
        "ply": state["ply"],
        "root_action_score": move.score,
        "candidate_count": len(matrix),
        "candidate_keys": keys,
        "reference_means": reference_means,
        "reference_selected_index": reference_selected,
        "fixed_world_counts": fixed,
        "racer": {
            **race,
            "regret": race_regret,
            "agreement": race_selected == reference_selected,
            "projected_kernel_ms": projected_race_ms,
        },
        "reference_kernel_ms": sum(sum(row) for row in timings),
        "reference_native_call_seconds": elapsed,
        "board_rows": board.render().splitlines(),
    }


def _cluster_bootstrap_upper(rows: list[dict]) -> tuple[float, float]:
    clusters: dict[int, list[float]] = {}
    for row in rows:
        clusters.setdefault(row["game_index"], []).append(row["racer"]["regret"])
    means = [statistics.mean(values) for _, values in sorted(clusters.items())]
    rng = random.Random(BOOTSTRAP_SEED)
    samples = sorted(statistics.mean(rng.choice(means) for _ in means) for _ in range(10_000))
    return samples[249], samples[9749]


def run(output: Path) -> dict:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    _ensure_trie(lexicon)
    started = time.perf_counter()
    deadline = started + WALL_CAP_SECONDS
    states = []
    error = None
    for index, state in enumerate(_public_states(lexicon)):
        try:
            row = _state_values(state, lexicon, index, deadline)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            break
        states.append(row)
        partial = {
            "experiment_id": "M-516",
            "status": "RUNNING_PARTIAL",
            "completed_states": len(states),
            "expected_states": 16,
            "elapsed_seconds": time.perf_counter() - started,
            "states": states,
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(partial, indent=2) + "\n", encoding="utf-8")
        print(f"M516 state {len(states)}/16 seed={row['seed']} ply={row['ply']}", flush=True)

    if len(states) != 16:
        result = {
            "experiment_id": "M-516",
            "status": "INCOMPLETE_OR_INTEGRITY_FAILURE",
            "interpretation": "No cohort-level statistic or gate decision is permitted.",
            "seeds": list(SEEDS),
            "plies": list(PLIES),
            "reference_worlds": REFERENCE_WORLDS,
            "wall_cap_seconds": WALL_CAP_SECONDS,
            "completed_states": len(states),
            "error": error,
            "elapsed_seconds": time.perf_counter() - started,
            "states": states,
        }
    else:
        regrets = [row["racer"]["regret"] for row in states]
        ci = _cluster_bootstrap_upper(states)
        racer_evals = statistics.mean(row["racer"]["candidate_world_evaluations"] for row in states)
        fixed8_evals = statistics.mean(row["fixed_world_counts"]["8"]["candidate_world_evaluations"] for row in states)
        eval_reduction = 1.0 - racer_evals / fixed8_evals
        agreement = statistics.mean(row["racer"]["agreement"] for row in states)
        mean_regret = statistics.mean(regrets)
        passed = mean_regret <= 0.5 and ci[1] <= 1.0 and agreement >= 0.875 and eval_reduction >= 0.20
        result = {
            "experiment_id": "M-516",
            "status": "DIAGNOSTIC_GATES_PASSED" if passed else "DIAGNOSTIC_GATES_FAILED",
            "interpretation": "Mechanism-isolation result only; no competitive strength inference.",
            "seeds": list(SEEDS),
            "plies": list(PLIES),
            "reference_worlds": REFERENCE_WORLDS,
            "wall_cap_seconds": WALL_CAP_SECONDS,
            "completed_states": 16,
            "mean_racer_regret": mean_regret,
            "game_cluster_bootstrap_mean_regret_ci95": list(ci),
            "racer_agreement": agreement,
            "mean_candidate_world_evaluations_racer": racer_evals,
            "mean_candidate_world_evaluations_fixed8": fixed8_evals,
            "candidate_world_evaluation_reduction_vs_fixed8": eval_reduction,
            "mean_racer_worlds": statistics.mean(row["racer"]["worlds_used"] for row in states),
            "mean_projected_racer_kernel_ms": statistics.mean(row["racer"]["projected_kernel_ms"] for row in states),
            "mean_fixed8_projected_kernel_ms": statistics.mean(row["fixed_world_counts"]["8"]["projected_kernel_ms"] for row in states),
            "mean_full_reference_native_call_seconds": statistics.mean(row["reference_native_call_seconds"] for row in states),
            "fixed_metrics": {},
            "bootstrap_seed": BOOTSTRAP_SEED,
            "bootstrap_replicates": 10_000,
            "elapsed_seconds": time.perf_counter() - started,
            "states": states,
        }
        for k in (2, 4, 8):
            result["fixed_metrics"][str(k)] = {
                "mean_regret": statistics.mean(row["fixed_world_counts"][str(k)]["regret"] for row in states),
                "agreement": statistics.mean(row["fixed_world_counts"][str(k)]["agreement"] for row in states),
                "mean_candidate_world_evaluations": statistics.mean(row["fixed_world_counts"][str(k)]["candidate_world_evaluations"] for row in states),
                "mean_projected_kernel_ms": statistics.mean(row["fixed_world_counts"][str(k)]["projected_kernel_ms"] for row in states),
            }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "states"}, indent=2), flush=True)
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-516_paired_world_response_racing_results.json",
    )
    args = parser.parse_args()
    run(args.output)
