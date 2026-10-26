"""EX-031: one-ply margin of champion search versus the heuristic, by bag stage.

The decision rules are locked in this file and in
``AI_Vault/experiments/EX-031_stage_margin_preregistration.md``.
Pilot rows are not an input to ``classify``.
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import HeuristicAgent, SearchAgent
from scrabble_engine.board import PREMIUMS, Board
from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.evaluate import equity, exposure_penalty, leave_value, remaining_letters
from scrabble_engine.game import ENDGAME_DOUBLE, TURN_GUARD, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation, tie_key
from scrabble_engine.rules import IllegalMove

SEED_BASE = 20261431
PILOT_INDICES = (0, 1)
MAIN_INDICES = tuple(range(2, 18))
BOOTSTRAP_SEED = 20261432
BOOTSTRAP_DRAWS = 2000
HELD_OUT_BASE = 20261480
BUDGET_SECONDS = 1200.0
SAFETY = 1.5
MIN_POSITIONS = 30
MIN_GAMES = 8
MIN_STAGE_POSITIONS = 20
MIN_STAGE_GAMES = 8
PRACTICAL_MEAN = 1.0
UNDEFINED_CAP = 0.05
STAGES = ("opening", "early", "middle", "late", "bag_empty")
DIFFERENCE_PAIRS = (
    ("late", "early"),
    ("middle", "early"),
    ("bag_empty", "early"),
    ("opening", "early"),
)
EXPLORATORY_GAP = 2.0


def assign_stage(bag_count: int) -> str:
    """EX-031 bins. Opening is bag >= 81 because a dealt game starts at 86."""
    if bag_count >= 81:
        return "opening"
    if bag_count >= 50:
        return "early"
    if bag_count >= 25:
        return "middle"
    if bag_count >= 1:
        return "late"
    if bag_count == 0:
        return "bag_empty"
    raise ValueError(bag_count)


def paired_margin(search_delta: float, heuristic_delta: float) -> float:
    """Positive when Policy S improved the acting player's spread more than Policy H."""
    return search_delta - heuristic_delta


def champion_defaults_ok() -> bool:
    agent = SearchAgent()
    return (
        agent.candidates == 6
        and agent.trials == 4
        and agent.exact_endgame is True
        and agent.reply_eval == "max_score"
        and agent.rollout_utility == "legacy"
        and agent.rollout_depth == 1
        and agent.pair_trial_samples is False
        and agent.isolated_trial_sampling is False
        and agent.equity_lead_floor is None
        and agent.equity_reply_flip is False
        and agent.decision_trace is False
    )


def interpolated_percentile(sorted_values: list[float], probability: float) -> float:
    if not sorted_values:
        raise ValueError("empty percentile input")
    if len(sorted_values) == 1:
        return sorted_values[0]
    position = (len(sorted_values) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = position - lower
    return sorted_values[lower] * (1.0 - weight) + sorted_values[upper] * weight


def fork_game(game: Game) -> Game:
    """Copy simulator state. Shares the lexicon object. Does not show racks to agents."""
    return Game.from_dict(game.to_dict(), game.lexicon)


def fingerprint(game: Game) -> str:
    payload = {
        "turn": game.turn,
        "scores": list(game.scores),
        "zeros": game.consecutive_zeros,
        "bag": [tile.token() for tile in game.bag],
        "racks": [[tile.token() for tile in rack] for rack in game.racks],
        "board": [
            [None if cell is None else cell.token() for cell in row]
            for row in game.board.grid
        ],
    }
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def empty_tw_count(board: Board) -> int:
    count = 0
    for row in range(15):
        for col in range(15):
            if PREMIUMS[row][col] == "TW" and board.grid[row][col] is None:
                count += 1
    return count


def open_anchor_count(board: Board) -> int:
    if board.tile_count() == 0:
        return 1
    count = 0
    for row in range(15):
        for col in range(15):
            if board.grid[row][col] is not None:
                continue
            for d_row, d_col in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                other_row = row + d_row
                other_col = col + d_col
                if not (0 <= other_row < 15 and 0 <= other_col < 15):
                    continue
                if board.grid[other_row][other_col] is not None:
                    count += 1
                    break
    return count


def move_parts(view, move) -> dict:
    bingo = move.kind == "play" and len(move.placements) == 7
    if move.kind != "play":
        return {"score": 0, "leave": None, "exposure": None, "bingo": False}
    return {
        "score": int(move.score),
        "leave": leave_value(remaining_letters(view.rack, move.placements)),
        "exposure": exposure_penalty(view.board, move.placements),
        "bingo": bingo,
    }


def one_ply_delta(game: Game, move) -> dict:
    """Spread change for the acting player after the move and one heuristic reply."""
    fork = fork_game(game)
    player = fork.turn
    before = fork.scores[player] - fork.scores[1 - player]
    fork.apply(move)
    ended = fork.over
    acting_gain = fork.scores[player] - game.scores[player]
    reply_note = None
    reply_score = None
    if not ended:
        if move.kind == "play" and acting_gain != move.score:
            raise IllegalMove(
                f"applied score {acting_gain} disagrees with move.score {move.score}"
            )
        reply = HeuristicAgent().choose(fork.public_view())
        reply_note = notation(fork.board, reply)
        reply_score = int(reply.score) if reply.kind == "play" else 0
        fork.apply(reply)
    after = fork.scores[player] - fork.scores[1 - player]
    return {
        "delta": after - before,
        "ended_on_root": ended,
        "reply_notation": reply_note,
        "reply_score": reply_score,
        "acting_gain": acting_gain,
    }


def choose_search(view, seed: int, *, decision_trace: bool):
    agent = SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        exact_endgame=True,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=1,
        pair_trial_samples=False,
        isolated_trial_sampling=False,
        equity_lead_floor=None,
        equity_reply_flip=False,
        decision_trace=decision_trace,
    )
    move = agent.choose(view)
    stats = agent.last_stats
    exact_used = bool(stats and stats.simulations == 0 and stats.exact_seconds > 0)
    predicted = None
    utility = None
    reply_std = None
    if agent.last_decision_trace is not None:
        selected = agent.last_decision_trace.candidates[agent.last_decision_trace.selected_index]
        predicted = selected.mean_reply
        utility = selected.mean_utility
        replies = [
            trial.reply_score
            for trial in selected.trials
            if trial.reply_score is not None
        ]
        if len(replies) >= 2:
            mean_reply = sum(replies) / len(replies)
            reply_std = (sum((item - mean_reply) ** 2 for item in replies) / len(replies)) ** 0.5
    info = {
        "exact_used": exact_used,
        "wall_seconds": None if stats is None else stats.wall_seconds,
        "root_gen_seconds": None if stats is None else stats.root_gen_seconds,
        "reply_generations": None if stats is None else stats.opponent_reply_generations,
        "simulations": None if stats is None else stats.simulations,
        "trials": None if stats is None else stats.trials,
        "candidates": None if stats is None else stats.candidates,
        "legal_from_stats": None if stats is None else stats.root_legal_moves,
        "predicted_mean_reply": predicted,
        "predicted_mean_utility": utility,
        "reply_std": reply_std,
        "reply_method": "exact" if exact_used else ("max_score_sample_mean" if predicted is not None else "unavailable"),
    }
    return move, info


def equity_gap(view) -> dict:
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = sorted(
        plays,
        key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
        reverse=True,
    )
    top = equity(view.board, view.rack, ranked[0]) if ranked else None
    second = equity(view.board, view.rack, ranked[1]) if len(ranked) > 1 else None
    gap = None if top is None or second is None else top - second
    bingo = any(len(move.placements) == 7 for move in plays)
    return {
        "legal_plays": len(plays),
        "equity_top": top,
        "equity_second": second,
        "equity_gap": gap,
        "bingo_available": bingo,
    }


def evaluate_position(game: Game, *, game_index: int, game_seed: int, ply: int, search_starts: bool) -> dict:
    """Both policies read one public view. The one-ply fork keeps the hidden rack."""
    view = game.public_view()
    player = view.player
    opponent = 1 - player
    stage = assign_stage(view.bag_count)
    exact_eligible = public_view_exact_eligible(view)
    row = {
        "game_index": game_index,
        "game_seed": game_seed,
        "ply": ply,
        "player": player,
        "search_starts": search_starts,
        "bag_count": view.bag_count,
        "stage": stage,
        "rack_size": len(view.rack),
        "opponent_rack_size": view.opponent_rack_size,
        "score_diff": view.scores[player] - view.scores[opponent],
        "scores": [view.scores[0], view.scores[1]],
        "consecutive_zeros": view.consecutive_zeros,
        "exact_eligible": exact_eligible,
        "empty_tw": empty_tw_count(view.board),
        "open_anchors": open_anchor_count(view.board),
        "fingerprint": fingerprint(game),
        "status": "ok",
        "error": None,
    }
    try:
        gap = equity_gap(view)
        row.update(gap)
        heuristic_move = HeuristicAgent().choose(view)
        search_move, info = choose_search(view, game_seed * 1009 + ply, decision_trace=True)
        h_note = notation(view.board, heuristic_move)
        s_note = notation(view.board, search_move)
        h_parts = move_parts(view, heuristic_move)
        s_parts = move_parts(view, search_move)
        started = time.perf_counter()
        h_delta = one_ply_delta(game, heuristic_move)
        s_delta = one_ply_delta(game, search_move)
        one_ply_seconds = time.perf_counter() - started
        margin = paired_margin(s_delta["delta"], h_delta["delta"])
        row.update(
            {
                "heuristic": h_note,
                "search": s_note,
                "exact_used": info["exact_used"],
                "override": (not info["exact_used"]) and h_note != s_note,
                "exact_disagrees": info["exact_used"] and h_note != s_note,
                "heuristic_score": h_parts["score"],
                "search_score": s_parts["score"],
                "heuristic_leave": h_parts["leave"],
                "search_leave": s_parts["leave"],
                "heuristic_exposure": h_parts["exposure"],
                "search_exposure": s_parts["exposure"],
                "heuristic_bingo": h_parts["bingo"],
                "search_bingo": s_parts["bingo"],
                "search_predicted_mean_reply": info["predicted_mean_reply"],
                "search_predicted_mean_utility": info["predicted_mean_utility"],
                "search_reply_std": info["reply_std"],
                "reply_method_search": info["reply_method"],
                "heuristic_delta": h_delta["delta"],
                "search_delta": s_delta["delta"],
                "margin": margin,
                "heuristic_reply": h_delta["reply_notation"],
                "search_reply": s_delta["reply_notation"],
                "heuristic_reply_score": h_delta["reply_score"],
                "search_reply_score": s_delta["reply_score"],
                "root_gen_seconds": info["root_gen_seconds"],
                "search_wall_seconds": info["wall_seconds"],
                "reply_generations": info["reply_generations"],
                "simulations": info["simulations"],
                "trials": info["trials"],
                "candidates": info["candidates"],
                "one_ply_seconds": one_ply_seconds,
            }
        )
    except (IllegalMove, RuntimeError, ValueError) as exc:
        row["status"] = "invalid"
        row["error"] = f"{type(exc).__name__}: {exc}"
        row["margin"] = None
    return row


def primary_rows(rows: list[dict]) -> list[dict]:
    return [
        row
        for row in rows
        if row.get("status") == "ok" and not row.get("exact_used") and row.get("margin") is not None
    ]


def _by_game(rows: list[dict]) -> dict[int, list[dict]]:
    grouped: dict[int, list[dict]] = {}
    for row in rows:
        grouped.setdefault(int(row["game_index"]), []).append(row)
    return grouped


def mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def cluster_mean_interval(
    rows: list[dict],
    *,
    seed: int = BOOTSTRAP_SEED,
    draws: int = BOOTSTRAP_DRAWS,
    value_key: str = "margin",
) -> dict:
    grouped = _by_game(rows)
    games = sorted(grouped)
    if len(games) < 2 or not rows:
        return {
            "mean": mean([float(row[value_key]) for row in rows]),
            "ci95": None,
            "undefined_fraction": 1.0,
            "draws": draws,
            "seed": seed,
            "games": len(games),
        }
    rng = random.Random(seed)
    samples: list[float] = []
    undefined = 0
    for _ in range(draws):
        picked = rng.choices(games, k=len(games))
        values = [float(row[value_key]) for game in picked for row in grouped[game]]
        if not values:
            undefined += 1
            continue
        samples.append(sum(values) / len(values))
    fraction = undefined / draws
    interval = None
    if samples and fraction <= UNDEFINED_CAP:
        ordered = sorted(samples)
        interval = [
            interpolated_percentile(ordered, 0.025),
            interpolated_percentile(ordered, 0.975),
        ]
    return {
        "mean": mean([float(row[value_key]) for row in rows]),
        "ci95": interval,
        "undefined_fraction": fraction,
        "draws": draws,
        "seed": seed,
        "games": len(games),
        "defined": len(samples),
    }


def difference_interval(rows: list[dict], left: str, right: str, *, seed: int = BOOTSTRAP_SEED) -> dict:
    grouped = _by_game(rows)
    games = sorted(grouped)
    adequate = _stage_adequate(rows, left) and _stage_adequate(rows, right)
    if not adequate or len(games) < 2:
        return {"left": left, "right": right, "adequate": adequate, "mean": None, "ci95": None, "label": "UNDERPOWERED"}
    rng = random.Random(seed)
    samples: list[float] = []
    undefined = 0
    point_left = [float(row["margin"]) for row in rows if row["stage"] == left]
    point_right = [float(row["margin"]) for row in rows if row["stage"] == right]
    point = mean(point_left) - mean(point_right)
    for _ in range(BOOTSTRAP_DRAWS):
        picked = rng.choices(games, k=len(games))
        pooled = [row for game in picked for row in grouped[game]]
        left_values = [float(row["margin"]) for row in pooled if row["stage"] == left]
        right_values = [float(row["margin"]) for row in pooled if row["stage"] == right]
        if not left_values or not right_values:
            undefined += 1
            continue
        samples.append((sum(left_values) / len(left_values)) - (sum(right_values) / len(right_values)))
    fraction = undefined / BOOTSTRAP_DRAWS
    interval = None
    if samples and fraction <= UNDEFINED_CAP:
        ordered = sorted(samples)
        interval = [
            interpolated_percentile(ordered, 0.025),
            interpolated_percentile(ordered, 0.975),
        ]
    return {
        "left": left,
        "right": right,
        "adequate": True,
        "mean": point,
        "ci95": interval,
        "undefined_fraction": fraction,
        "label": _interval_label(point, interval),
    }


def _interval_label(point: float | None, interval: list[float] | None) -> str:
    if point is None or interval is None:
        return "INCONCLUSIVE"
    if interval[0] > 0:
        return "POSITIVE"
    if interval[1] < 0:
        return "NEGATIVE"
    return "INCONCLUSIVE"


def leave_one_out_sensitive(rows: list[dict]) -> dict:
    grouped = _by_game(rows)
    games = sorted(grouped)
    full = mean([float(row["margin"]) for row in rows])
    if full is None or len(games) < 3:
        return {"sensitive": False, "full_mean": full, "loo_min": None, "loo_max": None}
    loo: list[float] = []
    for held in games:
        values = [float(row["margin"]) for game, items in grouped.items() if game != held for row in items]
        if values:
            loo.append(sum(values) / len(values))
    sensitive = any(full * item < 0 for item in loo)
    return {
        "sensitive": sensitive,
        "full_mean": full,
        "loo_min": min(loo) if loo else None,
        "loo_max": max(loo) if loo else None,
    }


def _stage_adequate(rows: list[dict], stage: str) -> bool:
    subset = [row for row in rows if row["stage"] == stage]
    return len(subset) >= MIN_STAGE_POSITIONS and len(_by_game(subset)) >= MIN_STAGE_GAMES


def endpoint_label(rows: list[dict], *, stage: bool, seed: int = BOOTSTRAP_SEED) -> str:
    positions = len(rows)
    games = len(_by_game(rows))
    minimum_positions = MIN_STAGE_POSITIONS if stage else MIN_POSITIONS
    minimum_games = MIN_STAGE_GAMES if stage else MIN_GAMES
    if stage and (positions < minimum_positions or games < minimum_games):
        return "UNDERPOWERED"
    if positions < minimum_positions or games < minimum_games:
        return "INCONCLUSIVE"
    interval = cluster_mean_interval(rows, seed=seed)
    if interval["ci95"] is None or interval["mean"] is None:
        return "INCONCLUSIVE"
    lo, hi = interval["ci95"]
    if lo > 0 and interval["mean"] > 0:
        label = "BENEFIT"
    elif hi < 0 and interval["mean"] < 0:
        label = "HARM"
    else:
        return "INCONCLUSIVE"
    if leave_one_out_sensitive(rows)["sensitive"]:
        return "INCONCLUSIVE"
    return label


def _percentiles(values: list[float]) -> dict:
    if not values:
        return {}
    ordered = sorted(values)
    return {
        "p10": interpolated_percentile(ordered, 0.10),
        "p25": interpolated_percentile(ordered, 0.25),
        "p50": interpolated_percentile(ordered, 0.50),
        "p75": interpolated_percentile(ordered, 0.75),
        "p90": interpolated_percentile(ordered, 0.90),
    }


def _block(rows: list[dict], *, stage: bool, seed: int = BOOTSTRAP_SEED) -> dict:
    values = [float(row["margin"]) for row in rows]
    interval = cluster_mean_interval(rows, seed=seed)
    overrides = [row for row in rows if row.get("override")]
    return {
        "positions": len(rows),
        "games": len(_by_game(rows)),
        "mean": interval["mean"],
        "median": None if not values else interpolated_percentile(sorted(values), 0.50),
        "percentiles": _percentiles(values),
        "ci95": interval["ci95"],
        "undefined_fraction": interval["undefined_fraction"],
        "override_count": len(overrides),
        "override_rate": (len(overrides) / len(rows)) if rows else None,
        "label": endpoint_label(rows, stage=stage, seed=seed),
        "sensitivity": leave_one_out_sensitive(rows),
        "mean_search_wall": mean(
            [float(row["search_wall_seconds"]) for row in rows if row.get("search_wall_seconds") is not None]
        ),
    }


def _exploratory(rows: list[dict]) -> dict:
    def take(predicate) -> dict:
        subset = [row for row in rows if predicate(row)]
        return {
            "positions": len(subset),
            "games": len(_by_game(subset)),
            "mean": mean([float(row["margin"]) for row in subset]),
        }

    return {
        "note": "exploratory; not used by classify",
        "equity_gap_below_2": take(
            lambda row: row.get("equity_gap") is not None and row["equity_gap"] < EXPLORATORY_GAP
        ),
        "equity_gap_at_least_2": take(
            lambda row: row.get("equity_gap") is not None and row["equity_gap"] >= EXPLORATORY_GAP
        ),
        "score_behind": take(lambda row: row.get("score_diff", 0) < 0),
        "score_level_or_ahead": take(lambda row: row.get("score_diff", 0) >= 0),
        "bingo_available": take(lambda row: row.get("bingo_available") is True),
        "bingo_unavailable": take(lambda row: row.get("bingo_available") is False),
        "no_empty_tw": take(lambda row: row.get("empty_tw") == 0),
        "some_empty_tw": take(lambda row: row.get("empty_tw", 0) > 0),
    }


def classify(rows: list[dict], *, bootstrap_seed: int = BOOTSTRAP_SEED) -> dict:
    selected = primary_rows(rows)
    stages = {}
    for stage in STAGES:
        subset = [row for row in selected if row["stage"] == stage]
        stages[stage] = _block(subset, stage=True, seed=bootstrap_seed)
    differences = [
        difference_interval(selected, left, right, seed=bootstrap_seed) for left, right in DIFFERENCE_PAIRS
    ]
    overall = _block(selected, stage=False, seed=bootstrap_seed)
    stage_labels = {stage: block["label"] for stage, block in stages.items()}
    if any(item["label"] in ("POSITIVE", "NEGATIVE") for item in differences):
        pattern = "STAGE_DEPENDENT"
    elif any(label in ("BENEFIT", "HARM") for label in stage_labels.values()):
        pattern = "SINGLE_STAGE_SIGNAL"
    elif sum(1 for label in stage_labels.values() if label in ("BENEFIT", "HARM", "INCONCLUSIVE")) >= 2:
        pattern = "NO_STAGE_EFFECT"
    else:
        pattern = "INCONCLUSIVE"
    if pattern == "STAGE_DEPENDENT":
        result = "STAGE_DEPENDENT"
    elif pattern == "SINGLE_STAGE_SIGNAL":
        result = "SINGLE_STAGE_SIGNAL"
    elif overall["label"] == "BENEFIT":
        result = "OVERALL_ONLY"
    elif overall["label"] == "HARM" and pattern != "STAGE_DEPENDENT":
        result = "HARM"
    elif pattern == "NO_STAGE_EFFECT":
        result = "NO_STAGE_EFFECT"
    else:
        result = "INCONCLUSIVE"
    practical = (
        overall["label"] == "BENEFIT"
        and overall["mean"] is not None
        and overall["mean"] >= PRACTICAL_MEAN
    )
    exact = [row for row in rows if row.get("status") == "ok" and row.get("exact_used")]
    invalid = [row for row in rows if row.get("status") != "ok"]
    return {
        "primary_positions": len(selected),
        "primary_games": len(_by_game(selected)),
        "invalid": len(invalid),
        "exact_diagnostic_positions": len(exact),
        "overall": overall,
        "stages": stages,
        "differences": differences,
        "pattern": pattern,
        "result": result,
        "practical_bar_met": practical,
        "champion_change_authorized": False,
        "exploratory": _exploratory(selected),
        "bootstrap_seed": bootstrap_seed,
        "exact_diagnostic": _block(exact, stage=True, seed=bootstrap_seed) if exact else {"positions": 0, "label": "NONE"},
    }


def projected_main_seconds(pilot_wall: float) -> float:
    return (pilot_wall / len(PILOT_INDICES)) * len(MAIN_INDICES) * SAFETY


def analysis_seed(game_seed: int, ply: int) -> int:
    return game_seed * 1009 + ply


def _trajectory_agents(game_seed: int):
    search = SearchAgent(
        seed=game_seed,
        candidates=6,
        trials=4,
        exact_endgame=True,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=1,
        pair_trial_samples=False,
        isolated_trial_sampling=False,
        decision_trace=False,
    )
    return search, HeuristicAgent()


def play_analyzed_game(lexicon, game_index: int) -> dict:
    game_seed = SEED_BASE + game_index
    search_starts = game_index % 2 == 0
    game = Game.new(lexicon, seed=game_seed, endgame_mode=ENDGAME_DOUBLE)
    search, heuristic = _trajectory_agents(game_seed)
    rows = []
    ply = 0
    while game.end_reason is None and ply < TURN_GUARD:
        view = game.public_view()
        search_to_move = (game.turn == 0) if search_starts else (game.turn == 1)
        if search_to_move:
            applied = search.choose(view)
        else:
            applied = heuristic.choose(view)
        row = evaluate_position(
            game,
            game_index=game_index,
            game_seed=game_seed,
            ply=ply,
            search_starts=search_starts,
        )
        row["applied"] = notation(view.board, applied)
        row["trajectory_seat"] = "search" if search_to_move else "heuristic"
        rows.append(row)
        game.apply(applied)
        ply += 1
    return {
        "game_index": game_index,
        "game_seed": game_seed,
        "search_starts": search_starts,
        "end_reason": game.end_reason,
        "plies": ply,
        "rows": rows,
    }


def replay_fingerprints(lexicon, game_index: int) -> list[str]:
    """Trajectory only. Used to detect hidden-state drift from analysis."""
    game_seed = SEED_BASE + game_index
    search_starts = game_index % 2 == 0
    game = Game.new(lexicon, seed=game_seed, endgame_mode=ENDGAME_DOUBLE)
    search, heuristic = _trajectory_agents(game_seed)
    prints = []
    ply = 0
    while game.end_reason is None and ply < TURN_GUARD:
        prints.append(fingerprint(game))
        view = game.public_view()
        search_to_move = (game.turn == 0) if search_starts else (game.turn == 1)
        move = search.choose(view) if search_to_move else heuristic.choose(view)
        game.apply(move)
        ply += 1
    return prints


def _git() -> dict:
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip())
    return {"rev": rev, "dirty": dirty}


def _write(path: Path, payload: dict) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite {path}")
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def run_phase(phase: str) -> dict:
    if phase not in ("pilot", "main"):
        raise SystemExit(f"unknown phase {phase}")
    if not champion_defaults_ok():
        raise SystemExit("champion defaults changed; refusing to run")
    if os.environ.get("SCRABBLE_NATIVE") != "1":
        raise SystemExit("EX-031 measurement requires SCRABBLE_NATIVE=1")
    experiments = AI_VAULT_ROOT / "experiments"
    pilot_path = experiments / "EX-031_stage_margin_pilot_2026-10-14.json"
    main_path = experiments / "EX-031_stage_margin_main_2026-10-14.json"
    summary_path = experiments / "EX-031_stage_margin_summary_2026-10-14.json"
    indices = PILOT_INDICES if phase == "pilot" else MAIN_INDICES
    out = pilot_path if phase == "pilot" else main_path
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    pilot_wall = 0.0
    if phase == "main":
        if not pilot_path.exists():
            raise SystemExit("pilot artifact missing; refusing main")
        pilot = json.loads(pilot_path.read_text(encoding="utf-8"))
        if pilot.get("disposition") != "PILOT_ONLY":
            raise SystemExit(f"pilot disposition {pilot.get('disposition')}; refusing main")
        pilot_wall = float(pilot["wall_seconds"])
        projected = projected_main_seconds(pilot_wall)
        if projected + pilot_wall > BUDGET_SECONDS:
            payload = {
                "experiment": "EX-031",
                "phase": "main",
                "disposition": "STOPPED_AT_RUNTIME_GATE",
                "result": "STOPPED_AT_RUNTIME_GATE",
                "pilot_wall_seconds": pilot_wall,
                "projected_main_seconds": projected,
                "budget_seconds": BUDGET_SECONDS,
                "champion_change_authorized": False,
                "git": _git(),
            }
            _write(main_path, payload)
            return payload
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    started = time.perf_counter()
    games = []
    stopped = False
    invalid_replay = False
    for game_index in indices:
        if phase == "main" and (pilot_wall + (time.perf_counter() - started)) > BUDGET_SECONDS:
            stopped = True
            break
        games.append(play_analyzed_game(lexicon, game_index))
        check_replay = phase == "pilot" or game_index == MAIN_INDICES[0]
        if check_replay:
            expected = replay_fingerprints(lexicon, game_index)
            actual = [row["fingerprint"] for row in games[-1]["rows"]]
            if expected != actual:
                invalid_replay = True
                break
    wall = time.perf_counter() - started
    rows = [row for game in games for row in game["rows"]]
    if invalid_replay:
        disposition = "INVALID"
        result = "INVALID"
        summary = None
    elif stopped or (phase == "main" and len(games) != len(MAIN_INDICES)):
        disposition = "STOPPED_AT_RUNTIME_GATE"
        result = "STOPPED_AT_RUNTIME_GATE"
        summary = None
    elif phase == "pilot":
        disposition = "PILOT_ONLY"
        result = "PILOT_ONLY"
        summary = None
    else:
        disposition = "COMPLETE"
        summary = classify(rows)
        result = summary["result"]
    payload = {
        "experiment": "EX-031",
        "phase": phase,
        "disposition": disposition,
        "result": result,
        "backend": "native",
        "seed_base": SEED_BASE,
        "indices": list(indices if not stopped and not invalid_replay else [game["game_index"] for game in games]),
        "held_out_base_not_run": HELD_OUT_BASE,
        "budget_seconds": BUDGET_SECONDS,
        "wall_seconds": wall,
        "pilot_wall_seconds": pilot_wall if phase == "main" else wall,
        "projected_main_seconds": projected_main_seconds(wall) if phase == "pilot" else projected_main_seconds(pilot_wall),
        "champion_change_authorized": False,
        "champion_defaults_ok": champion_defaults_ok(),
        "lexicon": "enable1.txt",
        "git": _git(),
        "config": {
            "candidates": 6,
            "trials": 4,
            "rollout_depth": 1,
            "rollout_utility": "legacy",
            "reply_eval": "max_score",
            "exact_endgame": True,
            "pair_trial_samples": False,
            "isolated_trial_sampling": False,
            "decision_trace_analysis_only": True,
            "analysis_seed": "game_seed * 1009 + ply",
        },
        "games": [
            {
                "game_index": game["game_index"],
                "game_seed": game["game_seed"],
                "search_starts": game["search_starts"],
                "end_reason": game["end_reason"],
                "plies": game["plies"],
            }
            for game in games
        ],
        "positions": rows,
        "summary": summary,
    }
    _write(out, payload)
    if phase == "main" and summary is not None:
        _write(summary_path, {"experiment": "EX-031", "summary": summary, "wall_seconds": wall, "git": payload["git"]})
    return payload


def main() -> None:
    phase = sys.argv[1] if len(sys.argv) > 1 else "pilot"
    payload = run_phase(phase)
    print(json.dumps({
        "phase": payload["phase"],
        "disposition": payload["disposition"],
        "result": payload["result"],
        "wall_seconds": payload.get("wall_seconds"),
        "positions": len(payload.get("positions") or []),
        "projected_main_seconds": payload.get("projected_main_seconds"),
    }, indent=2))


if __name__ == "__main__":
    main()
