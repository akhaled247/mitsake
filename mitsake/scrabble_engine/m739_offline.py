"""M739 leak-audited action replay and complete-game cross-fit scorer."""
from __future__ import annotations

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import time
from typing import Any

import numpy as np

from .board import Board
from .evaluate import equity, exposure_penalty, leave_value, remaining_letters
from .lexicon import default_lexicon_path, get_cached_lexicon
from .m739_conditional_reply import (
    DEFAULT_L2, FEATURE_COUNT, action_features, fit_conditional_logit, probabilities,
)
from .moves import generate_plays
from .tiles import Tile

TEMPERATURES = (2, 3, 4, 6, 8)


def board_from_rows(rows: list[str]) -> Board:
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("telemetry board must be 15x15")
    board = Board()
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    return board


def rack_from_tokens(value: str) -> tuple[Tile, ...]:
    return tuple(Tile("?" if char == "?" else char.upper(), char == "?") for char in value)


def placement_id(move: Any) -> frozenset[tuple[int, int, str, bool]]:
    return frozenset((p.row, p.col, p.letter, p.is_blank) for p in move.placements)


def _stable_logp(features: np.ndarray, beta: tuple[float, ...], chosen: int) -> float:
    return math.log(float(probabilities(features, beta)[chosen]))


def _softmax_logp(values: np.ndarray, chosen: int, temperature: int) -> float:
    utilities = values / temperature
    maximum = float(np.max(utilities))
    return float(utilities[chosen] - maximum - math.log(float(np.exp(utilities - maximum).sum())))


def extract_legal_choice_rows(
    turns_path: Path, panel_path: Path, expected_seeds: list[int], expected_games: int,
    actor_profile: str,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    if panel.get("scheduled_games") != expected_games or panel.get("truncated_games", 0) != 0:
        raise AssertionError("panel manifest incomplete or truncated")
    raw = [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[int, list[dict]] = defaultdict(list)
    for row in raw:
        by_game[int(row["game_index"])].append(row)
    if sorted(by_game) != list(range(expected_games)):
        raise AssertionError("game-index coverage mismatch")
    seed_by_game: dict[int, int] = {}
    for game, rows in by_game.items():
        rows.sort(key=lambda row: int(row["turn_index"]))
        if not rows[-1].get("game_over"):
            raise AssertionError(("nonterminal game", game))
        seeds = {int(row["seed"]) for row in rows}
        if len(seeds) != 1:
            raise AssertionError(("mixed game seeds", game, seeds))
        seed_by_game[game] = seeds.pop()
    if [seed_by_game[i] for i in range(expected_games)] != expected_seeds:
        raise AssertionError("seed schedule mismatch")

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    output: list[dict[str, Any]] = []
    excluded = Counter()
    search_rack_leaks = 0
    settlement_rows = 0
    for game_index, rows in by_game.items():
        for row in rows:
            actor = row.get("agent_id")
            if actor not in (actor_profile, "macondo-simming"):
                search_rack_leaks += int("acting_rack_before" in row)
                continue
            if "acting_rack_before" not in row:
                raise AssertionError(("missing actor rack for legal replay", row["seed"], row["turn_index"]))
            player = int(row["player"])
            board, after = board_from_rows(row["board_before"]), board_from_rows(row["board_after"])
            rack = rack_from_tokens(row["acting_rack_before"])
            before_sizes, after_sizes = row["rack_sizes_before"], row["rack_sizes_after"]
            bag_before, bag_after = int(row["bag_count_before"]), int(row["bag_count_after"])
            if (len(rack) != int(before_sizes[player])
                    or board.tile_count() + sum(before_sizes) + bag_before != 100
                    or after.tile_count() + sum(after_sizes) + bag_after != 100):
                raise AssertionError(("tile/rack conservation", row["seed"], row["turn_index"]))
            kind = row.get("move_kind")
            if kind == "exchange":
                excluded["exchange"] += 1
                continue
            if kind != "play":
                excluded[str(kind or "unknown")] += 1
                continue
            added = frozenset(
                (r, c, after.grid[r][c].letter, after.grid[r][c].is_blank)
                for r in range(15) for c in range(15)
                if board.grid[r][c] is None and after.grid[r][c] is not None
            )
            legal = generate_plays(board, rack, lexicon)
            selected = [i for i, move in enumerate(legal) if placement_id(move) == added]
            if len(selected) != 1:
                raise AssertionError(("played action not uniquely legal", row["seed"], row["turn_index"], len(selected)))
            chosen = selected[0]
            move = legal[chosen]
            if int(row["move_score"]) != move.score:
                if not (row.get("game_over") and row.get("end_reason") == "playout"
                        and int(row["move_score"]) >= move.score):
                    raise AssertionError(("move score mismatch", row["seed"], row["turn_index"]))
                settlement_rows += 1
            if row.get("game_over") and row.get("end_reason") == "playout":
                excluded["terminal_playout_settlement"] += 1
                continue
            features = np.asarray([
                action_features(
                    score=candidate.score,
                    leave_value=leave_value(remaining_letters(rack, candidate.placements),
                                            lexicon_name=lexicon.name),
                    exposure_penalty=exposure_penalty(board, candidate.placements),
                    tiles_placed=len(candidate.placements),
                    bag_count=bag_before,
                )
                for candidate in legal
            ], dtype=np.float64)
            static_equities = np.asarray([
                equity(board, rack, candidate, lexicon_name=lexicon.name)
                for candidate in legal
            ], dtype=np.float64)
            if features.shape != (len(legal), FEATURE_COUNT) or not np.isfinite(features).all():
                raise AssertionError("feature matrix shape or finite-value failure")
            if static_equities.shape != (len(legal),) or not np.isfinite(static_equities).all():
                raise AssertionError("static equity vector shape or finite-value failure")
            output.append({
                "game_index": game_index,
                "seed": seed_by_game[game_index],
                "turn_index": int(row["turn_index"]),
                "features": features,
                "equities": static_equities,
                "chosen": chosen,
                "legal_count": len(legal),
            })
    if search_rack_leaks:
        raise AssertionError(f"search-seat rack leak count={search_rack_leaks}")
    return output, {
        "games": expected_games,
        "turn_rows": len(raw),
        "legal_plays_replayed": len(output),
        "excluded_actions": dict(excluded),
        "terminal_playout_score_settlements": settlement_rows,
        "search_rack_leaks": search_rack_leaks,
        "seed_by_game": seed_by_game,
    }


def _game_groups(rows: list[dict], profile: str) -> dict[tuple[str, int], list[dict]]:
    grouped: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for row in rows:
        grouped[(profile, int(row["game_index"]))].append(row)
    return grouped


def crossfit_stage(profile_rows: dict[str, list[dict]]) -> dict[str, Any]:
    """Four-fold complete-game cross-fit; returns heldout game-level effects."""
    groups = {profile: _game_groups(rows, profile) for profile, rows in profile_rows.items()}
    games_by_profile: dict[str, dict[int, list[dict]]] = {
        profile: {game: items for (_, game), items in by_game.items()}
        for profile, by_game in groups.items()
    }
    gains: dict[str, dict[int, float]] = defaultdict(dict)
    treatment_brier: dict[str, dict[int, float]] = defaultdict(dict)
    control_brier: dict[str, dict[int, float]] = defaultdict(dict)
    fold_details = []
    total_fit_seconds = 0.0
    for fold in range(4):
        train_games = {
            profile: {game: items for game, items in games.items() if game % 4 != fold}
            for profile, games in games_by_profile.items()
        }
        test_games = {
            profile: {game: items for game, items in games.items() if game % 4 == fold}
            for profile, games in games_by_profile.items()
        }
        train_matrices, train_choices, train_weights = [], [], []
        training_game_count = sum(map(len, train_games.values()))
        for games in train_games.values():
            for items in games.values():
                per_choice_weight = 1.0 / (training_game_count * len(items))
                for item in items:
                    train_matrices.append(item["features"])
                    train_choices.append(item["chosen"])
                    train_weights.append(per_choice_weight)
        fit_start = time.perf_counter()
        treatment = fit_conditional_logit(train_matrices, train_choices,
                                          sample_weights=train_weights)
        total_fit_seconds += time.perf_counter() - fit_start
        if not treatment.converged:
            raise AssertionError(("conditional model failed to converge", fold))

        temperatures: dict[str, int] = {}
        for profile, games in train_games.items():
            candidates = []
            for temperature in TEMPERATURES:
                per_game = []
                for items in games.values():
                    per_game.append(float(np.mean([
                        _softmax_logp(item["equities"], item["chosen"], temperature)
                        for item in items
                    ])))
                candidates.append((float(np.mean(per_game)), -abs(math.log(temperature / 4.0)), -temperature, temperature))
            temperatures[profile] = max(candidates)[3]

        for profile, games in test_games.items():
            for game, items in games.items():
                choice_gains, t_brier, c_brier = [], [], []
                temperature = temperatures[profile]
                for item in items:
                    matrix, chosen = item["features"], item["chosen"]
                    p_t = treatment.predict(matrix)
                    u = item["equities"] / temperature
                    u -= float(np.max(u))
                    p_c = np.exp(u) / float(np.exp(u).sum())
                    choice_gains.append(math.log(float(p_t[chosen])) - math.log(float(p_c[chosen])))
                    target = np.zeros(len(p_t), dtype=np.float64)
                    target[chosen] = 1.0
                    t_brier.append(float(np.square(p_t - target).sum()))
                    c_brier.append(float(np.square(p_c - target).sum()))
                gains[profile][game] = float(np.mean(choice_gains))
                treatment_brier[profile][game] = float(np.mean(t_brier))
                control_brier[profile][game] = float(np.mean(c_brier))
        fold_details.append({"fold": fold, "selected_temperatures": temperatures,
                             "treatment_coefficients": treatment.coefficients,
                             "treatment_objective": treatment.objective,
                             "training_games": {p: sorted(g) for p, g in train_games.items()},
                             "heldout_games": {p: sorted(g) for p, g in test_games.items()}})

    profile_gain = {p: float(np.mean(list(g.values()))) for p, g in gains.items() if g}
    profile_t_brier = {p: float(np.mean(list(v.values()))) for p, v in treatment_brier.items() if v}
    profile_c_brier = {p: float(np.mean(list(v.values()))) for p, v in control_brier.items() if v}
    pooled = float(np.mean(list(profile_gain.values()))) if profile_gain else math.nan
    rng = np.random.Generator(np.random.PCG64(73920261119))
    bootstrap = np.empty(20_000, dtype=np.float64)
    profile_boot = {p: np.empty(20_000, dtype=np.float64) for p in gains}
    for i in range(len(bootstrap)):
        boot_profile = []
        for profile, game_values in gains.items():
            values = np.asarray(list(game_values.values()), dtype=np.float64)
            sample_mean = float(rng.choice(values, size=len(values), replace=True).mean())
            profile_boot[profile][i] = sample_mean
            boot_profile.append(sample_mean)
        bootstrap[i] = float(np.mean(boot_profile))
    return {
        "equal_profile_mean_gain_nats_per_play": pooled,
        "equal_profile_95_ci": [float(x) for x in np.quantile(bootstrap, [0.025, 0.975])],
        "profile_mean_gain": profile_gain,
        "profile_95_ci": {p: [float(x) for x in np.quantile(v, [0.025, 0.975])]
                          for p, v in profile_boot.items()},
        "profile_treatment_brier": profile_t_brier,
        "profile_control_brier": profile_c_brier,
        "profile_brier_delta_treatment_minus_control": {
            p: profile_t_brier[p] - profile_c_brier[p] for p in profile_t_brier
        },
        "complete_game_gain_means": {p: {str(k): v for k, v in sorted(g.items())} for p, g in gains.items()},
        "eligible_games": {p: len(g) for p, g in gains.items()},
        "eligible_plays": {p: sum(len(games[k]) for k in gains[p]) for p, games in games_by_profile.items()},
        "fold_details": fold_details,
        "fit_runtime_seconds": total_fit_seconds,
        "folds_are_game_disjoint": all(
            not (set(f["training_games"][p]) & set(f["heldout_games"][p]))
            for f in fold_details for p in f["training_games"]
        ),
    }
