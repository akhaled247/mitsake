"""Measure adaptive 2/4/8-world reply selection against 512 public worlds."""

from __future__ import annotations

import argparse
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
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, scored_tuple_to_move
from scrabble_engine.tiles import Tile

SEEDS = tuple(range(5_071_310, 5_071_318))
PLIES = (6, 18)
K_VALUES = (2, 4, 8, 512)
LEADER_GAP = 12.0
WALL_CAP_SECONDS = 300.0
BOOTSTRAP_SEED = 5_122_027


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
                states.append({
                    "game_index": game_index,
                    "seed": seed,
                    "ply": ply,
                    "board": view.board,
                    "rack": list(view.rack),
                    "unseen": Counter(view.unseen),
                    "opponent_rack_size": view.opponent_rack_size,
                    "root_move": greedy.choose(view),
                })
            game.apply(greedy.choose(game.public_view()))
    if len(states) != 16:
        raise AssertionError(f"expected 16 public states, got {len(states)}")
    return states


def _evaluate(state: dict, lexicon, state_index: int, deadline: float) -> dict:
    unseen = Counter(state["unseen"])
    tokens = _tokens(unseen)
    if len(tokens) < state["opponent_rack_size"]:
        raise ValueError("public unseen multiset smaller than opponent rack")
    rack_rng = random.Random(5_121_000 + state_index)
    opponent_rack = rack_rng.sample(tokens, state["opponent_rack_size"])
    residual = unseen.copy()
    residual.subtract(opponent_rack)
    residual = +residual
    pool = _tokens(residual)
    world_rng = random.Random(5_122_000 + state_index)
    worlds = []
    for _ in range(512):
        order = pool.copy()
        world_rng.shuffle(order)
        worlds.append(order)
    if any(Counter(order) != Counter(pool) for order in worlds):
        raise AssertionError("world sampling changed residual tile composition")

    own = Counter("?" if tile.is_blank else tile.letter for tile in state["rack"])
    move = state["root_move"]
    if move.kind != "play":
        raise ValueError(f"root move was {move.kind}, expected play")
    board = state["board"].copy()
    for p in move.placements:
        key = "?" if p.is_blank else p.letter
        if own[key] <= 0:
            raise AssertionError("public root play is inconsistent with acting rack")
        own[key] -= 1
        if not own[key]:
            del own[key]
        board.place(p.row, p.col, Tile(p.letter, p.is_blank))
    packed = pack_board_cells(board)
    masks = pack_cross_masks(board, lexicon)
    bag = [(token, count) for token, count in sorted(residual.items())]
    own_vec = [own.get(chr(65 + i), 0) for i in range(26)] + [own.get("?", 0)]
    opp_vec = [Counter(opponent_rack).get(chr(65 + i), 0) for i in range(26)] + [Counter(opponent_rack).get("?", 0)]

    def run(k: int) -> tuple[list[dict], int, float]:
        if time.perf_counter() >= deadline:
            raise TimeoutError("M512 300-second wall cap reached")
        started = time.perf_counter()
        rows, selected = scrabble_native.counter_search_expected_reply_values(
            packed, opp_vec, own_vec, bag, masks, worlds[:k]
        )
        elapsed = time.perf_counter() - started
        if time.perf_counter() >= deadline:
            raise TimeoutError("M512 300-second wall cap reached")
        decoded = []
        for packed_move, value in rows:
            decoded.append({
                "key": [[p.row, p.col, p.letter, p.is_blank] for p in scored_tuple_to_move(packed_move).placements],
                "value": float(value),
            })
        if selected is None or not decoded or any(not (-1e9 < row["value"] < 1e9) for row in decoded):
            raise AssertionError(f"invalid native result at K={k}")
        return decoded, int(selected), elapsed

    evaluated = {k: run(k) for k in K_VALUES}
    support = [row["key"] for row in evaluated[2][0]]
    if any([row["key"] for row in evaluated[k][0]] != support for k in K_VALUES):
        raise AssertionError("candidate support changed with world count")
    reference_rows, reference_selected, _ = evaluated[512]
    reference_best = min(row["value"] for row in reference_rows)
    fixed = {}
    for k in (2, 4, 8):
        rows, selected, elapsed = evaluated[k]
        ordered = sorted(row["value"] for row in rows)
        gap = ordered[1] - ordered[0] if len(ordered) > 1 else float("inf")
        # Score the selected action using the reference values, not its pilot estimate.
        regret = reference_rows[selected]["value"] - reference_rows[reference_selected]["value"]
        fixed[str(k)] = {
            "selected_index": selected,
            "selected_key": rows[selected]["key"],
            "reference_regret": regret,
            "agreement": selected == reference_selected,
            "mean_absolute_value_error": statistics.mean(abs(rows[i]["value"] - reference_rows[i]["value"]) for i in range(len(rows))),
            "leader_gap": gap,
            "elapsed_seconds": elapsed,
            "values": [row["value"] for row in rows],
        }
    adaptive_k = 8
    if fixed["2"]["leader_gap"] >= LEADER_GAP:
        adaptive_k = 2
    elif fixed["4"]["leader_gap"] >= LEADER_GAP:
        adaptive_k = 4
    adaptive = fixed[str(adaptive_k)]
    return {
        "game_index": state["game_index"],
        "seed": state["seed"],
        "ply": state["ply"],
        "root_action_kind": move.kind,
        "root_action_score": move.score,
        "root_post_play_rack": "".join(token for token, count in sorted(own.items()) for _ in range(count)),
        "public_unseen_count": len(tokens),
        "hypothetical_opponent_rack": "".join(opponent_rack),
        "candidate_count": len(support),
        "reference_selected_index": reference_selected,
        "reference_values": [row["value"] for row in reference_rows],
        "fixed_world_counts": fixed,
        "adaptive_gap_threshold": LEADER_GAP,
        "adaptive_world_count": adaptive_k,
        "adaptive_selected_index": adaptive["selected_index"],
        "adaptive_reference_regret": adaptive["reference_regret"],
        "adaptive_agreement": adaptive["agreement"],
        "adaptive_projected_elapsed_seconds": adaptive["elapsed_seconds"],
        "board_rows": board.render().splitlines(),
    }


def _bootstrap(rows: list[dict]) -> list[float]:
    clusters: dict[int, list[float]] = {}
    for row in rows:
        clusters.setdefault(row["game_index"], []).append(row["adaptive_reference_regret"])
    means = [statistics.mean(v) for _, v in sorted(clusters.items())]
    rng = random.Random(BOOTSTRAP_SEED)
    boot = sorted(statistics.mean(rng.choice(means) for _ in means) for _ in range(10_000))
    return [boot[249], boot[9749]]


def run(output: Path) -> dict:
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    lexicon = get_cached_lexicon(str(default_lexicon_path().resolve()))
    _ensure_trie(lexicon)
    started = time.perf_counter()
    deadline = started + WALL_CAP_SECONDS
    rows = []
    status = "DIAGNOSTIC_COMPLETE"
    error = None
    for index, state in enumerate(_public_states(lexicon)):
        try:
            row = _evaluate(state, lexicon, index, deadline)
        except Exception as exc:
            status = "INCOMPLETE_OR_INTEGRITY_FAILURE"
            error = f"{type(exc).__name__}: {exc}"
            break
        rows.append(row)
        partial = {
            "experiment_id": "M-512", "status": "RUNNING_PARTIAL",
            "completed_states": len(rows), "expected_states": 16,
            "elapsed_seconds": time.perf_counter() - started, "states": rows,
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(partial, indent=2) + "\n", encoding="utf-8")
        print(f"M512 state {len(rows)}/16 seed={row['seed']} ply={row['ply']}", flush=True)
    if len(rows) == 16:
        adaptive_regrets = [row["adaptive_reference_regret"] for row in rows]
        summary = {
            "adaptive_mean_regret": statistics.mean(adaptive_regrets),
            "adaptive_top_reply_agreement": statistics.mean(row["adaptive_agreement"] for row in rows),
            "adaptive_selected_world_counts": dict(Counter(row["adaptive_world_count"] for row in rows)),
            "adaptive_median_projected_seconds": statistics.median(row["adaptive_projected_elapsed_seconds"] for row in rows),
            "fixed_8_median_seconds": statistics.median(row["fixed_world_counts"]["8"]["elapsed_seconds"] for row in rows),
            "fixed_metrics": {},
            "cluster_bootstrap_mean_regret_ci95": _bootstrap(rows),
            "bootstrap_seed": BOOTSTRAP_SEED,
            "bootstrap_replicates": 10_000,
        }
        for k in (2, 4, 8):
            selected = [row["fixed_world_counts"][str(k)] for row in rows]
            summary["fixed_metrics"][str(k)] = {
                "mean_regret": statistics.mean(x["reference_regret"] for x in selected),
                "agreement": statistics.mean(x["agreement"] for x in selected),
                "median_seconds": statistics.median(x["elapsed_seconds"] for x in selected),
            }
    else:
        summary = None
    result = {
        "experiment_id": "M-512",
        "status": status if summary is not None else "INCOMPLETE_OR_INTEGRITY_FAILURE",
        "interpretation": "Public-state accuracy/cost diagnostic only; no competitive-strength inference.",
        "seeds": list(SEEDS), "plies": list(PLIES), "leader_gap_threshold": LEADER_GAP,
        "reference_worlds": 512, "wall_cap_seconds": WALL_CAP_SECONDS,
        "elapsed_seconds": time.perf_counter() - started,
        "completed_states": len(rows), "expected_states": 16, "error": error,
        "summary": summary, "states": rows,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-512_v2_adaptive_reply_world_accuracy_results.json")
    args = parser.parse_args()
    print(json.dumps(run(args.output), indent=2))
