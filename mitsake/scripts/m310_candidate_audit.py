"""M-310 public-information candidate ranking for captured live turns."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import BOARD_SIZE, Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, notation
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates
from scrabble_engine.tiles import DISTRIBUTION, Tile


def _board(rows: list[str]) -> Board:
    if len(rows) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in rows):
        raise ValueError("board must contain 15 rows of 15 cells")
    board = Board()
    for r, row in enumerate(rows):
        for c, token in enumerate(row):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    return board


def _rack(token: str) -> tuple[Tile, ...]:
    return tuple(Tile("?", True) if c == "?" else Tile(c.upper(), c.islower()) for c in token)


def _placements_key(move: Move) -> tuple[tuple[int, int, str, bool], ...]:
    return tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def _actual_key(row: dict) -> tuple[tuple[int, int, str, bool], ...] | None:
    before, after = row["board_before"], row["board_after"]
    placements = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if before[r][c] == "." and after[r][c] != ".":
                token = after[r][c]
                placements.append((r, c, token.upper(), token.islower()))
    return tuple(sorted(placements)) if placements else None


def _public_unseen(board_rows: list[str], rack: tuple[Tile, ...]) -> Counter:
    unseen = Counter(DISTRIBUTION)
    for row in board_rows:
        for token in row:
            if token != ".":
                unseen["?"] -= int(token.islower())
                unseen[token.upper()] -= int(token.isupper())
    for tile in rack:
        unseen[tile.token()] -= 1
    if any(count < 0 for count in unseen.values()):
        raise ValueError("public board and acting rack exceed the tile distribution")
    return Counter({token: count for token, count in unseen.items() if count})


def _position_seed(seed: int, turn_index: int) -> int:
    raw = f"M310:{seed}:{turn_index}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _select_positions(rows: list[dict]) -> list[dict]:
    bins = ((61, 100), (31, 60), (15, 30), (0, 14))
    selected = []
    for low, high in bins:
        choices = [r for r in rows if low <= int(r["bag_count_before"]) <= high]
        if choices:
            selected.append(min(choices, key=lambda r: int(r["turn_index"])))
    return selected


def _with_zero_streaks(rows: list[dict]) -> list[dict]:
    streak = 0
    annotated = []
    for row in sorted(rows, key=lambda item: int(item["turn_index"])):
        copied = dict(row)
        copied["consecutive_zeros_before"] = streak
        annotated.append(copied)
        streak = streak + 1 if int(row["move_score"]) == 0 else 0
    return annotated


def _evaluate_position(row: dict, lexicon, cap_ms: float) -> dict:
    start = time.perf_counter()
    board = _board(row["board_before"])
    rack = _rack(row["acting_rack_before"])
    opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
    unseen = _public_unseen(row["board_before"], rack)
    if sum(unseen.values()) != int(row["bag_count_before"]) + opponent_size:
        raise ValueError("public unseen multiset count does not match bag plus hidden rack size")
    view = PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=opponent_size,
        bag_count=int(row["bag_count_before"]),
        scores=tuple(row["scores_before"]),
        player=int(row["player"]),
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=int(row["consecutive_zeros_before"]),
    )
    all_python_plays = generate_plays(board, rack, lexicon)
    rust_candidates = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")[:12]
    python_candidates = _rank_search_candidates(
        all_python_plays,
        view,
        candidates=12,
        candidate_pool="equity_score_union",
    )[:12]
    rust_keys = [_placements_key(move) for move in rust_candidates]
    python_keys = [_placements_key(move) for move in python_candidates]
    if rust_keys != python_keys:
        raise ValueError("Rust/Python candidate order parity failed")

    actual = _actual_key(row)
    verified_actual = False
    if row["move_kind"] == "play":
        actual_move = next((move for move in all_python_plays if _placements_key(move) == actual), None)
        if actual_move is None:
            raise ValueError("board transition does not identify a legal play from the acting rack")
        if notation(board, actual_move) != row["move_notation"]:
            raise ValueError("board transition play disagrees with live move notation")
        if actual_move.score != int(row["move_score"]):
            raise ValueError("board transition play disagrees with live score")
        verified_actual = True
    elif row["move_kind"] in ("pass", "exchange"):
        if actual is not None or int(row["move_score"]) != 0:
            raise ValueError("non-play action has a board delta or nonzero score")
        verified_actual = True
    else:
        raise ValueError(f"unsupported live move kind {row['move_kind']!r}")

    unseen_tiles = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    pos_seed = _position_seed(int(row["seed"]), int(row["turn_index"]))
    sampler = random.Random(pos_seed)
    worlds = [sampler.sample(unseen_tiles, opponent_size) for _ in range(8)]
    candidate_values: list[dict] = []
    failure = None
    for rank, move in enumerate(rust_candidates, start=1):
        candidate_start = time.perf_counter()
        values = []
        world_elapsed = []
        for world_index, sampled in enumerate(worlds):
            if (time.perf_counter() - start) * 1000.0 >= cap_ms:
                failure = "position_time_cap"
                break
            try:
                world_start = time.perf_counter()
                value = native_diagnostic_depth2_trial_value(
                    view,
                    move,
                    sampled,
                    seed=pos_seed + world_index,
                )
                world_elapsed.append(round((time.perf_counter() - world_start) * 1000.0, 3))
            except Exception as exc:  # Keep the failure diagnostic; never rank partial positions.
                failure = f"evaluation_error:{type(exc).__name__}:{exc}"
                break
            values.append(value)
        candidate_values.append(
            {
                "candidate_rank": rank,
                "placements": [list(p) for p in rust_keys[rank - 1]],
                "world_values": values,
                "completed_worlds": len(values),
                "mean_value": sum(values) / len(values) if len(values) == 8 else None,
                "world_elapsed_ms": world_elapsed,
                "elapsed_ms": round((time.perf_counter() - candidate_start) * 1000.0, 3),
                "fallback_state": "none" if len(values) == 8 else "incomplete",
            }
        )
        if failure:
            break

    complete = failure is None and len(candidate_values) == len(rust_candidates) and all(
        item["completed_worlds"] == 8 for item in candidate_values
    )
    actual_identity = None if actual is None else [list(p) for p in actual]
    actual_in_pool = actual is not None and actual in rust_keys
    ranked_actual = None
    regret = None
    if complete and actual_in_pool:
        means = [sum(item["world_values"]) / 8 for item in candidate_values]
        order = sorted(range(len(means)), key=lambda i: (-means[i], i))
        ranked_actual = order.index(rust_keys.index(actual)) + 1
        regret = max(means) - means[rust_keys.index(actual)]
    return {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "bag_bin": "61+" if row["bag_count_before"] >= 61 else "31-60" if row["bag_count_before"] >= 31 else "15-30" if row["bag_count_before"] >= 15 else "0-14",
        "candidate_count": len(rust_candidates),
        "rust_python_order_match": rust_keys == python_keys,
        "actual_play": actual_identity,
        "actual_transition_verified": verified_actual,
        "actual_in_pool": actual_in_pool,
        "complete": complete,
        "failure": failure,
        "elapsed_ms": round((time.perf_counter() - start) * 1000.0, 3),
        "candidate_values": candidate_values,
        "actual_model_rank": ranked_actual,
        "model_regret": regret,
    }


def run(input_jsonl: Path, output_json: Path, lexicon_path: str, cap_ms: float = 6000.0) -> dict:
    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with input_jsonl.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("agent_id") == "search" and "acting_rack_before" in row:
                by_game[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    positions = [
        row
        for game_rows in by_game.values()
        for row in _select_positions(_with_zero_streaks(game_rows))
    ]
    results = [_evaluate_position(row, lexicon, cap_ms) for row in positions]
    by_game_results: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for result in results:
        by_game_results[(result["seed"], result["game_index"])].append(result)
    game_ranks = [
        sum(result["actual_model_rank"] for result in group if result["actual_model_rank"] is not None)
        / sum(result["actual_model_rank"] is not None for result in group)
        for group in by_game_results.values()
        if any(result["actual_model_rank"] is not None for result in group)
    ]
    game_regrets = [
        sum(result["model_regret"] for result in group if result["model_regret"] is not None)
        / sum(result["model_regret"] is not None for result in group)
        for group in by_game_results.values()
        if any(result["model_regret"] is not None for result in group)
    ]
    def clustered_interval(values: list[float], *, seed: int) -> list[float] | None:
        if not values:
            return None
        rng = random.Random(seed)
        means = sorted(
            sum(rng.choice(values) for _ in values) / len(values)
            for _ in range(10000)
        )
        return [means[249], means[9749]]

    report = {
        "schema_version": 1,
        "purpose": "M-310 model-based candidate audit; observational, not a strength estimate",
        "input_jsonl": str(input_jsonl),
        "lexicon": lexicon.name,
        "scheduled_games_with_search_turns": len(by_game),
        "selected_positions": len(results),
        "complete_positions": sum(result["complete"] for result in results),
        "incomplete_positions": sum(not result["complete"] for result in results),
        "candidate_pool_coverage": sum(result["actual_in_pool"] for result in results),
        "complete_actual_rank_positions": sum(result["actual_model_rank"] is not None for result in results),
        "game_cluster_actual_rank_mean": sum(game_ranks) / len(game_ranks) if game_ranks else None,
        "game_cluster_actual_rank_ci95": clustered_interval(game_ranks, seed=31001),
        "game_cluster_model_regret_mean": sum(game_regrets) / len(game_regrets) if game_regrets else None,
        "game_cluster_model_regret_ci95": clustered_interval(game_regrets, seed=31002),
        "positions": results,
    }
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--position-cap-ms", type=float, default=6000.0)
    args = parser.parse_args(argv)
    result = run(args.input_jsonl, args.output_json, args.lexicon, args.position_cap_ms)
    print(json.dumps({key: value for key, value in result.items() if key != "positions"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
