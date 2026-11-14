"""Audit counterfactual opponent-score exposure of current root candidates."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, notation
from scrabble_engine.native_bridge import native_max_play_score, native_rank_search_candidates
from scrabble_engine.rules import Placement, score_placements
from scrabble_engine.tiles import DISTRIBUTION, Tile
from scripts.m310_candidate_audit import _actual_key, _board, _placements_key, _public_unseen, _rack, _with_zero_streaks

EXPECTED_SEEDS = set(range(20266279, 20266299))
EXPECTED_POSITIONS = 219
WORLDS = 8


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _sample_seed(seed: int, turn: int) -> int:
    raw = f"M355:{seed}:{turn}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def _percentile(values: list[int], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(p * len(ordered)) - 1))
    return float(ordered[index])


def _ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[order[k]] = rank
        i = j
    return ranks


def _spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 3:
        return None
    rx, ry = _ranks(x), _ranks(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    dx, dy = [v - mx for v in rx], [v - my for v in ry]
    denom = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    return sum(a * b for a, b in zip(dx, dy)) / denom if denom else None


def _cluster_bootstrap(rows: list[dict], metric, seed: int, samples: int = 10000) -> list[float] | None:
    groups: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row["seed"], row["game_index"])].append(row)
    keys = sorted(groups)
    if len(keys) < 2:
        return None
    rng = random.Random(seed)
    estimates = []
    for _ in range(samples):
        draw = rng.choices(keys, k=len(keys))
        sample = [row for key in draw for row in groups[key]]
        value = metric(sample)
        if value is not None and math.isfinite(value):
            estimates.append(value)
    estimates.sort()
    if not estimates:
        return None
    return [estimates[int(.025 * len(estimates))], estimates[min(len(estimates) - 1, int(.975 * len(estimates)))]]


def _phase(bag: int) -> str:
    if bag > 60:
        return "61+"
    if bag > 30:
        return "31-60"
    if bag > 14:
        return "15-30"
    return "0-14"


def _emptying_ends(board_move: Move, rack_size: int, bag_count: int) -> bool:
    return bag_count == 0 and len(board_move.placements) == rack_size


def _evaluate_position(search_row: dict, reply_row: dict, lexicon, rng: random.Random) -> dict:
    board = _board(search_row["board_before"])
    rack = _rack(search_row["acting_rack_before"])
    player = int(search_row["player"])
    opponent = 1 - player
    opp_size = int(search_row["rack_sizes_before"][opponent])
    bag_count = int(search_row["bag_count_before"])
    unseen = _public_unseen(search_row["board_before"], rack)
    if sum(unseen.values()) != bag_count + opp_size:
        raise ValueError("unseen multiset does not equal bag plus opponent rack")

    view = PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=opp_size,
        bag_count=bag_count,
        scores=tuple(search_row["scores_before"]),
        player=player,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=int(search_row.get("consecutive_zeros_before", 0)),
    )
    all_plays = generate_plays(board, rack, lexicon)
    native_candidates = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")[:12]
    python_candidates = _rank_search_candidates(all_plays, view, candidates=12, candidate_pool="equity_score_union")[:12]
    native_keys = [_placements_key(move) for move in native_candidates]
    python_keys = [_placements_key(move) for move in python_candidates]
    if native_keys != python_keys or len(native_candidates) != 12:
        mismatch = next((i for i, pair in enumerate(zip(native_keys, python_keys)) if pair[0] != pair[1]), None)
        raise ValueError(
            "native/Python candidate parity failed "
            f"(native={len(native_keys)}, python={len(python_keys)}, first_mismatch={mismatch}, "
            f"native_at_mismatch={native_keys[mismatch] if mismatch is not None else None}, "
            f"python_at_mismatch={python_keys[mismatch] if mismatch is not None else None})"
        )

    chosen_key = _actual_key(search_row)
    if chosen_key is None:
        raise ValueError("search action has no board placement")
    chosen = next((move for move in all_plays if _placements_key(move) == chosen_key), None)
    if chosen is None:
        raise ValueError("actual search move is not legal from logged rack")
    if notation(board, chosen) != search_row["move_notation"]:
        raise ValueError("actual move notation mismatch")
    if chosen.score != int(search_row["move_score"]):
        raise ValueError("actual move score mismatch")
    chosen_index = next((i for i, move in enumerate(native_candidates) if _placements_key(move) == chosen_key), None)
    selected_move_in_root_pool = chosen_index is not None
    if not selected_move_in_root_pool:
        chosen_index = len(native_candidates)
        native_candidates.append(chosen)
        native_keys.append(chosen_key)

    reply_key = _actual_key(reply_row)
    if reply_row.get("move_kind") != "play" or reply_key is None:
        raise ValueError("eligible following row is not a play")
    reply_placements = [Placement(r, c, letter, blank) for r, c, letter, blank in reply_key]
    reply_raw_score = score_placements(_board(reply_row["board_before"]), reply_placements, lexicon).score
    reply_score_delta = int(reply_row["scores_after"][int(reply_row["player"])]) - int(
        reply_row["scores_before"][int(reply_row["player"])]
    )
    if reply_score_delta != int(reply_row["move_score"]) or reply_score_delta < reply_raw_score:
        raise ValueError("observed reply score delta disagrees with logged score or raw placement score")
    if not reply_row.get("game_over") and reply_score_delta != reply_raw_score:
        raise ValueError("nonterminal reply has an unexplained placement-to-score delta")

    expanded = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    sampled_racks = [
        tuple(Tile("?", True) if token == "?" else Tile(token) for token in rng.sample(expanded, opp_size))
        for _ in range(WORLDS)
    ]
    candidate_records = []
    for index, move in enumerate(native_candidates):
        move_equity = equity(board, rack, move, lexicon_name=lexicon.name)
        terminal = _emptying_ends(move, len(rack), bag_count)
        world_scores: list[int] = []
        if not terminal:
            after = board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            for opponent_rack in sampled_racks:
                world_scores.append(native_max_play_score(after, opponent_rack, lexicon).max_score)
        candidate_records.append({
            "candidate_rank_equity": index + 1 if index < 12 else None,
            "comparison_action_index": index + 1,
            "candidate_pool_member": index < 12,
            "is_selected_move": index == chosen_index,
            "placements": [list(item) for item in native_keys[index]],
            "move_score": move.score,
            "static_equity": move_equity,
            "terminal_if_played": terminal,
            "opponent_best_scores_by_world": world_scores,
            "mean_opponent_best_score": statistics.mean(world_scores) if world_scores else None,
            "p90_opponent_best_score": _percentile(world_scores, .9) if world_scores else None,
        })

    chosen_record = candidate_records[chosen_index]
    if chosen_record["terminal_if_played"] or len(chosen_record["opponent_best_scores_by_world"]) != WORLDS:
        raise ValueError("observed selected move cannot have an opponent reply in this game")
    robust_dominators = []
    for index, candidate in enumerate(candidate_records):
        if index == chosen_index or candidate["terminal_if_played"]:
            continue
        equity_not_worse = candidate["static_equity"] >= chosen_record["static_equity"] - 1e-9
        per_world_not_worse = all(
            left <= right
            for left, right in zip(candidate["opponent_best_scores_by_world"], chosen_record["opponent_best_scores_by_world"])
        )
        strict = (
            candidate["static_equity"] > chosen_record["static_equity"] + 1e-9
            or any(left < right for left, right in zip(candidate["opponent_best_scores_by_world"], chosen_record["opponent_best_scores_by_world"]))
        )
        if equity_not_worse and per_world_not_worse and strict:
            robust_dominators.append(index)

    exposure_means = [item["mean_opponent_best_score"] for item in candidate_records if not item["terminal_if_played"]]
    chosen_exposure_rank = 1 + sum(value < chosen_record["mean_opponent_best_score"] for value in exposure_means)
    return {
        "seed": int(search_row["seed"]),
        "game_index": int(search_row["game_index"]),
        "turn_index": int(search_row["turn_index"]),
        "bag_count": bag_count,
        "phase_bin": _phase(bag_count),
        "legal_action_count": len(all_plays),
        "spread_margin_before": int(search_row["scores_before"][player]) - int(search_row["scores_before"][opponent]),
        "actual_reply_score": reply_raw_score,
        "actual_reply_settled_score_delta": reply_score_delta,
        "chosen_candidate_rank_equity": chosen_index + 1 if selected_move_in_root_pool else None,
        "selected_move_in_root_pool": selected_move_in_root_pool,
        "chosen_move_score": chosen.score,
        "chosen_static_equity": chosen_record["static_equity"],
        "chosen_mean_opponent_best_score": chosen_record["mean_opponent_best_score"],
        "chosen_p90_opponent_best_score": chosen_record["p90_opponent_best_score"],
        "chosen_exposure_rank_low_is_better": chosen_exposure_rank,
        "robustly_dominated": bool(robust_dominators),
        "robust_dominator_ranks": [i + 1 for i in robust_dominators],
        "world_count": WORLDS,
        "root_candidate_count": 12,
        "candidate_count": len(candidate_records),
        "candidates": candidate_records,
    }


def run(trace_path: Path, output_path: Path, lexicon_path: str, wall_cap: float) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            if "acting_rack_before" in row and row.get("agent_id") != "search":
                raise ValueError("acting rack leaked into a non-search row")
            games[(int(row["seed"]), int(row["game_index"]))].append(row)
    observed_seeds = {key[0] for key in games}
    if observed_seeds != EXPECTED_SEEDS or len(games) != 20:
        raise ValueError("input is not the frozen M-352 20-game replacement cohort")

    selected = []
    scheduled = 0
    exclusions = []
    for game_key, raw_rows in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda item: int(item["turn_index"])))
        for index, row in enumerate(rows):
            if row.get("agent_id") != "search" or row.get("move_kind") != "play":
                continue
            if index + 1 >= len(rows) or rows[index + 1].get("agent_id") != "macondo-simming":
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": "no_following_macondo_row"})
                continue
            scheduled += 1
            reply = rows[index + 1]
            if reply.get("move_kind") != "play":
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": "following_macondo_non_play"})
                continue
            selected.append((row, reply))

    lexicon = get_cached_lexicon(lexicon_path)
    rows_out, errors = [], []
    started = time.perf_counter()
    cap_reached = False
    for position_index, (search_row, reply_row) in enumerate(selected):
        if time.perf_counter() - started >= wall_cap:
            cap_reached = True
            break
        key = f"{search_row['seed']}:{search_row['game_index']}:{search_row['turn_index']}"
        try:
            rows_out.append(_evaluate_position(
                search_row,
                reply_row,
                lexicon,
                random.Random(_sample_seed(int(search_row["seed"]), int(search_row["turn_index"]))),
            ))
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            errors.append({"key": key, "error": error})
            if len(errors) <= 3:
                print(f"position {key} failed: {error}", flush=True)
        if (position_index + 1) % 20 == 0:
            print(f"positions {position_index + 1}/{len(selected)} complete={len(rows_out)} errors={len(errors)}", flush=True)

    game_groups: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows_out:
        game_groups[(row["seed"], row["game_index"])].append(row)
    game_dominance = [statistics.mean(item["robustly_dominated"] for item in group) for group in game_groups.values()]
    dominated_fraction = statistics.mean(game_dominance) if game_dominance else None
    actual_corr = _spearman(
        [row["chosen_mean_opponent_best_score"] for row in rows_out],
        [row["actual_reply_score"] for row in rows_out],
    )
    equity_corr = _spearman(
        [row["chosen_static_equity"] for row in rows_out],
        [row["actual_reply_score"] for row in rows_out],
    )
    ci_dom = _cluster_bootstrap(
        rows_out,
        lambda sample: statistics.mean(
            statistics.mean(item["robustly_dominated"] for item in group)
            for group in _group_rows(sample).values()
        ),
        35501,
    )
    ci_corr = _cluster_bootstrap(
        rows_out,
        lambda sample: _spearman(
            [row["chosen_mean_opponent_best_score"] for row in sample],
            [row["actual_reply_score"] for row in sample],
        ),
        35502,
    )
    phase_stats = {}
    for phase in ("61+", "31-60", "15-30", "0-14"):
        group = [row for row in rows_out if row["phase_bin"] == phase]
        phase_stats[phase] = {
            "positions": len(group),
            "mean_chosen_exposure": statistics.mean(row["chosen_mean_opponent_best_score"] for row in group) if group else None,
            "mean_actual_reply_score": statistics.mean(row["actual_reply_score"] for row in group) if group else None,
            "spearman_exposure_vs_reply_score": _spearman(
                [row["chosen_mean_opponent_best_score"] for row in group],
                [row["actual_reply_score"] for row in group],
            ),
        }

    complete = len(selected) == EXPECTED_POSITIONS and len(rows_out) == EXPECTED_POSITIONS and not errors and not cap_reached and all(
        row["root_candidate_count"] == 12
        and row["candidate_count"] in (12, 13)
        and row["world_count"] == WORLDS for row in rows_out
    )
    report = {
        "schema_version": 1,
        "experiment_id": "M-355",
        "purpose": "post-hoc descriptive candidate-board exposure audit; not strength evidence",
        "trace_path": str(trace_path),
        "trace_sha256": _sha(trace_path),
        "script_sha256": _sha(Path(__file__)),
        "expected_seed_block": [min(EXPECTED_SEEDS), max(EXPECTED_SEEDS)],
        "scheduled_search_to_macondo_turns": scheduled,
        "eligible_positions": len(selected),
        "evaluated_positions": len(rows_out),
        "represented_games": len(game_groups),
        "rack_worlds_per_candidate": WORLDS,
        "root_candidates_per_position": 12,
        "comparison_actions_per_position": {
            "min": min((row["candidate_count"] for row in rows_out), default=None),
            "max": max((row["candidate_count"] for row in rows_out), default=None),
        },
        "complete": complete,
        "cap_reached": cap_reached,
        "wall_seconds": time.perf_counter() - started,
        "exclusions": exclusions,
        "errors": errors,
        "robustly_dominated_positions": sum(row["robustly_dominated"] for row in rows_out),
        "robustly_dominated_fraction_game_macro": dominated_fraction,
        "robustly_dominated_fraction_game_bootstrap_ci95": ci_dom,
        "spearman_chosen_exposure_vs_actual_reply_score": actual_corr,
        "spearman_exposure_vs_reply_game_bootstrap_ci95": ci_corr,
        "spearman_static_equity_vs_actual_reply_score": equity_corr,
        "phase_summary": phase_stats,
        "diagnostic_followup_signal": bool(
            complete and dominated_fraction is not None and dominated_fraction >= .10
            and ci_corr is not None and ci_corr[0] > 0
        ),
        "position_rows": rows_out,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def _group_rows(rows: list[dict]) -> dict[tuple[int, int], list[dict]]:
    groups: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row["seed"], row["game_index"])].append(row)
    return groups


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--wall-cap-seconds", type=float, default=7200.0)
    args = parser.parse_args()
    result = run(args.turn_jsonl, args.output_json, args.lexicon, args.wall_cap_seconds)
    print(json.dumps({key: value for key, value in result.items() if key != "position_rows"}, indent=2))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
