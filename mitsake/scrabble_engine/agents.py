"""Diagnostic agents. None of them reads the opponent's exact rack."""

from __future__ import annotations

import hashlib
import logging
import math
import os
import random
import time
from collections import Counter
from concurrent.futures import TimeoutError as FuturesTimeoutError

from .decision_trace import (
    CandidateRecord,
    DecisionTrace,
    TrialRecord,
    canonical_multiset,
    champion_selected_index,
    component_delta,
    ranks_from_means,
    sample_identifier,
)
from .evaluate import equity, exposure_penalty, leave_value, remaining_letters, tie_key, tile_leave
from . import move_gen_context
from .rules import IllegalMove
from .search_sampling import (
    decision_sampling_seed,
    independent_candidate_trial_rack,
    mix_seed,
    multiset_legal_sample,
    paired_trial_racks,
    sample_opponent_rack,
    stable_candidate_id,
)
from .search_stats import SearchStats
from .game_time_bank import GameTimeBank
from .opponent_belief import (
    RackPosterior,
    phase_conditioned_action_temperature,
    update_draw_conditioned_rack_posterior,
    update_persistent_rack_posterior,
    update_rack_posterior,
    update_resample_move_rack_posterior,
)
from .endgame import (
    EXACT_ENDGAME_TILE_THRESHOLD,
    game_from_public_view,
    public_view_exact_eligible,
    solve_exact,
)

# NWL23 formal ladder vs static Macondo bots (EX-122): keep equity rank-1 among root candidates.
NWL23_EQUITY_STATIC_LEAD_FLOOR = 1e9
BINGO_ACCESS_WORLDS = 4
BINGO_ACCESS_DRAWS_PER_WORLD = 8
BINGO_ACCESS_VALUE = 50.0
MLMC_LEVEL1_WORLDS = 8
MLMC_LEVEL2_WORLDS = 2
G01_OPENING_MAX_BOARD_TILES = 7
from .game import PublicView
from .moves import (
    Move,
    generate_exchanges,
    generate_plays,
    generate_plays_best,
    generate_plays_max_score,
    notation,
    pass_move,
)
from .tiles import EXCHANGE_MIN_BAG, LETTER_VALUES, RACK_SIZE, Tile

logger = logging.getLogger(__name__)


def rust_engine_enabled() -> bool:
    return os.environ.get("SCRABBLE_ENGINE", "rust").strip().lower() == "rust"


def adaptive_late_rollout_depth(
    tiles_unseen: int, enabled: bool, late_depth: int = 4
) -> int:
    """Use the configured continuation in Macondo's 2-7 tile pre-endgame band."""
    if late_depth not in (4, 6):
        raise ValueError("adaptive late depth must be four or six")
    return late_depth if enabled and 9 <= int(tiles_unseen) <= 14 else 2


def _immediate_winning_rackout(view: PublicView, plays: list[Move]) -> Move | None:
    if (
        view.endgame_mode != "wespa_double"
        or view.bag_count != 0
        or view.opponent_rack_size <= 0
        or sum(view.unseen.values()) != view.opponent_rack_size
        or not view.rack
    ):
        return None
    opponent_face = sum(LETTER_VALUES.get(letter, 0) * count for letter, count in view.unseen.items())
    current_spread = view.scores[view.player] - view.scores[1 - view.player]
    best: Move | None = None
    for move in plays:
        if (
            move.kind == "play"
            and len(move.placements) == len(view.rack)
            and current_spread + move.score + 2 * opponent_face > 0
            and (best is None or move.score > best.score)
        ):
            best = move
    return best


class RandomAgent:
    """`plays`: uniform over legal plays, else exchanges, else pass.

    `uniform`: uniform over plays, every exchange multiset, and pass together.
    """

    def __init__(self, seed: int = 0, mode: str = "plays") -> None:
        if mode not in ("plays", "uniform"):
            raise ValueError(mode)
        self.rng = random.Random(seed)
        self.mode = mode

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if self.mode == "uniform":
            options: list[Move] = list(plays)
            options.extend(exchanges)
            options.append(pass_move())
            return options[self.rng.randrange(len(options))]
        if plays:
            return plays[self.rng.randrange(len(plays))]
        if exchanges:
            return exchanges[self.rng.randrange(len(exchanges))]
        return pass_move()


class GreedyAgent:
    """Maximum immediate score. Ties break toward the higher leave value."""

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        return max(
            plays,
            key=lambda move: (
                move.score,
                leave_value(
                    remaining_letters(view.rack, move.placements),
                    lexicon_name=view.lexicon.name,
                ),
                tie_key(move),
            ),
        )


def _rank_search_candidates(
    plays: list[Move],
    view: PublicView,
    *,
    candidates: int,
    candidate_pool: str,
) -> list[Move]:
    lex = view.lexicon.name

    def equity_key(move: Move) -> tuple[float, int, tuple]:
        return (
            equity(view.board, view.rack, move, lexicon_name=lex),
            move.score,
            tie_key(move),
        )

    if candidate_pool == "equity":
        return sorted(plays, key=equity_key, reverse=True)[:candidates]
    if candidate_pool in ("equity_score_union", "equity_score_union_capfill"):
        by_equity = sorted(plays, key=equity_key, reverse=True)[:candidates]
        by_score = sorted(plays, key=lambda move: (move.score, tie_key(move)), reverse=True)[:candidates]
        seen: set[int] = set()
        merged: list[Move] = []
        for move in by_equity + by_score:
            cid = stable_candidate_id(move)
            if cid in seen:
                continue
            seen.add(cid)
            merged.append(move)
        return sorted(merged, key=equity_key, reverse=True)
    if candidate_pool == "pareto_score_leave_exposure":
        unique_plays: list[Move] = []
        input_seen: set[int] = set()
        for move in plays:
            cid = stable_candidate_id(move)
            if cid not in input_seen:
                input_seen.add(cid)
                unique_plays.append(move)
        plays = unique_plays
        by_equity = sorted(plays, key=equity_key, reverse=True)[:candidates]
        by_score = sorted(plays, key=lambda move: (move.score, tie_key(move)), reverse=True)[:candidates]
        control_seen: set[int] = set()
        control: list[Move] = []
        for move in by_equity + by_score:
            cid = stable_candidate_id(move)
            if cid not in control_seen:
                control_seen.add(cid)
                control.append(move)
        target = len(control)
        if target == 0:
            return []

        metrics: list[tuple[int, float, float]] = []
        for move in plays:
            leave = leave_value(remaining_letters(view.rack, move.placements), lexicon_name=lex)
            exposure = exposure_penalty(view.board, move.placements) / 3.0
            if not math.isfinite(leave) or not math.isfinite(exposure):
                raise ValueError("M744 move attributes must be finite")
            metrics.append((move.score, leave, exposure))

        def dominates(a: tuple[int, float, float], b: tuple[int, float, float]) -> bool:
            return (
                a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2]
                and (a[0] > b[0] or a[1] > b[1] or a[2] < b[2])
            )

        # Peel nondominated fronts directly from the remaining points. This
        # matches the full dominance-graph front peel without materializing
        # its O(n^2) edge list, and stops once enough support is selected.
        remaining = list(range(len(plays)))
        selected: list[int] = []
        while remaining and len(selected) < target:
            front: list[int] = []
            for index in remaining:
                candidate = metrics[index]
                if any(dominates(metrics[chosen], candidate) for chosen in front):
                    continue
                front = [
                    chosen
                    for chosen in front
                    if not dominates(candidate, metrics[chosen])
                ]
                front.append(index)
            front.sort(key=lambda i: equity_key(plays[i]), reverse=True)
            needed = target - len(selected)
            selected.extend(front[:needed])
            if len(selected) == target:
                break
            front_set = set(front)
            remaining = [index for index in remaining if index not in front_set]
        return [plays[index] for index in selected]
    if candidate_pool in (
        "equity4_score4_fill8",
        "equity4_score8",
        "equity4_score8_budget96",
        "equity4_score8_capfill",
        "equity4_score8_fill12",
    ):
        score_width = 4 if candidate_pool == "equity4_score4_fill8" else 8
        by_equity = sorted(plays, key=equity_key, reverse=True)[:4]
        by_score = sorted(plays, key=lambda move: (move.score, tie_key(move)), reverse=True)[:score_width]
        seen: set[int] = set()
        merged: list[Move] = []
        for move in by_equity + by_score:
            cid = stable_candidate_id(move)
            if cid in seen:
                continue
            seen.add(cid)
            merged.append(move)
        target_width = 8 if candidate_pool == "equity4_score4_fill8" else 12
        if candidate_pool in ("equity4_score8_fill12", "equity4_score4_fill8") and len(merged) < min(target_width, len(plays)):
            for move in sorted(plays, key=equity_key, reverse=True):
                cid = stable_candidate_id(move)
                if cid in seen:
                    continue
                seen.add(cid)
                merged.append(move)
                if len(merged) >= min(target_width, len(plays)):
                    break
        return sorted(merged, key=equity_key, reverse=True)
    if candidate_pool == "strategic_action_abstraction":
        discovery_cap = min(4 * candidates, len(plays))
        by_equity = sorted(plays, key=equity_key, reverse=True)[:discovery_cap]
        by_score = sorted(plays, key=lambda move: (move.score, tie_key(move)), reverse=True)[:discovery_cap]
        seen: set[tuple] = set()
        pool: list[Move] = []
        for move in by_equity + by_score:
            identity = move.placement_key()
            if identity not in seen:
                seen.add(identity)
                pool.append(move)
        pool.sort(key=equity_key, reverse=True)
        target = min(2 * candidates, len(pool))
        if len(pool) <= target:
            return pool

        features = [
            _strategic_action_features(view, move, lexicon_name=lex)
            for move in pool
        ]
        selected = [0]  # Preserve the top-equity action.
        top_score = max(
            range(len(pool)), key=lambda i: (pool[i].score, tie_key(pool[i]))
        )
        if top_score != selected[0]:
            selected.append(top_score)
        while len(selected) < target:
            best_index = None
            best_distance = -1.0
            for index in range(len(pool)):
                if index in selected:
                    continue
                min_distance = min(
                    sum((left - right) ** 2 for left, right in zip(features[index], features[chosen]))
                    for chosen in selected
                )
                # Pool order is equity rank, then stable placement order.
                if min_distance > best_distance:
                    best_index = index
                    best_distance = min_distance
            if best_index is None:
                break
            selected.append(best_index)
        return [pool[index] for index in sorted(selected)]
    raise ValueError(candidate_pool)


def _candidate_adaptive_trials(candidate_pool: str, candidates: int, trials: int, root_count: int) -> int:
    """Preserve a 12x8 requested root-trial budget for the bounded E4+S8 pool."""
    if candidate_pool != "equity4_score8_budget96" or root_count <= 0:
        return trials
    target = max(0, candidates) * max(0, trials)
    return max(1, (target + root_count - 1) // root_count)


def _strategic_action_features(
    view: PublicView, move: Move, *, lexicon_name: str
) -> tuple[float, ...]:
    leave = remaining_letters(view.rack, move.placements)
    counts = Counter(leave)
    values = [
        move.score / 20.0,
        equity(view.board, view.rack, move, lexicon_name=lexicon_name) / 20.0,
        len(move.placements) / 3.5,
        len(move.main_word) / 7.0,
        1.0 if move.direction == "H" else 0.0,
        move.row / 7.0,
        move.col / 7.0,
    ]
    values.extend(counts.get(chr(ord("A") + index), 0) / 2.0 for index in range(26))
    values.append(counts.get("?", 0) / 2.0)
    return tuple(values)


class HeuristicAgent:
    """Score plus placeholder leave value, minus a penalty for opening a triple-word square."""

    def choose(self, view: PublicView) -> Move:
        if rust_engine_enabled():
            from .native_bridge import native_heuristic_choose

            move = native_heuristic_choose(view)
            if move is not None:
                return move
            return _fallback_exchange(view)
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        return max(
            plays,
            key=lambda move: (
                equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
                move.score,
                tie_key(move),
            ),
        )


class SearchAgent:
    """Two-ply sample: opponent rack drawn from the unseen multiset, then a reply policy.

    The true opponent rack is not an input. Trials that share an unseen multiset and a
    seed see the same samples, whether those tiles sit in the bag or on the hidden rack.

    ``reply_eval="max_score"`` uses incremental max immediate score (greedy reply).
    With ``rollout_utility="legacy"`` (default), trial value is
    ``our_score - reply_score + leave``. With ``rollout_utility="equity_minus_reply_score"``,
    trial value is ``equity(our_move) - reply_score`` (exposure included on our move).
    With ``rollout_utility="root_playout_spread"``, a root play that empties the rack
    while the bag is empty and the sampled tiles are the whole opponent rack is scored
    ``move.score + 2 * opponent face value`` and does not charge a reply. Every other
    trial stays on the legacy expression.
    With ``rollout_utility="legacy_minus_opponent_leave"`` (opt-in M1446), trial value is
    ``our_score - reply_score + our_leave - opponent_leave`` where the opponent leave is
    the KLV/leave value remaining after their max-score reply (or their full sampled rack
    if they have no legal play).
    ``reply_eval="max_equity"`` picks the opponent's best ``equity`` play and scores
    ``equity(our_move) - equity(reply)`` (``rollout_utility`` ignored).

    ``rollout_depth=2`` is opt-in (EX-017). It keeps the legacy depth-1 formula as
    the default and, when the per-decision cap allows, scores
    ``move.score - reply_score + counter_score + leave_2``.
    """

    def __init__(
        self,
        seed: int = 0,
        candidates: int = 6,
        trials: int = 4,
        *,
        exact_endgame: bool = True,
        exact_endgame_tile_threshold: int = EXACT_ENDGAME_TILE_THRESHOLD,
        exact_endgame_anytime_tiles: int = 0,
        exact_endgame_anytime_win_certificate_ms: int = 0,
        exact_endgame_keep_completed_action: bool = False,
        exact_endgame_root_order: int = 0,
        opponent_rack_model: str = "uniform",
        reply_eval: str = "max_score",
        rollout_utility: str = "legacy",
        pair_trial_samples: bool = False,
        isolated_trial_sampling: bool = False,
        rollout_depth: int = 1,
        rollout_depth_ms_cap: float = 2500.0,
        adaptive_early_game_depth4: bool = False,
        adaptive_late_game_depth: bool = False,
        adaptive_late_game_depth_plies: int = 4,
        equity_lead_floor: float | None = None,
        equity_reply_flip: bool = False,
        equity_reply_scope: str = "all",
        decision_trace: bool = False,
        reject_score_sacrifice_override: bool = True,
        skip_sole_feasible_guard: bool = False,
        candidate_pool: str = "equity",
        depth2_equity_gap_max: float | None = None,
        match_margin_weight: float | None = None,
        depth2_trial_rebalance_top_k: int = 0,
        leave_weighted_rack_sample: float = 0.0,
        depth2_pv_candidate_first: bool = False,
        depth2_inner_eval: str = "score",
        depth2_sequential_halving: bool = False,
        depth2_peg1_worlds: bool = False,
        depth2_peg1_preendgame: bool = False,
        depth2_peg1_iterative_tt: bool = False,
        depth2_peg1_shared_tt: bool = False,
        depth2_peg1_group_duplicate_draws: bool = False,
        depth2_peg1_round_robin_worlds: bool = False,
        depth2_peg1_lmr: bool = False,
        depth2_peg1_aspiration: bool = False,
        depth2_peg1_pvs: bool = False,
        depth2_stop99: bool = False,
        depth2_reply_topk: int = 0,
        depth2_reply_tau: float = 10.0,
        depth2_reply_score_uniform: bool = False,
        consider_exchanges: bool = False,
        depth2_pure_trials: bool = False,
        depth2_objective: str = "spread",
        depth2_transition: str = "legacy",
        depth2_rack_sampling: str = "uniform",
        search_clock_policy: str = "flat",
        search_depth2_allocator: str = "uniform",
        bingo_quiescence_extension: bool = False,
        bingo_threat_extension: bool = False,
        lead_flip_extension: bool = False,
        incremental_cross_masks: bool = False,
        search_depth2_rave_rack_leave: bool = False,
        search_parallel_rollouts: bool = False,
        search_parallel_root_policy: str = "legacy_fixed",
        search_parallel_root_movegen: bool = False,
        search_rack_point_control_variate: bool = False,
        search_antithetic_rack_pairs: bool = False,
        search_native_partial_opponent_rack: bool = False,
        search_complete_game_rollouts: bool = False,
        search_depth2_mccfr_rack_response: bool = False,
        search_depth2_ismcts_rack_response: bool = False,
        search_depth2_movegen_context_cache: bool = False,
        search_depth2_parallel_inner_movegen: bool = False,
        search_depth2_symmetric_root_support: bool = False,
        search_gumbel_root_policy_improvement: bool = False,
        search_cooperative_movegen_deadline: bool = False,
        search_decision_deadline_reserve_ms: float = 0.0,
        total_decision_deadline_ms: float | None = None,
        bagless_horizon_endgame: bool = False,
        bagless_horizon_workers: int = 1,
        bagless_horizon_conservation: bool = False,
        bagless_horizon_conservation_fast_scan: bool = False,
        search_cached_equity_rank_keys: bool = True,
        pair_trial_extra_roots: int = 0,
        endgame_aware_eval: bool = False,
        pre_endgame_aware_eval: bool = False,
        immediate_rackout_override: bool = False,
        terminal_rollout_eval: bool = False,
        terminal_rollout_max_bag: int = 6,
        terminal_rollout_worlds: int = 14,
        terminal_rollout_deadline_ms: float = 1700.0,
        terminal_rollout_guard: bool = False,
        terminal_rollout_bagless_min_tiles: int = 7,
        terminal_rollout_bagless_max_tiles: int = 14,
        terminal_rollout_bagless_candidates: int = 24,
        terminal_rollout_bagless_opponent_replies: int = 1,
        terminal_rollout_bagless_opponent_reply_aggregate: str = "min",
        bagless_wdl_certification: bool = False,
        bagless_wdl_certification_min_tiles: int = 7,
        bagless_wdl_certification_max_tiles: int = 10,
        bagless_wdl_certification_margin_limit: int = 30,
        bagless_wdl_certification_candidate_budget_ms: float = 3000.0,
        exact_small_bag_enumeration_max: int = 0,
        early_rack_board_trajectory_residual: bool = False,
        early_rack_board_min_bag: int = 20,
        early_rack_board_worlds: int = 4,
        early_rack_board_same_rack_correction: bool = False,
        early_rack_board_correction_shrink: float = 0.25,
        learned_score_sacrifice_guard: bool = False,
        reply_counter_exposure: bool = False,
        bingo_access_residual: bool = False,
        mlmc_turn_pair: bool = False,
        a101_paired_advantage: bool = False,
        a102_direct_match_equity: bool = False,
        a104_td_afterstate: bool = False,
        a105_sparse_pairs: bool = False,
        a106_future_points: bool = False,
        a107_policy_distill: bool = False,
        a133_edge_migration: bool = False,
        a141_bingo_cost: bool = False,
        value104_option_value: bool = False,
        recovery111_price: bool = False,
        value109_event_hazards: bool = False,
        recovery112_dupclear: bool = False,
        g01_same_score_geometry: bool = False,
        a103_quantile_forecast: bool = False,
    ) -> None:
        if candidates < 1:
            raise ValueError("candidates must be at least 1")
        if isinstance(pair_trial_extra_roots, bool) or not isinstance(pair_trial_extra_roots, int):
            raise ValueError("pair_trial_extra_roots must be a nonnegative integer")
        if pair_trial_extra_roots < 0 or pair_trial_extra_roots > candidates:
            raise ValueError("pair_trial_extra_roots must not exceed candidate count")
        if pair_trial_extra_roots and (
            not pair_trial_samples or rollout_depth != 1 or not rust_engine_enabled() or trials < 1
        ):
            raise ValueError(
                "pair_trial_extra_roots requires Rust, paired sampling, depth 1, and base trials"
            )
        if reply_eval not in ("max_score", "max_equity", "level5_mix", "equity_softmax_all", "equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream", "minimax_regret"):
            raise ValueError(reply_eval)
        if not 0 <= exact_endgame_tile_threshold <= 14:
            raise ValueError(exact_endgame_tile_threshold)
        if isinstance(exact_endgame_anytime_tiles, bool) or not isinstance(exact_endgame_anytime_tiles, int):
            raise ValueError("exact_endgame_anytime_tiles must be an integer")
        if not 0 <= exact_endgame_anytime_tiles <= 14:
            raise ValueError(exact_endgame_anytime_tiles)
        if exact_endgame_anytime_tiles > 0 and (not exact_endgame or not rust_engine_enabled()):
            raise ValueError(
                "exact_endgame_anytime_tiles requires exact_endgame and the Rust search backend"
            )
        if isinstance(exact_endgame_anytime_win_certificate_ms, bool) or not isinstance(
            exact_endgame_anytime_win_certificate_ms, int
        ):
            raise ValueError("exact_endgame_anytime_win_certificate_ms must be an integer")
        if not 0 <= exact_endgame_anytime_win_certificate_ms <= 10_000:
            raise ValueError(exact_endgame_anytime_win_certificate_ms)
        if exact_endgame_anytime_win_certificate_ms > 0 and (
            exact_endgame_anytime_tiles <= 0 or not exact_endgame or not rust_engine_enabled()
        ):
            raise ValueError(
                "exact_endgame_anytime_win_certificate_ms requires "
                "exact_endgame_anytime_tiles > 0, exact_endgame, and the Rust search backend"
            )
        if exact_endgame_root_order not in (0, 13):
            raise ValueError("exact_endgame_root_order must be 0 or 13")
        if candidate_pool not in (
            "equity", "equity_score_union", "equity4_score8", "equity4_score8_budget96",
            "equity4_score8_capfill", "equity_score_union_capfill",
            "equity4_score8_fill12",
            "equity4_score4_fill8",
            "strategic_action_abstraction", "pareto_score_leave_exposure"
        ):
            raise ValueError(candidate_pool)
        if rollout_utility not in (
            "legacy", "equity_minus_reply_score", "root_playout_spread",
            "legacy_minus_opponent_leave", "max_equity_reply_legacy",
        ):
            raise ValueError(rollout_utility)
        if rollout_utility == "max_equity_reply_legacy" and (
            not rust_engine_enabled()
            or reply_eval != "max_equity"
            or rollout_depth != 1
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or search_clock_policy != "flat"
            or exact_small_bag_enumeration_max > 0
        ):
            raise ValueError(
                "max_equity_reply_legacy requires the Rust depth-1 "
                "max_equity reply court with legacy utility and no "
                "late-game simulation overrides"
            )
        if rollout_depth not in (1, 2, 4, 6):
            raise ValueError(rollout_depth)
        if rollout_depth == 6 and (
            not rust_engine_enabled()
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or depth2_inner_eval not in ("score", "static_equity")
            or pair_trial_samples
            or isolated_trial_sampling
            or adaptive_early_game_depth4
            or adaptive_late_game_depth
        ):
            raise ValueError(
                "rollout_depth=6 requires the serial Rust max_score legacy rollout "
                "with uniform opponent rack inference and depth2_inner_eval "
                "score or static_equity"
            )
        if adaptive_early_game_depth4 and (
            rollout_depth != 1
            or not rust_engine_enabled()
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or exact_endgame_tile_threshold != 6
            or search_depth2_allocator != "uniform"
            or pair_trial_samples
            or isolated_trial_sampling
            or search_parallel_rollouts
            or adaptive_late_game_depth
        ):
            raise ValueError("adaptive_early_game_depth4 requires the default Rust depth-1 search path")
        if adaptive_late_game_depth_plies not in (4, 6):
            raise ValueError("adaptive_late_game_depth_plies must be four or six")
        if adaptive_late_game_depth and (
            rollout_depth != 2
            or not rust_engine_enabled()
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or search_depth2_allocator != "uniform"
            or search_clock_policy != "flat"
            or pair_trial_samples
            or isolated_trial_sampling
            or exact_endgame_tile_threshold != 6
        ):
            raise ValueError("adaptive late-game depth requires the opt-in uniform Rust depth-2 court")
        if opponent_rack_model not in (
            "uniform", "observed_play_posterior", "counterfactual_choice_filter",
            "persistent_observed_play_smc", "resample_move_observed_play",
            "draw_conditioned_observed_play", "observed_play_softmax_posterior",
            "observed_play_softmax_budgeted_posterior",
            "observed_play_softmax_budgeted_chunk4_posterior",
            "observed_play_softmax_native_budgeted_posterior",
            "observed_play_softmax_gaddag_posterior",
            "observed_play_softmax_adaptive_gaddag_posterior",
            "observed_play_softmax_phase_budgeted_posterior",
        ):
            raise ValueError(opponent_rack_model)
        if opponent_rack_model != "uniform" and rollout_depth != 2:
            raise ValueError("observed-play rack models require rollout_depth=2")
        if rollout_depth == 2 and (
            reply_eval not in ("max_score", "level5_mix", "equity_softmax_all", "equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream", "minimax_regret") or rollout_utility != "legacy"
        ):
            raise ValueError(
                "depth-2 rollout requires legacy utility and a supported depth-2 reply policy"
            )
        if reply_eval == "minimax_regret" and rollout_depth != 2:
            raise ValueError("minimax_regret requires rollout_depth=2")
        if equity_lead_floor is not None and rollout_depth != 1:
            raise ValueError("equity_lead_floor requires rollout_depth=1")
        if equity_reply_scope not in ("all", "narrow"):
            raise ValueError(equity_reply_scope)
        if equity_reply_flip and (rollout_depth != 1 or rollout_utility != "legacy"):
            raise ValueError("equity_reply_flip requires rollout_depth=1 and legacy utility")
        if not math.isfinite(rollout_depth_ms_cap) or rollout_depth_ms_cap < 0:
            raise ValueError("rollout_depth_ms_cap must be finite and nonnegative")
        if not 1 <= int(bagless_horizon_workers) <= 4:
            raise ValueError("bagless_horizon_workers must be between 1 and 4")
        if bagless_horizon_workers > 1 and not bagless_horizon_endgame:
            raise ValueError("bagless_horizon_workers requires bagless_horizon_endgame")
        if bagless_horizon_conservation and (
            not bagless_horizon_endgame or candidates != 24 or bagless_horizon_workers != 1
        ):
            raise ValueError(
                "bagless_horizon_conservation requires bagless horizon, 24 candidates, and one worker"
            )
        if bagless_horizon_conservation_fast_scan and not bagless_horizon_conservation:
            raise ValueError(
                "bagless_horizon_conservation_fast_scan requires bagless_horizon_conservation"
            )
        legacy_horizon_court = (
            rust_engine_enabled()
            and exact_endgame
            and exact_endgame_tile_threshold == EXACT_ENDGAME_TILE_THRESHOLD
            and rollout_depth == 2
            and candidates in (12, 24)
            and candidate_pool == "equity_score_union"
            and rollout_depth_ms_cap == 6000.0
            and total_decision_deadline_ms is None
        )
        champion_horizon_court = (
            rust_engine_enabled()
            and exact_endgame
            and exact_endgame_tile_threshold == EXACT_ENDGAME_TILE_THRESHOLD
            and rollout_depth == 1
            and candidates == 6
            and trials == 4
            and candidate_pool == "equity"
            and rollout_depth_ms_cap == 2500.0
            and total_decision_deadline_ms == 2000.0
            and search_decision_deadline_reserve_ms == 20.0
            and reply_eval == "max_score"
            and rollout_utility == "legacy"
            and opponent_rack_model == "uniform"
            and not pair_trial_samples
            and not isolated_trial_sampling
            and exact_endgame_root_order == 0
            and not exact_endgame_keep_completed_action
            and not equity_reply_flip
            and equity_lead_floor is None
            and not consider_exchanges
            and not search_parallel_rollouts
            and not search_complete_game_rollouts
            and not search_depth2_mccfr_rack_response
            and not search_depth2_ismcts_rack_response
            and not adaptive_early_game_depth4
            and not adaptive_late_game_depth
            and not search_gumbel_root_policy_improvement
            and not search_depth2_symmetric_root_support
            and search_clock_policy == "flat"
            and search_depth2_allocator == "uniform"
        )
        if bagless_horizon_endgame and not (legacy_horizon_court or champion_horizon_court):
            raise ValueError(
                "bagless_horizon_endgame requires Rust, exact threshold 6, and either "
                "the 12- or 24-candidate equity-score-union depth-2 6000 ms court or "
                "the champion 6x4 equity depth-1 2000 ms court (20 ms reserve)"
            )
        if total_decision_deadline_ms is not None and (
            not math.isfinite(total_decision_deadline_ms)
            or total_decision_deadline_ms <= 0.0 or rollout_depth not in (1, 2, 4, 6)
        ):
            raise ValueError(
                "total_decision_deadline_ms requires a positive deadline and "
                "rollout_depth 1, 2, 4, or 6"
            )
        if not math.isfinite(search_decision_deadline_reserve_ms) or search_decision_deadline_reserve_ms < 0.0:
            raise ValueError("search_decision_deadline_reserve_ms must be nonnegative")
        if search_decision_deadline_reserve_ms > 0.0 and (
            total_decision_deadline_ms is None
            or search_decision_deadline_reserve_ms >= total_decision_deadline_ms
        ):
            raise ValueError("a positive decision reserve must be smaller than a configured total deadline")
        if search_depth2_mccfr_rack_response and (
            rollout_depth != 2 or candidates != 12 or rollout_depth_ms_cap != 6000.0
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or search_depth2_allocator not in ("uniform", "parallel_paired_sequential_halving")
            or (search_depth2_allocator == "parallel_paired_sequential_halving" and trials != 8)
            or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0
            or opponent_rack_model != "uniform" or search_complete_game_rollouts
            or search_parallel_rollouts or search_antithetic_rack_pairs
            or search_depth2_rave_rack_leave or bingo_quiescence_extension
            or incremental_cross_masks or depth2_equity_gap_max is not None
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0.0
            or search_clock_policy != "flat" or depth2_pv_candidate_first
            or depth2_rack_sampling != "uniform" or match_margin_weight is not None
        ):
            raise ValueError("search_depth2_mccfr_rack_response requires the registered EX-241 court")
        if search_depth2_ismcts_rack_response and (
            search_depth2_mccfr_rack_response or rollout_depth != 2 or candidates != 12 or trials != 64
            or rollout_depth_ms_cap != 6000.0 or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score" or depth2_objective != "spread"
            or depth2_transition != "legacy" or search_depth2_allocator != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_reply_score_uniform or depth2_reply_tau != 10.0
            or opponent_rack_model != "uniform" or search_complete_game_rollouts
            or search_parallel_rollouts or search_antithetic_rack_pairs
            or search_depth2_rave_rack_leave or bingo_quiescence_extension
            or incremental_cross_masks or depth2_equity_gap_max is not None
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0.0
            or search_clock_policy != "flat" or depth2_pv_candidate_first
            or depth2_rack_sampling != "uniform" or match_margin_weight is not None
        ):
            raise ValueError("search_depth2_ismcts_rack_response requires the registered EX-242 court")
        if search_depth2_movegen_context_cache and (rollout_depth != 2 or search_parallel_rollouts):
            raise ValueError("search_depth2_movegen_context_cache requires serial depth-2 rollouts")
        if search_depth2_parallel_inner_movegen and (
            rollout_depth != 2
            or candidates != 12
            or trials != 64
            or search_parallel_rollouts
            or search_parallel_root_movegen
            or search_depth2_movegen_context_cache
            or incremental_cross_masks
            or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score"
            or depth2_objective != "spread"
            or depth2_transition != "legacy"
            or search_depth2_allocator != "uniform"
            or pair_trial_samples
            or depth2_sequential_halving
            or depth2_stop99
            or depth2_pure_trials
            or depth2_reply_topk > 0
            or depth2_rack_sampling != "uniform"
            or bingo_quiescence_extension
            or bingo_threat_extension
            or lead_flip_extension
            or search_depth2_rave_rack_leave
            or search_antithetic_rack_pairs
            or search_complete_game_rollouts
            or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response
            or search_native_partial_opponent_rack
            or leave_weighted_rack_sample != 0.0
            or depth2_trial_rebalance_top_k > 0
        ):
            raise ValueError(
                "search_depth2_parallel_inner_movegen requires the M-1016 serial 12x64 legacy depth-2 court"
            )
        if search_depth2_symmetric_root_support and (
            rollout_depth != 2 or candidates != 12 or candidate_pool != "equity_score_union"
            or not (trials == 8 and rollout_depth_ms_cap == 6000.0)
            or pair_trial_samples or depth2_sequential_halving or depth2_stop99
            or depth2_pure_trials or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or search_depth2_allocator != "uniform" or search_parallel_rollouts
            or search_parallel_root_policy != "legacy_fixed"
            or search_parallel_root_movegen or search_rack_point_control_variate
            or search_antithetic_rack_pairs or search_depth2_rave_rack_leave
            or search_complete_game_rollouts or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response or search_depth2_movegen_context_cache
            or search_gumbel_root_policy_improvement
            or bingo_quiescence_extension or bingo_threat_extension or lead_flip_extension
            or incremental_cross_masks or match_margin_weight is not None
            or search_cooperative_movegen_deadline or total_decision_deadline_ms is not None
            or depth2_trial_rebalance_top_k != 0 or leave_weighted_rack_sample != 0.0
            or depth2_equity_gap_max is not None
            or depth2_reply_topk > 0 or depth2_rack_sampling != "uniform"
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "search_depth2_symmetric_root_support requires the registered M952 12x8@6000ms serial independent-world depth-2 court"
            )
        if search_gumbel_root_policy_improvement and (
            rollout_depth != 2 or candidates != 12 or trials != 64
            or rollout_depth_ms_cap != 6000.0 or candidate_pool != "equity_score_union"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or search_depth2_allocator != "uniform" or opponent_rack_model != "uniform"
            or depth2_inner_eval != "score" or pair_trial_samples or depth2_sequential_halving
            or search_parallel_rollouts or search_antithetic_rack_pairs
            or search_complete_game_rollouts or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response or search_depth2_movegen_context_cache
            or search_depth2_rave_rack_leave or bingo_quiescence_extension
            or bingo_threat_extension or lead_flip_extension or incremental_cross_masks
            or depth2_peg1_worlds or depth2_peg1_preendgame or depth2_peg1_iterative_tt
            or depth2_peg1_lmr or depth2_peg1_aspiration or depth2_peg1_pvs
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0.0 or depth2_pv_candidate_first
            or depth2_rack_sampling != "uniform" or search_clock_policy != "flat"
        ):
            raise ValueError("search_gumbel_root_policy_improvement requires the registered EX-266 court")
        if depth2_equity_gap_max is not None and rollout_depth != 2:
            raise ValueError("depth2_equity_gap_max requires rollout_depth=2")
        if depth2_equity_gap_max is not None and depth2_equity_gap_max < 0:
            raise ValueError(depth2_equity_gap_max)
        if depth2_trial_rebalance_top_k < 0:
            raise ValueError(depth2_trial_rebalance_top_k)
        if depth2_trial_rebalance_top_k > 0 and rollout_depth != 2:
            raise ValueError("depth2_trial_rebalance_top_k requires rollout_depth=2")
        if candidate_pool in ("equity4_score8_capfill", "equity_score_union_capfill") and (
            rollout_depth != 2
            or pair_trial_samples
            or depth2_sequential_halving
            or depth2_stop99
            or depth2_pure_trials
            or depth2_peg1_worlds
            or depth2_trial_rebalance_top_k > 0
            or search_depth2_allocator != "uniform"
            or opponent_rack_model != "uniform"
            or depth2_inner_eval != "score"
            or depth2_transition != "legacy"
        ):
            raise ValueError(f"{candidate_pool} requires the serial legacy depth-2 court")
        if pair_trial_samples and depth2_trial_rebalance_top_k > 0:
            raise ValueError("depth2_trial_rebalance_top_k incompatible with pair_trial_samples")
        if leave_weighted_rack_sample < 0:
            raise ValueError(leave_weighted_rack_sample)
        if depth2_inner_eval not in (
            "score",
            "score_exch",
            "static_equity",
            "equity_select",
            "equity_charge",
            "counter_search",
            "counter_search_expected",
            "counter_search_expected4",
            "counter_search_racing",
        ):
            raise ValueError(depth2_inner_eval)
        if depth2_inner_eval in (
            "counter_search",
            "counter_search_expected",
            "counter_search_expected4",
            "counter_search_racing",
        ) and (rollout_depth != 2 or depth2_reply_topk > 0):
            raise ValueError("counter_search modes require depth 2 and no stochastic reply overlay")
        if depth2_inner_eval != "score" and rollout_depth not in (2, 4, 6):
            raise ValueError("depth2_inner_eval requires rollout_depth=2, 4, or 6")
        if depth2_sequential_halving and rollout_depth != 2:
            raise ValueError("depth2_sequential_halving requires rollout_depth=2")
        if depth2_sequential_halving and pair_trial_samples:
            raise ValueError("depth2_sequential_halving incompatible with pair_trial_samples")
        if depth2_sequential_halving and depth2_trial_rebalance_top_k > 0:
            raise ValueError("depth2_sequential_halving incompatible with depth2_trial_rebalance_top_k")
        if depth2_peg1_worlds and rollout_depth != 2:
            raise ValueError("depth2_peg1_worlds requires rollout_depth=2")
        if depth2_peg1_worlds and pair_trial_samples:
            raise ValueError("depth2_peg1_worlds incompatible with pair_trial_samples")
        if depth2_peg1_worlds and depth2_trial_rebalance_top_k > 0:
            raise ValueError("depth2_peg1_worlds incompatible with depth2_trial_rebalance_top_k")
        if depth2_peg1_worlds and depth2_sequential_halving:
            raise ValueError("depth2_peg1_worlds incompatible with depth2_sequential_halving")
        if depth2_peg1_preendgame and (
            rollout_depth != 2 or candidates != 12 or trials != 64
            or rollout_depth_ms_cap != 6000.0
            or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score" or depth2_objective != "spread"
            or depth2_transition != "legacy" or depth2_rack_sampling != "uniform"
            or opponent_rack_model != "uniform" or search_depth2_allocator != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0.0 or depth2_reply_score_uniform
            or depth2_pv_candidate_first or bingo_quiescence_extension
            or incremental_cross_masks or search_depth2_rave_rack_leave
            or search_parallel_rollouts or search_antithetic_rack_pairs
            or search_complete_game_rollouts or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response or search_depth2_movegen_context_cache
            or search_clock_policy != "flat" or consider_exchanges
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("depth2_peg1_preendgame requires the registered EX-246 court")
        if (depth2_peg1_iterative_tt or depth2_peg1_lmr or depth2_peg1_aspiration or depth2_peg1_pvs) and (
            rollout_depth != 2 or candidates != 12 or trials != 64
            or exact_endgame_tile_threshold != 6
            or rollout_depth_ms_cap != 6000.0
            or reply_eval != "max_score" or rollout_utility != "legacy"
            or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score" or depth2_objective != "spread"
            or depth2_transition != "legacy" or depth2_rack_sampling != "uniform"
            or opponent_rack_model != "uniform" or search_depth2_allocator != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_peg1_preendgame or depth2_stop99 or depth2_pure_trials
            or depth2_reply_topk > 0 or depth2_equity_gap_max is not None
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0.0
            or depth2_reply_score_uniform or depth2_pv_candidate_first
            or bingo_quiescence_extension or incremental_cross_masks
            or search_depth2_rave_rack_leave or search_parallel_rollouts
            or search_antithetic_rack_pairs or search_complete_game_rollouts
            or search_depth2_mccfr_rack_response or search_depth2_ismcts_rack_response
            or search_depth2_movegen_context_cache or search_clock_policy != "flat"
            or consider_exchanges or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("PEG iterative refinement requires the registered exploration court")
        if depth2_peg1_iterative_tt and depth2_peg1_lmr:
            raise ValueError("depth2_peg1_iterative_tt and depth2_peg1_lmr are mutually exclusive")
        if depth2_peg1_aspiration and (depth2_peg1_iterative_tt or depth2_peg1_lmr):
            raise ValueError("depth2_peg1_aspiration is a standalone iterative PEG mode")
        if depth2_peg1_pvs and (depth2_peg1_iterative_tt or depth2_peg1_lmr or depth2_peg1_aspiration):
            raise ValueError("depth2_peg1_pvs is a standalone iterative PEG mode")
        if depth2_peg1_shared_tt and not depth2_peg1_iterative_tt:
            raise ValueError("depth2_peg1_shared_tt requires depth2_peg1_iterative_tt")
        if depth2_peg1_group_duplicate_draws and not depth2_peg1_iterative_tt:
            raise ValueError("depth2_peg1_group_duplicate_draws requires depth2_peg1_iterative_tt")
        if depth2_peg1_round_robin_worlds and (
            not depth2_peg1_iterative_tt or depth2_peg1_shared_tt
        ):
            raise ValueError("round-robin PEG requires iterative TT with shared TT disabled")
        if depth2_stop99 and rollout_depth != 2:
            raise ValueError("depth2_stop99 requires rollout_depth=2")
        if depth2_stop99 and pair_trial_samples:
            raise ValueError("depth2_stop99 incompatible with pair_trial_samples")
        if depth2_stop99 and depth2_trial_rebalance_top_k > 0:
            raise ValueError("depth2_stop99 incompatible with depth2_trial_rebalance_top_k")
        if depth2_stop99 and depth2_sequential_halving:
            raise ValueError("depth2_stop99 incompatible with depth2_sequential_halving")
        if depth2_stop99 and depth2_peg1_worlds:
            raise ValueError("depth2_stop99 incompatible with depth2_peg1_worlds")
        if depth2_reply_topk < 0:
            raise ValueError(depth2_reply_topk)
        if depth2_reply_topk > 0 and rollout_depth != 2:
            raise ValueError("depth2_reply_topk requires rollout_depth=2")
        if depth2_reply_tau <= 0:
            raise ValueError("depth2_reply_tau must be positive")
        if depth2_reply_score_uniform and depth2_reply_topk <= 0:
            raise ValueError("depth2_reply_score_uniform requires depth2_reply_topk > 0")
        if reply_eval == "equity_softmax_all" and (
            rollout_depth != 2
            or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score"
            or opponent_rack_model != "uniform"
            or depth2_transition != "legacy"
            or search_depth2_allocator != "uniform"
            or depth2_reply_topk != 0
            or depth2_reply_score_uniform
            or pair_trial_samples
            or depth2_sequential_halving
            or depth2_peg1_worlds
            or depth2_stop99
            or depth2_pure_trials
            or depth2_trial_rebalance_top_k > 0
        ):
            raise ValueError("equity_softmax_all requires the serial EX-182 depth-2 court")
        if reply_eval in ("equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream") and (
            rollout_depth != 2
            or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score"
            or opponent_rack_model != "uniform"
            or depth2_transition != "legacy"
            or search_depth2_allocator != "uniform"
            or depth2_reply_topk != 0
            or depth2_reply_score_uniform
            or pair_trial_samples
            or depth2_sequential_halving
            or depth2_peg1_worlds
            or depth2_stop99
            or depth2_pure_trials
            or depth2_trial_rebalance_top_k > 0
        ):
            raise ValueError(f"{reply_eval} requires the serial EX-182 depth-2 court")
        if depth2_pure_trials and rollout_depth != 2:
            raise ValueError("depth2_pure_trials requires rollout_depth=2")
        if depth2_pure_trials and (
            depth2_sequential_halving or depth2_stop99 or depth2_peg1_worlds or pair_trial_samples
        ):
            raise ValueError("depth2_pure_trials is incompatible with other depth-2 allocators")
        if depth2_objective not in ("spread", "win_prob", "empirical_win_prob", "cvar25", "margin_cvar25", "despot", "despot_bound", "imm_backup"):
            raise ValueError(depth2_objective)
        if depth2_transition not in ("legacy", "legal_state"):
            raise ValueError(depth2_transition)
        if depth2_rack_sampling not in ("uniform", "bingo_stratified", "board_bingo_stratified"):
            raise ValueError(depth2_rack_sampling)
        if depth2_rack_sampling == "bingo_stratified" and depth2_transition != "legal_state":
            raise ValueError("bingo_stratified rack sampling requires legal_state transitions")
        if depth2_rack_sampling == "bingo_stratified" and trials != 8:
            raise ValueError("bingo_stratified rack sampling requires the preregistered eight trials")
        if depth2_rack_sampling == "board_bingo_stratified" and (
            trials < 8 or trials % 2 != 0 or rollout_depth != 2 or depth2_transition != "legacy"
            or search_depth2_allocator != "uniform" or candidates != 12
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective not in ("spread", "empirical_win_prob")
            or opponent_rack_model != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk
            or depth2_trial_rebalance_top_k or leave_weighted_rack_sample > 0
            or depth2_reply_score_uniform or consider_exchanges or depth2_pv_candidate_first
            or search_clock_policy != "flat" or bingo_quiescence_extension
            or incremental_cross_masks or depth2_equity_gap_max is not None
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("board_bingo_stratified requires the EX-182 court and an even trial count >= 8")
        if search_clock_policy not in (
            "flat", "branch_complexity", "move_stability", "game_time_fixed", "game_time_bank"
        ):
            raise ValueError(search_clock_policy)
        if search_clock_policy == "branch_complexity" and rollout_depth != 2:
            raise ValueError("branch_complexity clock policy requires rollout_depth=2")
        if search_clock_policy in ("move_stability", "game_time_fixed", "game_time_bank") and (
            rollout_depth != 2 or candidates != 12 or trials != 64
            or rollout_depth_ms_cap != 6000.0
            or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score" or depth2_objective != "spread"
            or depth2_transition != "legacy" or depth2_rack_sampling != "uniform"
            or search_depth2_allocator != "uniform" or opponent_rack_model != "uniform"
            or search_parallel_rollouts or search_parallel_root_policy != "legacy_fixed"
            or pair_trial_samples or depth2_trial_rebalance_top_k > 0
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0 or depth2_reply_score_uniform
            or depth2_pv_candidate_first or depth2_equity_gap_max is not None
            or leave_weighted_rack_sample > 0.0 or search_depth2_rave_rack_leave
            or search_antithetic_rack_pairs or search_complete_game_rollouts
            or search_depth2_mccfr_rack_response or search_depth2_ismcts_rack_response
            or search_depth2_movegen_context_cache or search_gumbel_root_policy_improvement
            or bingo_quiescence_extension or bingo_threat_extension or lead_flip_extension
            or incremental_cross_masks
            or total_decision_deadline_ms is not None
            or match_margin_weight is not None
        ):
            raise ValueError("game-time clock policies require the serial 12x64, 6000 ms spread court")
        if search_depth2_allocator not in (
            "uniform", "puct_root", "progressive_widening", "uniform_total", "ucbv_root",
            "paired_sequential_halving", "parallel_paired_sequential_halving",
            "wide_paired_sequential_halving", "uniform_fixed12",
            "parallel_uniform_fixed12", "serial_top_two_ids_gk16",
        ):
            raise ValueError(search_depth2_allocator)
        if search_depth2_allocator == "serial_top_two_ids_gk16" and (
            rollout_depth != 2 or candidates != 12 or trials != 256
            or rollout_depth_ms_cap != 120000.0
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or depth2_rack_sampling != "uniform" or opponent_rack_model != "uniform"
            or reply_eval != "max_score" or rollout_utility != "legacy"
            or search_parallel_rollouts or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0 or depth2_reply_score_uniform
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0.0
            or bingo_quiescence_extension or bingo_threat_extension or lead_flip_extension
            or match_margin_weight not in (None, 0, 0.0)
            or incremental_cross_masks or search_depth2_rave_rack_leave
            or search_antithetic_rack_pairs or search_complete_game_rollouts
            or search_depth2_mccfr_rack_response or search_depth2_ismcts_rack_response
            or search_depth2_movegen_context_cache or search_gumbel_root_policy_improvement
            or search_rack_point_control_variate or search_clock_policy != "flat"
            or depth2_pv_candidate_first or depth2_equity_gap_max is not None
            or depth2_peg1_preendgame or depth2_peg1_iterative_tt or depth2_peg1_shared_tt
            or depth2_peg1_group_duplicate_draws or depth2_peg1_round_robin_worlds
            or depth2_peg1_lmr or depth2_peg1_aspiration or depth2_peg1_pvs
            or consider_exchanges
        ):
            raise ValueError(
                "serial_top_two_ids_gk16 requires the serial 12x256 spread court without extensions"
            )
        if search_depth2_rave_rack_leave and (
            rollout_depth != 2 or candidates != 12 or trials != 8
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or depth2_rack_sampling != "uniform" or opponent_rack_model != "uniform"
            or search_depth2_allocator not in ("uniform", "parallel_paired_sequential_halving")
            or (search_depth2_allocator == "parallel_paired_sequential_halving" and trials != 8)
            or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0 or bingo_quiescence_extension
            or incremental_cross_masks or search_clock_policy != "flat"
            or depth2_pv_candidate_first
        ):
            raise ValueError("search_depth2_rave_rack_leave requires the frozen EX-182 depth-2 court")
        if search_parallel_rollouts and (
            reply_eval != "max_score" or rollout_utility != "legacy"
            or rollout_depth != 2
            or (candidates != 12 and not (search_parallel_root_policy == "top_two_thompson" and candidates == 24))
            or trials < 8
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or (depth2_objective != "spread" and not (
                depth2_objective == "empirical_win_prob"
                and search_depth2_allocator == "uniform"
                and search_parallel_root_policy == "legacy_fixed"
                and not search_rack_point_control_variate
            )) or depth2_transition != "legacy"
            or exact_endgame_tile_threshold != 6
            or depth2_rack_sampling not in ("uniform", "board_bingo_stratified")
            or opponent_rack_model != "uniform" or equity_lead_floor is not None
            or search_depth2_allocator not in (
                "uniform", "parallel_paired_sequential_halving", "parallel_uniform_fixed12"
            )
            or (search_depth2_allocator == "parallel_paired_sequential_halving" and trials != 8)
            or (search_depth2_allocator == "parallel_uniform_fixed12" and trials != 8)
            or (search_depth2_allocator in (
                "parallel_paired_sequential_halving", "parallel_uniform_fixed12"
            ) and (candidates != 12 or search_parallel_root_policy != "legacy_fixed"))
            or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0 or bingo_quiescence_extension
            or incremental_cross_masks or search_depth2_rave_rack_leave
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0 or search_clock_policy != "flat"
            or depth2_pv_candidate_first or depth2_reply_score_uniform
            or depth2_reply_tau != 10.0 or consider_exchanges
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("search_parallel_rollouts requires the frozen EX-182 depth-2 court")
        if search_rack_point_control_variate and not search_parallel_rollouts:
            raise ValueError("search_rack_point_control_variate requires search_parallel_rollouts")
        if search_rack_point_control_variate and depth2_rack_sampling != "uniform":
            raise ValueError("search_rack_point_control_variate requires uniform rack sampling")
        if search_parallel_root_policy not in ("legacy_fixed", "fixed", "wu_uct", "top_two_thompson"):
            raise ValueError(search_parallel_root_policy)
        if search_parallel_root_policy in ("fixed", "wu_uct") and (
            not search_parallel_rollouts or candidates != 12 or trials != 64
            or depth2_rack_sampling != "uniform" or opponent_rack_model != "uniform"
            or depth2_objective != "spread" or depth2_transition != "legacy"
        ):
            raise ValueError("fixed and WU-UCT root policies require the uniform 12x64 parallel court")
        if search_parallel_root_policy == "top_two_thompson" and (
            not search_parallel_rollouts or candidates != 24 or trials != 32
            or depth2_rack_sampling != "uniform" or opponent_rack_model != "uniform"
            or depth2_objective != "spread" or depth2_transition != "legacy"
        ):
            raise ValueError("top_two_thompson requires the uniform 24x32, 768-job parallel court")
        if search_parallel_root_movegen and (
            not search_parallel_rollouts or search_parallel_root_policy != "fixed"
            or candidates != 12 or trials != 64
        ):
            raise ValueError("parallel root movegen requires the fixed 12x64 parallel court")
        if search_antithetic_rack_pairs and (
            reply_eval != "max_score" or rollout_utility != "legacy"
            or rollout_depth != 2 or candidates != 12 or trials != 8
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or exact_endgame_tile_threshold != 6 or depth2_rack_sampling != "uniform"
            or opponent_rack_model != "uniform" or equity_lead_floor is not None
            or search_depth2_allocator != "uniform" or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0 or bingo_quiescence_extension
            or incremental_cross_masks or search_depth2_rave_rack_leave or search_parallel_rollouts
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0 or search_clock_policy != "flat"
            or depth2_pv_candidate_first or depth2_reply_score_uniform
            or depth2_reply_tau != 10.0 or consider_exchanges
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("search_antithetic_rack_pairs requires the serial frozen EX-182 depth-2 court")
        partial_rack_clocked_court = (
            candidates == 6 and trials == 4 and rollout_depth_ms_cap == 2000.0
        )
        partial_rack_m1005_court = (
            candidates == 12 and trials == 64 and rollout_depth_ms_cap == 3_600_000.0
        )
        if search_native_partial_opponent_rack and (
            reply_eval != "max_score" or rollout_utility != "legacy"
            or rollout_depth != 2 or not (partial_rack_clocked_court or partial_rack_m1005_court)
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or exact_endgame_tile_threshold != 6 or depth2_rack_sampling != "uniform"
            or opponent_rack_model != "uniform" or equity_lead_floor is not None
            or not pair_trial_samples
            or search_depth2_allocator != "uniform"
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_topk > 0 or bingo_quiescence_extension
            or incremental_cross_masks or search_depth2_rave_rack_leave or search_parallel_rollouts
            or search_antithetic_rack_pairs or search_complete_game_rollouts
            or search_depth2_mccfr_rack_response or search_depth2_ismcts_rack_response
            or search_depth2_movegen_context_cache
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0 or search_clock_policy != "flat"
            or depth2_pv_candidate_first or depth2_reply_score_uniform
            or depth2_reply_tau != 10.0 or consider_exchanges
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError(
                "search_native_partial_opponent_rack requires the M-1005 serial 12x64 or M1241 clocked 6x4 pair_trial_samples court"
            )
        if search_complete_game_rollouts and (
            reply_eval != "max_score" or rollout_utility != "legacy"
            or rollout_depth != 2 or candidates != 12 or trials != 8
            or rollout_depth_ms_cap != 6000.0 or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score" or depth2_objective != "spread"
            or depth2_transition != "legacy" or depth2_rack_sampling != "uniform"
            or opponent_rack_model != "uniform" or search_depth2_allocator != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_equity_gap_max is not None or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0 or depth2_reply_score_uniform
            or bingo_quiescence_extension or incremental_cross_masks
            or search_depth2_rave_rack_leave or search_parallel_rollouts
            or search_antithetic_rack_pairs or search_clock_policy != "flat"
            or depth2_pv_candidate_first or consider_exchanges
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("search_complete_game_rollouts requires the registered EX-240 court")
        if bingo_quiescence_extension and (
            rollout_depth != 2 or candidates != 12 or trials not in (8, 64)
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score" or depth2_transition != "legacy"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or opponent_rack_model != "uniform" or search_depth2_allocator != "uniform"
            or depth2_objective != "spread" or depth2_rack_sampling != "uniform"
            or search_clock_policy != "flat" or depth2_trial_rebalance_top_k > 0
            or depth2_equity_gap_max is not None or leave_weighted_rack_sample > 0
            or depth2_pv_candidate_first or depth2_sequential_halving
            or depth2_peg1_worlds or depth2_stop99
        ):
            raise ValueError("bingo_quiescence_extension requires the EX-182 depth-2 court")
        if incremental_cross_masks and (
            rollout_depth != 2 or candidates != 12 or trials != 8
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_transition != "legacy" or pair_trial_samples or depth2_sequential_halving
            or depth2_peg1_worlds or depth2_stop99 or depth2_pure_trials
            or depth2_reply_topk > 0 or opponent_rack_model != "uniform"
            or search_depth2_allocator != "uniform" or depth2_objective != "spread"
            or depth2_rack_sampling != "uniform" or search_clock_policy != "flat"
            or depth2_trial_rebalance_top_k > 0 or depth2_equity_gap_max is not None
            or leave_weighted_rack_sample > 0 or depth2_pv_candidate_first
        ):
            raise ValueError("incremental_cross_masks requires the EX-182 depth-2 court")
        if search_depth2_allocator in ("ucbv_root", "uniform_total"):
            if (
                rollout_depth != 2 or candidates != 12 or trials != 48
                or rollout_depth_ms_cap not in (5000.0, 6000.0) or exact_endgame_tile_threshold != 6
                or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
                or depth2_objective != "spread" or depth2_transition != "legacy"
                or depth2_rack_sampling != "uniform"
                or opponent_rack_model != "draw_conditioned_observed_play"
                or reply_eval != "max_score" or rollout_utility != "legacy"
                or depth2_reply_topk or depth2_trial_rebalance_top_k or pair_trial_samples
                or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
                or depth2_pure_trials or leave_weighted_rack_sample > 0
                or depth2_reply_score_uniform or search_clock_policy != "flat"
                or search_parallel_rollouts or search_antithetic_rack_pairs
                or search_complete_game_rollouts or search_depth2_mccfr_rack_response
                or search_depth2_ismcts_rack_response or search_depth2_rave_rack_leave
                or bingo_quiescence_extension or incremental_cross_masks
            ):
                raise ValueError("ucbv_root and uniform_total require the preregistered EX-260 court")
        if bingo_threat_extension and (
            rollout_depth != 2 or candidates != 12 or trials != 48
            or rollout_depth_ms_cap != 6000.0
            or exact_endgame_tile_threshold != 6
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or depth2_rack_sampling != "uniform"
            or opponent_rack_model != "draw_conditioned_observed_play"
            or search_depth2_allocator != "uniform_total"
            or reply_eval != "max_score" or rollout_utility != "legacy"
            or pair_trial_samples or depth2_reply_topk or depth2_trial_rebalance_top_k
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_score_uniform
            or depth2_peg1_preendgame or depth2_peg1_iterative_tt or depth2_peg1_lmr
            or depth2_peg1_aspiration or depth2_peg1_pvs or depth2_peg1_shared_tt
            or depth2_peg1_group_duplicate_draws
            or depth2_peg1_round_robin_worlds
            or search_clock_policy != "flat" or bingo_quiescence_extension
            or incremental_cross_masks or search_depth2_rave_rack_leave
            or search_parallel_rollouts or search_antithetic_rack_pairs
            or search_complete_game_rollouts or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response or search_depth2_movegen_context_cache
            or depth2_equity_gap_max is not None or leave_weighted_rack_sample > 0.0
            or depth2_pv_candidate_first or consider_exchanges
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("bingo_threat_extension requires the preregistered EX-261 court")
        if lead_flip_extension and (
            rollout_depth != 2 or candidates != 12 or trials != 48
            or rollout_depth_ms_cap != 6000.0 or exact_endgame_tile_threshold != 6
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or depth2_rack_sampling != "uniform" or opponent_rack_model != "uniform"
            or search_depth2_allocator != "uniform" or reply_eval != "max_score"
            or rollout_utility != "legacy" or depth2_reply_topk
            or depth2_trial_rebalance_top_k or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or depth2_reply_score_uniform or depth2_peg1_preendgame
            or depth2_peg1_iterative_tt or depth2_peg1_shared_tt or depth2_peg1_group_duplicate_draws or depth2_peg1_round_robin_worlds or depth2_peg1_lmr
            or depth2_peg1_aspiration or depth2_peg1_pvs or bingo_quiescence_extension
            or bingo_threat_extension or incremental_cross_masks or search_depth2_rave_rack_leave
            or search_parallel_rollouts or search_antithetic_rack_pairs
            or search_complete_game_rollouts or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response or search_depth2_movegen_context_cache
            or depth2_equity_gap_max is not None or equity_lead_floor is not None
            or leave_weighted_rack_sample > 0.0 or depth2_pv_candidate_first
            or consider_exchanges or search_clock_policy != "flat"
            or match_margin_weight not in (None, 0, 0.0)
        ):
            raise ValueError("lead_flip_extension requires the preregistered EX-265 court")
        if search_depth2_allocator == "wide_paired_sequential_halving" and (
            rollout_depth != 2
            or not ((candidates == 12 and trials == 4) or (candidates == 24 and trials in (4, 8)))
            or rollout_depth_ms_cap not in (6000.0, 12000.0)
            or exact_endgame_tile_threshold != 6
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or depth2_rack_sampling != "uniform" or opponent_rack_model != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0.0
            or search_parallel_rollouts or search_clock_policy != "flat"
        ):
            raise ValueError(
                "wide_paired_sequential_halving requires the serial depth-2 court: "
                "12x4 for a maximum 24-root equity/score union, or 24x4/24x8 for wider unions"
            )
        if search_depth2_allocator not in (
            "uniform", "ucbv_root", "uniform_total", "parallel_paired_sequential_halving",
            "wide_paired_sequential_halving", "serial_top_two_ids_gk16",
        ) and (
            rollout_depth != 2 or candidates != 12
            or (trials != 8 and not (
                search_depth2_allocator == "paired_sequential_halving" and trials == 12
            ))
            or candidate_pool != "equity_score_union" or depth2_inner_eval != "score"
            or depth2_objective != "spread" or depth2_transition != "legacy"
            or depth2_rack_sampling != "uniform" or depth2_reply_topk
            or depth2_trial_rebalance_top_k or pair_trial_samples
            or depth2_sequential_halving or depth2_peg1_worlds or depth2_stop99
            or depth2_pure_trials or opponent_rack_model != "uniform"
            or leave_weighted_rack_sample > 0
        ):
            if search_depth2_allocator == "puct_root":
                raise ValueError("puct_root requires the EX-228 depth-2 court")
            if search_depth2_allocator == "paired_sequential_halving":
                raise ValueError("paired_sequential_halving requires the M-378 depth-2 court")
            if search_depth2_allocator == "uniform_fixed12":
                raise ValueError("uniform_fixed12 requires the M-379 depth-2 court")
            raise ValueError("progressive_widening requires the EX-182 depth-2 court")
        if search_depth2_allocator in (
            "parallel_paired_sequential_halving", "parallel_uniform_fixed12"
        ) and not search_parallel_rollouts:
            raise ValueError(f"{search_depth2_allocator} requires parallel_rollouts")
        if depth2_transition == "legal_state" and (
            rollout_depth != 2 or depth2_inner_eval != "score" or depth2_objective != "spread"
            or pair_trial_samples or depth2_sequential_halving or depth2_peg1_worlds
            or depth2_stop99 or depth2_pure_trials or depth2_reply_topk > 0
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0
            or opponent_rack_model != "uniform"
        ):
            raise ValueError("legal_state requires the EX-225 depth-2 court")
        if depth2_objective == "win_prob" and rollout_depth != 2 and not adaptive_early_game_depth4:
            raise ValueError("depth2_objective=win_prob requires rollout_depth=2")
        if depth2_objective == "empirical_win_prob" and (
            rollout_depth != 2 or depth2_sequential_halving or depth2_stop99
            or depth2_pure_trials or pair_trial_samples
            or search_depth2_allocator != "uniform"
            or (search_parallel_rollouts and (
                search_parallel_root_policy != "legacy_fixed"
                or depth2_rack_sampling == "board_bingo_stratified"
                or search_rack_point_control_variate
            ))
        ):
            raise ValueError(
                "depth2_objective=empirical_win_prob requires depth 2 with uniform independent trial allocation; parallel mode requires legacy_fixed roots without the rack-point control variate on the frozen EX-182 court"
            )
        if depth2_objective == "win_prob" and (
            depth2_sequential_halving or depth2_stop99 or depth2_pure_trials
        ):
            raise ValueError(
                "depth2_objective=win_prob is incompatible with sequential_halving, stop99, and pure_depth2"
            )
        if depth2_objective == "cvar25" and (
            rollout_depth != 2 or trials < 16 or candidates < 2
            or depth2_sequential_halving or depth2_stop99 or depth2_pure_trials
            or pair_trial_samples or depth2_trial_rebalance_top_k > 0
            or search_depth2_allocator != "uniform"
        ):
            raise ValueError("depth2_objective=cvar25 requires depth 2, at least 16 trials, and uniform allocation")
        if depth2_objective == "margin_cvar25" and (
            rollout_depth != 2 or trials < 16 or candidates < 2
            or depth2_sequential_halving or depth2_stop99 or depth2_pure_trials
            or pair_trial_samples or depth2_trial_rebalance_top_k > 0
            or search_depth2_allocator != "uniform"
        ):
            raise ValueError("depth2_objective=margin_cvar25 requires depth 2, at least 16 trials, and uniform allocation")
        if depth2_objective in ("despot", "despot_bound") and (
            rollout_depth != 2 or trials < 1 or depth2_inner_eval != "score"
            or depth2_transition != "legacy" or opponent_rack_model != "uniform"
            or search_depth2_allocator != "uniform" or pair_trial_samples
            or depth2_sequential_halving or depth2_stop99 or depth2_pure_trials
            or depth2_reply_topk > 0 or depth2_peg1_worlds
            or depth2_peg1_preendgame or depth2_peg1_iterative_tt
            or depth2_peg1_lmr or depth2_peg1_aspiration or depth2_peg1_pvs
            or depth2_rack_sampling != "uniform" or search_clock_policy != "flat"
            or depth2_trial_rebalance_top_k > 0 or leave_weighted_rack_sample > 0
            or depth2_equity_gap_max is not None or depth2_pv_candidate_first
        ):
            raise ValueError("DESPOT objectives require the uniform legacy depth-2 scenario-policy court")
        if depth2_objective == "imm_backup" and (
            rollout_depth != 2 or rollout_depth_ms_cap != 6000.0
            or candidates != 12 or trials != 64 or candidate_pool != "equity_score_union"
            or depth2_inner_eval != "score" or depth2_transition != "legacy"
            or reply_eval != "max_score" or rollout_utility != "legacy"
            or exact_endgame_tile_threshold != 6 or match_margin_weight is not None
            or not reject_score_sacrifice_override
            or depth2_reply_score_uniform
            or opponent_rack_model != "uniform" or search_depth2_allocator != "uniform"
            or pair_trial_samples or depth2_sequential_halving or depth2_stop99 or depth2_pure_trials
            or depth2_reply_topk > 0 or depth2_peg1_worlds or depth2_peg1_preendgame
            or depth2_peg1_iterative_tt or depth2_peg1_lmr or depth2_peg1_aspiration
            or depth2_peg1_pvs or depth2_peg1_shared_tt or depth2_peg1_group_duplicate_draws or depth2_peg1_round_robin_worlds or depth2_rack_sampling != "uniform"
            or search_clock_policy != "flat" or depth2_trial_rebalance_top_k > 0
            or leave_weighted_rack_sample > 0 or depth2_equity_gap_max is not None
            or depth2_pv_candidate_first or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response or search_complete_game_rollouts
            or bingo_quiescence_extension or incremental_cross_masks
            or search_depth2_rave_rack_leave or search_parallel_rollouts
            or search_antithetic_rack_pairs or search_depth2_movegen_context_cache
        ):
            raise ValueError("depth2_objective=imm_backup requires the preregistered Rust exploration court")
        late_game_court = (
            not rust_engine_enabled()
            or rollout_depth != 1
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or candidate_pool != "equity"
            or pair_trial_samples
            or pair_trial_extra_roots != 0
            or equity_lead_floor is not None
            or skip_sole_feasible_guard
            or consider_exchanges
            or adaptive_early_game_depth4
            or adaptive_late_game_depth
            or search_parallel_rollouts
            or search_complete_game_rollouts
            or search_depth2_mccfr_rack_response
            or search_depth2_ismcts_rack_response
            or bagless_horizon_endgame
        )
        if endgame_aware_eval and late_game_court:
            raise ValueError(
                "endgame_aware_eval requires the default Rust depth-1 6x4 legacy court"
            )
        if pre_endgame_aware_eval and late_game_court:
            raise ValueError(
                "pre_endgame_aware_eval requires the default Rust depth-1 6x4 legacy court"
            )
        if match_margin_weight not in (None, 0, 0.0):
            weight = float(match_margin_weight)
            if not math.isfinite(weight):
                raise ValueError("match_margin_weight must be finite")
            if (
                rollout_depth != 2
                or depth2_objective != "spread"
                or reply_eval != "max_score"
                or rollout_utility != "legacy"
            ):
                raise ValueError(
                    "match_margin_weight requires depth-2 legacy max_score linear spread utility"
                )
        if isinstance(terminal_rollout_max_bag, bool) or not 0 <= int(terminal_rollout_max_bag) <= 14:
            raise ValueError("terminal_rollout_max_bag must be between 0 and 14")
        if (
            not 0 <= int(terminal_rollout_bagless_min_tiles)
            <= int(terminal_rollout_bagless_max_tiles)
            <= 14
        ):
            raise ValueError(
                "terminal_rollout_bagless tile range must satisfy 0 <= min <= max <= 14"
            )
        if isinstance(terminal_rollout_bagless_candidates, bool) or not 1 <= int(
            terminal_rollout_bagless_candidates
        ) <= 64:
            raise ValueError(
                "terminal_rollout_bagless_candidates must be between 1 and 64"
            )
        if isinstance(terminal_rollout_bagless_opponent_replies, bool) or not 1 <= int(
            terminal_rollout_bagless_opponent_replies
        ) <= 5:
            raise ValueError(
                "terminal_rollout_bagless_opponent_replies must be between 1 and 5"
            )
        if terminal_rollout_bagless_opponent_reply_aggregate not in ("min", "mean"):
            raise ValueError(
                "terminal_rollout_bagless_opponent_reply_aggregate must be 'min' or 'mean'"
            )
        if (
            isinstance(bagless_wdl_certification_min_tiles, bool)
            or isinstance(bagless_wdl_certification_max_tiles, bool)
            or not 0 <= int(bagless_wdl_certification_min_tiles)
            <= int(bagless_wdl_certification_max_tiles)
            <= 14
        ):
            raise ValueError(
                "bagless_wdl_certification tile range must satisfy 0 <= min <= max <= 14"
            )
        if int(bagless_wdl_certification_margin_limit) < 0:
            raise ValueError("bagless_wdl_certification_margin_limit must be nonnegative")
        if (
            not math.isfinite(float(bagless_wdl_certification_candidate_budget_ms))
            or float(bagless_wdl_certification_candidate_budget_ms) <= 0.0
        ):
            raise ValueError(
                "bagless_wdl_certification_candidate_budget_ms must be finite and positive"
            )
        if bagless_wdl_certification and not rust_engine_enabled():
            raise ValueError(
                "bagless_wdl_certification requires the Rust search backend"
            )
        if bagless_wdl_certification and candidate_pool != "equity":
            raise ValueError(
                "bagless_wdl_certification requires candidate_pool='equity'"
            )
        if bagless_wdl_certification and terminal_rollout_eval:
            raise ValueError(
                "bagless_wdl_certification cannot be combined with terminal_rollout_eval"
            )
        if (
            isinstance(exact_small_bag_enumeration_max, bool)
            or not isinstance(exact_small_bag_enumeration_max, int)
            or not 0 <= int(exact_small_bag_enumeration_max) <= 6
        ):
            raise ValueError(
                "exact_small_bag_enumeration_max must be an integer in 0..6"
            )
        if exact_small_bag_enumeration_max > 0 and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "exact_small_bag_enumeration_max requires the default champion "
                "depth-1 equity/max_score/legacy court with uniform opponent rack"
            )
        if (
            isinstance(early_rack_board_min_bag, bool)
            or not isinstance(early_rack_board_min_bag, int)
            or not 0 <= int(early_rack_board_min_bag) <= 100
        ):
            raise ValueError("early_rack_board_min_bag must be an integer in 0..100")
        if (
            isinstance(early_rack_board_worlds, bool)
            or not isinstance(early_rack_board_worlds, int)
            or not 1 <= int(early_rack_board_worlds) <= 16
        ):
            raise ValueError("early_rack_board_worlds must be an integer in 1..16")
        if early_rack_board_trajectory_residual and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "early_rack_board_trajectory_residual requires the champion "
                "depth-1 equity/max_score/legacy court with uniform opponent rack"
            )
        if (
            not math.isfinite(float(early_rack_board_correction_shrink))
            or not 0.0 <= float(early_rack_board_correction_shrink) <= 1.0
        ):
            raise ValueError(
                "early_rack_board_correction_shrink must be finite in 0..1"
            )
        if early_rack_board_same_rack_correction and (
            early_rack_board_trajectory_residual
            or not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "early_rack_board_same_rack_correction requires the champion "
                "depth-1 equity/max_score/legacy court with uniform opponent rack"
            )
        if learned_score_sacrifice_guard and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "learned_score_sacrifice_guard requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if reply_counter_exposure and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or search_clock_policy != "flat"
            or trials < 1
        ):
            raise ValueError(
                "reply_counter_exposure requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if bingo_access_residual and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "bingo_access_residual requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if mlmc_turn_pair and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "mlmc_turn_pair requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a101_paired_advantage and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a101_paired_advantage requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a102_direct_match_equity and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a102_direct_match_equity requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a104_td_afterstate and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a104_td_afterstate requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a105_sparse_pairs and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a105_sparse_pairs requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a106_future_points and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a106_future_points requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a107_policy_distill and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a107_policy_distill requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a133_edge_migration and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or a107_policy_distill
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a133_edge_migration requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a141_bingo_cost and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or a107_policy_distill
            or a133_edge_migration
            or recovery112_dupclear
            or value109_event_hazards
            or recovery111_price
            or value104_option_value
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a141_bingo_cost requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if value104_option_value and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or a107_policy_distill
            or a133_edge_migration
            or recovery112_dupclear
            or value109_event_hazards
            or recovery111_price
            or a141_bingo_cost
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "value104_option_value requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if recovery111_price and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or a107_policy_distill
            or a133_edge_migration
            or recovery112_dupclear
            or value109_event_hazards
            or value104_option_value
            or a141_bingo_cost
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "recovery111_price requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if value109_event_hazards and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or a107_policy_distill
            or a133_edge_migration
            or recovery112_dupclear
            or recovery111_price
            or value104_option_value
            or a141_bingo_cost
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "value109_event_hazards requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if recovery112_dupclear and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a102_direct_match_equity
            or a104_td_afterstate
            or a105_sparse_pairs
            or a106_future_points
            or a107_policy_distill
            or a133_edge_migration
            or value109_event_hazards
            or recovery111_price
            or value104_option_value
            or a141_bingo_cost
            or g01_same_score_geometry
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "recovery112_dupclear requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if g01_same_score_geometry and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or a103_quantile_forecast
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "g01_same_score_geometry requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if a103_quantile_forecast and (
            not rust_engine_enabled()
            or rollout_depth != 1
            or candidate_pool != "equity"
            or reply_eval != "max_score"
            or rollout_utility != "legacy"
            or opponent_rack_model != "uniform"
            or pair_trial_samples
            or pair_trial_extra_roots
            or isolated_trial_sampling
            or consider_exchanges
            or decision_trace
            or equity_reply_flip
            or endgame_aware_eval
            or pre_endgame_aware_eval
            or skip_sole_feasible_guard
            or immediate_rackout_override
            or equity_lead_floor is not None
            or exact_endgame_anytime_tiles
            or exact_endgame_anytime_win_certificate_ms
            or terminal_rollout_eval
            or bagless_horizon_endgame
            or bagless_wdl_certification
            or exact_small_bag_enumeration_max > 0
            or early_rack_board_trajectory_residual
            or early_rack_board_same_rack_correction
            or learned_score_sacrifice_guard
            or reply_counter_exposure
            or bingo_access_residual
            or mlmc_turn_pair
            or a101_paired_advantage
            or g01_same_score_geometry
            or search_clock_policy != "flat"
        ):
            raise ValueError(
                "a103_quantile_forecast requires the champion depth-1 "
                "equity/max_score/legacy court without other value overrides"
            )
        if (
            isinstance(terminal_rollout_worlds, bool)
            or not isinstance(terminal_rollout_worlds, int)
            or terminal_rollout_worlds < 1
        ):
            raise ValueError("terminal_rollout_worlds must be a positive integer")
        if (
            not math.isfinite(float(terminal_rollout_deadline_ms))
            or float(terminal_rollout_deadline_ms) <= 0.0
        ):
            raise ValueError("terminal_rollout_deadline_ms must be finite and positive")
        if terminal_rollout_eval and not rust_engine_enabled():
            raise ValueError("terminal_rollout_eval requires the Rust search backend")
        if terminal_rollout_eval and candidate_pool != "equity":
            raise ValueError("terminal_rollout_eval requires candidate_pool='equity'")
        self.rng = random.Random(seed)
        self._search_seed = seed
        self.endgame_aware_eval = bool(endgame_aware_eval)
        self.pre_endgame_aware_eval = bool(pre_endgame_aware_eval)
        self.immediate_rackout_override = bool(immediate_rackout_override)
        self.terminal_rollout_eval = bool(terminal_rollout_eval)
        self.terminal_rollout_max_bag = int(terminal_rollout_max_bag)
        self.terminal_rollout_worlds = int(terminal_rollout_worlds)
        self.terminal_rollout_deadline_ms = float(terminal_rollout_deadline_ms)
        self.terminal_rollout_guard = bool(terminal_rollout_guard)
        self.terminal_rollout_bagless_min_tiles = int(terminal_rollout_bagless_min_tiles)
        self.terminal_rollout_bagless_max_tiles = int(terminal_rollout_bagless_max_tiles)
        self.terminal_rollout_bagless_candidates = int(terminal_rollout_bagless_candidates)
        self.terminal_rollout_bagless_opponent_replies = int(
            terminal_rollout_bagless_opponent_replies
        )
        self.terminal_rollout_bagless_opponent_reply_aggregate = str(
            terminal_rollout_bagless_opponent_reply_aggregate
        )
        self.bagless_wdl_certification = bool(bagless_wdl_certification)
        self.bagless_wdl_certification_min_tiles = int(
            bagless_wdl_certification_min_tiles
        )
        self.bagless_wdl_certification_max_tiles = int(
            bagless_wdl_certification_max_tiles
        )
        self.bagless_wdl_certification_margin_limit = int(
            bagless_wdl_certification_margin_limit
        )
        self.bagless_wdl_certification_candidate_budget_ms = float(
            bagless_wdl_certification_candidate_budget_ms
        )
        self.exact_small_bag_enumeration_max = int(
            exact_small_bag_enumeration_max
        )
        self.early_rack_board_trajectory_residual = bool(
            early_rack_board_trajectory_residual
        )
        self.early_rack_board_min_bag = int(early_rack_board_min_bag)
        self.early_rack_board_worlds = int(early_rack_board_worlds)
        self.early_rack_board_same_rack_correction = bool(
            early_rack_board_same_rack_correction
        )
        self.early_rack_board_correction_shrink = float(
            early_rack_board_correction_shrink
        )
        self.learned_score_sacrifice_guard = bool(learned_score_sacrifice_guard)
        self.reply_counter_exposure = bool(reply_counter_exposure)
        self.bingo_access_residual = bool(bingo_access_residual)
        self.mlmc_turn_pair = bool(mlmc_turn_pair)
        self.a101_paired_advantage = bool(a101_paired_advantage)
        self.a102_direct_match_equity = bool(a102_direct_match_equity)
        self.a104_td_afterstate = bool(a104_td_afterstate)
        self.a105_sparse_pairs = bool(a105_sparse_pairs)
        self.a106_future_points = bool(a106_future_points)
        self.a107_policy_distill = bool(a107_policy_distill)
        self.a133_edge_migration = bool(a133_edge_migration)
        self.a141_bingo_cost = bool(a141_bingo_cost)
        self.value104_option_value = bool(value104_option_value)
        self.recovery111_price = bool(recovery111_price)
        self.value109_event_hazards = bool(value109_event_hazards)
        self.recovery112_dupclear = bool(recovery112_dupclear)
        self.g01_same_score_geometry = bool(g01_same_score_geometry)
        self.a103_quantile_forecast = bool(a103_quantile_forecast)
        self.candidates = candidates
        self.trials = trials
        self.exact_endgame = exact_endgame
        self.exact_endgame_tile_threshold = int(exact_endgame_tile_threshold)
        self.exact_endgame_anytime_tiles = int(exact_endgame_anytime_tiles)
        self.exact_endgame_anytime_win_certificate_ms = int(
            exact_endgame_anytime_win_certificate_ms
        )
        self.bagless_horizon_endgame = bool(bagless_horizon_endgame)
        self.bagless_horizon_workers = int(bagless_horizon_workers)
        self.bagless_horizon_conservation = bool(bagless_horizon_conservation)
        self.bagless_horizon_conservation_fast_scan = bool(bagless_horizon_conservation_fast_scan)
        self.exact_endgame_keep_completed_action = bool(exact_endgame_keep_completed_action)
        self.exact_endgame_root_order = int(exact_endgame_root_order)
        self.opponent_rack_model = opponent_rack_model
        self.reply_eval = reply_eval
        self.last_m695_stats: dict = {}
        self.rollout_utility = rollout_utility
        self.pair_trial_samples = pair_trial_samples
        self.pair_trial_extra_roots = pair_trial_extra_roots
        self.isolated_trial_sampling = isolated_trial_sampling
        self.rollout_depth = rollout_depth
        self.adaptive_early_game_depth4 = bool(adaptive_early_game_depth4)
        self.adaptive_late_game_depth = bool(adaptive_late_game_depth)
        self.adaptive_late_game_depth_plies = int(adaptive_late_game_depth_plies)
        self.rollout_depth_ms_cap = float(rollout_depth_ms_cap)
        self.equity_lead_floor = equity_lead_floor
        self.equity_reply_flip = equity_reply_flip
        self.equity_reply_scope = equity_reply_scope
        self.decision_trace = decision_trace
        self.reject_score_sacrifice_override = reject_score_sacrifice_override
        self.skip_sole_feasible_guard = skip_sole_feasible_guard
        self.candidate_pool = candidate_pool
        self.depth2_equity_gap_max = depth2_equity_gap_max
        self.match_margin_weight = match_margin_weight
        self.depth2_trial_rebalance_top_k = depth2_trial_rebalance_top_k
        self.leave_weighted_rack_sample = float(leave_weighted_rack_sample)
        self.depth2_pv_candidate_first = depth2_pv_candidate_first
        self.depth2_inner_eval = depth2_inner_eval
        self.depth2_sequential_halving = depth2_sequential_halving
        self.depth2_peg1_worlds = depth2_peg1_worlds
        self.depth2_peg1_preendgame = bool(depth2_peg1_preendgame)
        self.depth2_peg1_iterative_tt = bool(depth2_peg1_iterative_tt)
        self.depth2_peg1_shared_tt = bool(depth2_peg1_shared_tt)
        self.depth2_peg1_group_duplicate_draws = bool(depth2_peg1_group_duplicate_draws)
        self.depth2_peg1_round_robin_worlds = bool(depth2_peg1_round_robin_worlds)
        self.depth2_peg1_lmr = bool(depth2_peg1_lmr)
        self.depth2_peg1_aspiration = bool(depth2_peg1_aspiration)
        self.depth2_peg1_pvs = bool(depth2_peg1_pvs)
        self.depth2_stop99 = depth2_stop99
        self.depth2_reply_topk = int(depth2_reply_topk)
        self.depth2_reply_tau = float(depth2_reply_tau)
        self.depth2_reply_score_uniform = bool(depth2_reply_score_uniform)
        self.consider_exchanges = bool(consider_exchanges)
        self.depth2_pure_trials = bool(depth2_pure_trials)
        self.depth2_objective = depth2_objective
        self.depth2_transition = depth2_transition
        self.depth2_rack_sampling = depth2_rack_sampling
        self.search_clock_policy = search_clock_policy
        self.game_time_bank = (
            GameTimeBank(
                72_000.0, 6_000.0, 12_000.0,
                transfer_enabled=search_clock_policy == "game_time_bank",
            )
            if search_clock_policy in ("game_time_fixed", "game_time_bank")
            else None
        )
        self.search_depth2_allocator = search_depth2_allocator
        self.bingo_quiescence_extension = bool(bingo_quiescence_extension)
        self.bingo_threat_extension = bool(bingo_threat_extension)
        self.lead_flip_extension = bool(lead_flip_extension)
        self.incremental_cross_masks = bool(incremental_cross_masks)
        self.search_depth2_rave_rack_leave = bool(search_depth2_rave_rack_leave)
        self.search_parallel_rollouts = bool(search_parallel_rollouts)
        self.search_parallel_root_policy = str(search_parallel_root_policy)
        self.search_parallel_root_movegen = bool(search_parallel_root_movegen)
        self.search_rack_point_control_variate = bool(search_rack_point_control_variate)
        self.search_antithetic_rack_pairs = bool(search_antithetic_rack_pairs)
        self.search_native_partial_opponent_rack = bool(search_native_partial_opponent_rack)
        self.search_complete_game_rollouts = bool(search_complete_game_rollouts)
        self.search_depth2_mccfr_rack_response = bool(search_depth2_mccfr_rack_response)
        self.search_depth2_ismcts_rack_response = bool(search_depth2_ismcts_rack_response)
        self.search_depth2_movegen_context_cache = bool(search_depth2_movegen_context_cache)
        self.search_depth2_parallel_inner_movegen = bool(search_depth2_parallel_inner_movegen)
        self.search_depth2_symmetric_root_support = bool(search_depth2_symmetric_root_support)
        self.search_gumbel_root_policy_improvement = bool(search_gumbel_root_policy_improvement)
        self.search_cooperative_movegen_deadline = bool(
            search_cooperative_movegen_deadline
            or search_clock_policy in ("game_time_fixed", "game_time_bank")
            or total_decision_deadline_ms is not None
        )
        self.total_decision_deadline_ms = (
            None if total_decision_deadline_ms is None else float(total_decision_deadline_ms)
        )
        self.search_cached_equity_rank_keys = bool(search_cached_equity_rank_keys)
        self.diagnostic_fixed_root_keys = None
        self.search_decision_deadline_reserve_ms = float(
            250.0
            if search_clock_policy in ("game_time_fixed", "game_time_bank")
            else search_decision_deadline_reserve_ms
        )
        self._active_decision_started: float | None = None
        self._last_chosen_placement_key: tuple | None = None
        self.last_decision_trace: DecisionTrace | None = None
        self.last_decision_diagnostics: dict | None = None
        self.last_rollout_lead: float | None = None
        self.decision_index = 0
        self.root_playout_trials = 0
        self.cumulative_depth2_trials_full = 0
        self.cumulative_depth2_trials_fallback_depth1 = 0
        self.cumulative_depth2_cap_hits = 0
        self.cumulative_move_stability_rounds = 0
        self.cumulative_move_stability_leader_changes = 0
        self.cumulative_move_stability_early_stops = 0
        self.cumulative_effective_caps_ms: list[float] = []
        self.cumulative_rollout_elapsed_ms = 0.0
        self.cumulative_root_gen_seconds_by_decision: list[float] = []
        self.cumulative_root_movegen_ms_by_decision: list[float] = []
        self.cumulative_native_search_call_ms_by_decision: list[float] = []
        self.cumulative_full_decision_wall_ms_by_decision: list[float] = []
        self.cumulative_rollout_depths: list[int] = []
        self.cumulative_exact_endgame_solves = 0
        self.cumulative_exact_endgame_nodes = 0
        self.cumulative_exact_endgame_seconds = 0.0
        self.cumulative_exact_endgame_win_certificate_attempts = 0
        self.cumulative_exact_endgame_win_certificate_solves = 0
        self.cumulative_exact_endgame_win_certificate_nodes = 0
        self.cumulative_exact_endgame_win_certificate_seconds = 0.0
        self.cumulative_posterior_updates = 0
        self.cumulative_posterior_fallbacks = 0
        self.cumulative_posterior_particles = 0
        self.cumulative_posterior_choice_survivors = 0
        self.cumulative_bingo_extension_trials = 0
        self.cumulative_bingo_threat_tests = 0
        self.cumulative_bingo_threats_found = 0
        self.cumulative_bingo_threat_extension_trials = 0
        self.cumulative_bingo_threats_closed = 0
        self.cumulative_bingo_threat_opponent_bingos = 0
        self.cumulative_lead_flip_extension_trials = 0
        self.cumulative_cross_mask_entries_updated = 0
        self.cumulative_movegen_contexts_built = 0
        self.cumulative_movegen_contexts_reused = 0
        self.cumulative_movegen_deadline_interruptions = 0
        self.cumulative_peg1_preendgame_finalists = 0
        self.cumulative_peg1_preendgame_worlds_completed = 0
        self.cumulative_peg1_preendgame_nodes = 0
        self.cumulative_peg1_preendgame_terminal_leaves = 0
        self.cumulative_peg1_preendgame_greedy_leaves = 0
        self.cumulative_peg1_preendgame_fallbacks = 0
        self.cumulative_peg1_preendgame_elapsed_ms = 0.0
        self.cumulative_peg1_preendgame_stage0_ranks: list[list[int]] = []
        self.cumulative_peg1_iterative_tt_stage0_candidates = 0
        self.cumulative_peg1_iterative_tt_stage0_worlds_per_candidate = 0
        self.cumulative_peg1_iterative_tt_probes = 0
        self.cumulative_peg1_iterative_tt_hits = 0
        self.cumulative_peg1_iterative_tt_cutoffs = 0
        self.cumulative_peg1_iterative_tt_cross_world_probes = 0
        self.cumulative_peg1_iterative_tt_cross_world_hits = 0
        self.cumulative_peg1_iterative_tt_max_completed_depth = 0
        self.cumulative_peg1_lmr_reductions = 0
        self.cumulative_peg1_lmr_researches = 0
        self.cumulative_peg1_aspiration_fail_low = 0
        self.cumulative_peg1_aspiration_fail_high = 0
        self.cumulative_peg1_aspiration_researches = 0
        self.cumulative_peg1_pvs_scouts = 0
        self.cumulative_peg1_pvs_researches = 0
        self.cumulative_peg1_bstar_expansions = 0
        self.cumulative_peg1_bstar_bound_updates = 0
        self.cumulative_peg1_bstar_proof_terminations = 0
        self.cumulative_peg1_bstar_invalid_intervals = 0
        self.cumulative_board_bingo_probabilities: list[list[float]] = []
        self.cumulative_board_bingo_support_fallbacks = 0
        self.cumulative_board_bingo_stratum_trials = 0
        self.cumulative_rave_shared_roots = 0
        self.cumulative_rave_shared_samples = 0
        self.cumulative_rave_adjustment_sum = 0.0
        self.cumulative_rave_adjustment_decisions = 0
        self.cumulative_parallel_worker_jobs: list[int] = []
        self.cumulative_parallel_root_visits = [0] * 12
        self.cumulative_parallel_root_peak_in_flight = 0
        self.cumulative_rack_point_cv_samples = 0
        self.cumulative_rack_point_cv_raw_variance_weighted = 0.0
        self.cumulative_rack_point_cv_adjusted_variance_weighted = 0.0
        self.cumulative_rack_point_cv_covariance_weighted = 0.0
        self.cumulative_antithetic_pair_count = 0
        self.cumulative_antithetic_covariance_sum = 0.0
        self.cumulative_antithetic_correlation_sum = 0.0
        self.cumulative_antithetic_pair_decisions = 0
        self.cumulative_full_game_rollouts_completed = 0
        self.cumulative_full_game_rollouts_incomplete = 0
        self.cumulative_full_game_rollout_decisions = 0
        self.cumulative_full_game_rollouts_won = 0
        self.cumulative_full_game_rollout_spread_sum = 0.0
        self.cumulative_full_game_rollout_elapsed_ms = 0.0
        self.cumulative_terminal_rollout_decisions = 0
        self.cumulative_terminal_rollout_worlds_completed = 0
        self.cumulative_terminal_rollout_fallback_count = 0
        self.cumulative_terminal_rollout_elapsed_ms = 0.0
        self.cumulative_bagless_wdl_certification_decisions = 0
        self.cumulative_bagless_wdl_certification_attempts = 0
        self.cumulative_bagless_wdl_certification_completions = 0
        self.cumulative_bagless_wdl_certification_changed = 0
        self.cumulative_bagless_wdl_certification_elapsed_ms = 0.0
        self.cumulative_exact_small_bag_decisions = 0
        self.cumulative_exact_small_bag_worlds = 0
        self.cumulative_exact_small_bag_candidates = 0
        self.cumulative_exact_small_bag_score_guard_overrides = 0
        self.cumulative_exact_small_bag_selected_not_equity_top = 0
        self.cumulative_exact_small_bag_elapsed_ms = 0.0
        self.cumulative_early_rack_board_trajectory_decisions = 0
        self.cumulative_early_rack_board_trajectory_aborted = 0
        self.cumulative_early_rack_board_trajectory_worlds = 0
        self.cumulative_early_rack_board_trajectory_candidates = 0
        self.cumulative_early_rack_board_trajectory_score_guard_overrides = 0
        self.cumulative_early_rack_board_trajectory_selected_not_equity_top = 0
        self.cumulative_early_rack_board_trajectory_elapsed_ms = 0.0
        self.cumulative_early_same_rack_correction_eligible = 0
        self.cumulative_early_same_rack_correction_active = 0
        self.cumulative_early_same_rack_correction_aborted = 0
        self.cumulative_early_same_rack_correction_worlds = 0
        self.cumulative_early_same_rack_correction_candidates = 0
        self.cumulative_early_same_rack_correction_score_guard_overrides = 0
        self.cumulative_early_same_rack_correction_changed_vs_base = 0
        self.cumulative_early_same_rack_correction_selected_not_equity_top = 0
        self.cumulative_early_same_rack_correction_elapsed_ms = 0.0
        self.cumulative_learned_guard_disagreements = 0
        self.cumulative_learned_guard_overrides = 0
        self.cumulative_learned_guard_fallbacks = 0
        self.cumulative_learned_guard_elapsed_ms = 0.0
        self.cumulative_counter_exposure_active_decisions = 0
        self.cumulative_counter_exposure_reply_trials = 0
        self.cumulative_counter_exposure_reply_switches = 0
        self.cumulative_counter_exposure_root_comparisons = 0
        self.cumulative_counter_exposure_root_switches = 0
        self.cumulative_counter_exposure_counter_racks = 0
        self.cumulative_counter_exposure_elapsed_ms = 0.0
        self.cumulative_counter_exposure_fallbacks = 0
        self.cumulative_bingo_access_eligible = 0
        self.cumulative_bingo_access_active = 0
        self.cumulative_bingo_access_fallbacks = 0
        self.cumulative_bingo_access_candidates = 0
        self.cumulative_bingo_access_instances = 0
        self.cumulative_bingo_access_worlds = 0
        self.cumulative_bingo_access_draws_per_world = 0
        self.cumulative_bingo_access_draw_samples = 0
        self.cumulative_bingo_access_changed_vs_native = 0
        self.cumulative_bingo_access_selected_not_equity_top = 0
        self.cumulative_bingo_access_score_guard_overrides = 0
        self.cumulative_bingo_access_selected_residual_sum = 0.0
        self.cumulative_bingo_access_elapsed_ms = 0.0
        self.cumulative_realized_bingos = 0
        self.cumulative_mlmc_eligible = 0
        self.cumulative_mlmc_active = 0
        self.cumulative_mlmc_fallbacks = 0
        self.cumulative_mlmc_candidates = 0
        self.cumulative_mlmc_instances = 0
        self.cumulative_mlmc_level1_worlds = 0
        self.cumulative_mlmc_level2_worlds = 0
        self.cumulative_mlmc_changed_vs_native = 0
        self.cumulative_mlmc_selected_not_equity_top = 0
        self.cumulative_mlmc_score_guard_overrides = 0
        self.cumulative_mlmc_selected_value_sum = 0.0
        self.cumulative_mlmc_level1_ms = 0.0
        self.cumulative_mlmc_level2_ms = 0.0
        self.cumulative_mlmc_elapsed_ms = 0.0
        self.cumulative_a101_eligible = 0
        self.cumulative_a101_active = 0
        self.cumulative_a101_fallbacks = 0
        self.cumulative_a101_candidates = 0
        self.cumulative_a101_changed_vs_native = 0
        self.cumulative_a101_selected_not_equity_top = 0
        self.cumulative_a101_score_guard_overrides = 0
        self.cumulative_a101_selected_model_score_sum = 0.0
        self.cumulative_a101_elapsed_ms = 0.0
        self.cumulative_a102_eligible = 0
        self.cumulative_a102_active = 0
        self.cumulative_a102_fallbacks = 0
        self.cumulative_a102_candidates = 0
        self.cumulative_a102_changed_vs_native = 0
        self.cumulative_a102_selected_not_equity_top = 0
        self.cumulative_a102_score_guard_overrides = 0
        self.cumulative_a102_selected_model_score_sum = 0.0
        self.cumulative_a102_elapsed_ms = 0.0
        self.cumulative_a104_eligible = 0
        self.cumulative_a104_active = 0
        self.cumulative_a104_fallbacks = 0
        self.cumulative_a104_candidates = 0
        self.cumulative_a104_changed_vs_native = 0
        self.cumulative_a104_selected_not_equity_top = 0
        self.cumulative_a104_score_guard_overrides = 0
        self.cumulative_a104_selected_model_score_sum = 0.0
        self.cumulative_a104_elapsed_ms = 0.0
        self.cumulative_a105_eligible = 0
        self.cumulative_a105_active = 0
        self.cumulative_a105_fallbacks = 0
        self.cumulative_a105_candidates = 0
        self.cumulative_a105_changed_vs_native = 0
        self.cumulative_a105_selected_not_equity_top = 0
        self.cumulative_a105_score_guard_overrides = 0
        self.cumulative_a105_selected_model_score_sum = 0.0
        self.cumulative_a105_elapsed_ms = 0.0
        self.cumulative_a106_eligible = 0
        self.cumulative_a106_active = 0
        self.cumulative_a106_fallbacks = 0
        self.cumulative_a106_candidates = 0
        self.cumulative_a106_changed_vs_native = 0
        self.cumulative_a106_selected_not_equity_top = 0
        self.cumulative_a106_score_guard_overrides = 0
        self.cumulative_a106_selected_model_score_sum = 0.0
        self.cumulative_a106_elapsed_ms = 0.0
        self.cumulative_a107_eligible = 0
        self.cumulative_a107_active = 0
        self.cumulative_a107_fallbacks = 0
        self.cumulative_a107_candidates = 0
        self.cumulative_a107_changed_vs_native = 0
        self.cumulative_a107_selected_not_equity_top = 0
        self.cumulative_a107_score_guard_overrides = 0
        self.cumulative_a107_selected_model_score_sum = 0.0
        self.cumulative_a107_elapsed_ms = 0.0
        self.cumulative_a133_eligible = 0
        self.cumulative_a133_active = 0
        self.cumulative_a133_fallbacks = 0
        self.cumulative_a133_candidates = 0
        self.cumulative_a133_changed_vs_native = 0
        self.cumulative_a133_selected_not_equity_top = 0
        self.cumulative_a133_score_guard_overrides = 0
        self.cumulative_a133_selected_model_score_sum = 0.0
        self.cumulative_a133_elapsed_ms = 0.0
        self.cumulative_a141_eligible = 0
        self.cumulative_a141_active = 0
        self.cumulative_a141_fallbacks = 0
        self.cumulative_a141_candidates = 0
        self.cumulative_a141_changed_vs_native = 0
        self.cumulative_a141_selected_not_equity_top = 0
        self.cumulative_a141_score_guard_overrides = 0
        self.cumulative_a141_selected_model_score_sum = 0.0
        self.cumulative_a141_elapsed_ms = 0.0
        self.cumulative_value104_eligible = 0
        self.cumulative_value104_active = 0
        self.cumulative_value104_fallbacks = 0
        self.cumulative_value104_candidates = 0
        self.cumulative_value104_changed_vs_native = 0
        self.cumulative_value104_selected_not_equity_top = 0
        self.cumulative_value104_score_guard_overrides = 0
        self.cumulative_value104_selected_model_score_sum = 0.0
        self.cumulative_value104_elapsed_ms = 0.0
        self.cumulative_recovery111_eligible = 0
        self.cumulative_recovery111_active = 0
        self.cumulative_recovery111_fallbacks = 0
        self.cumulative_recovery111_candidates = 0
        self.cumulative_recovery111_changed_vs_native = 0
        self.cumulative_recovery111_selected_not_equity_top = 0
        self.cumulative_recovery111_score_guard_overrides = 0
        self.cumulative_recovery111_selected_model_score_sum = 0.0
        self.cumulative_recovery111_elapsed_ms = 0.0
        self.cumulative_value109_eligible = 0
        self.cumulative_value109_active = 0
        self.cumulative_value109_fallbacks = 0
        self.cumulative_value109_candidates = 0
        self.cumulative_value109_changed_vs_native = 0
        self.cumulative_value109_selected_not_equity_top = 0
        self.cumulative_value109_score_guard_overrides = 0
        self.cumulative_value109_selected_model_score_sum = 0.0
        self.cumulative_value109_elapsed_ms = 0.0
        self.cumulative_recovery112_eligible = 0
        self.cumulative_recovery112_active = 0
        self.cumulative_recovery112_fallbacks = 0
        self.cumulative_recovery112_candidates = 0
        self.cumulative_recovery112_changed_vs_native = 0
        self.cumulative_recovery112_selected_not_equity_top = 0
        self.cumulative_recovery112_score_guard_overrides = 0
        self.cumulative_recovery112_selected_model_score_sum = 0.0
        self.cumulative_recovery112_elapsed_ms = 0.0
        self.cumulative_g01_eligible = 0
        self.cumulative_g01_active = 0
        self.cumulative_g01_fallbacks = 0
        self.cumulative_g01_other_available = 0
        self.cumulative_g01_distinct_boards = 0
        self.cumulative_g01_switched = 0
        self.cumulative_g01_incumbent_reply_mean_sum = 0.0
        self.cumulative_g01_selected_reply_mean_sum = 0.0
        self.cumulative_g01_improvement_sum = 0.0
        self.cumulative_g01_shrunk_improvement_sum = 0.0
        self.cumulative_g01_rack_draws = 0
        self.cumulative_g01_elapsed_ms = 0.0
        self.cumulative_g01_opening_eligible = 0
        self.cumulative_g01_opening_switched = 0
        self.cumulative_g01_subsequent_eligible = 0
        self.cumulative_g01_subsequent_switched = 0
        self.cumulative_mccfr_iterations = 0
        self.cumulative_mccfr_response_visits = 0
        self.cumulative_mccfr_information_sets = 0
        self.cumulative_mccfr_fallback_decisions = 0
        self.cumulative_mccfr_entropy_sum = 0.0
        self.cumulative_mccfr_strategy_probabilities = [0.0] * 12
        self.cumulative_mccfr_strategy_decisions = 0
        self.cumulative_ismcts_iterations = 0
        self.cumulative_ismcts_response_visits = 0
        self.cumulative_ismcts_response_availability = 0
        self.cumulative_ismcts_information_sets = 0
        self.cumulative_ismcts_sampled_rack_worlds = 0
        self.cumulative_ismcts_fallback_decisions = 0
        self.cumulative_ismcts_entropy_sum = 0.0
        self.cumulative_ismcts_strategy_decisions = 0
        self.cumulative_ismcts_root_visits = [0] * 12
        self.cumulative_ismcts_root_value_sums = [0.0] * 12
        self.cumulative_despot_scenarios = 0
        self.cumulative_despot_observation_branches = 0
        self.cumulative_despot_merged_scenarios = 0
        self.cumulative_despot_policy_nodes = 0
        self.cumulative_despot_selected_policy_size = 0
        self.cumulative_despot_branch_penalty = 0.0
        self.cumulative_despot_candidate_coverage = [0] * 12
        self.cumulative_despot_bound_expansions = 0
        self.cumulative_despot_bound_updates = 0
        self.cumulative_despot_bound_prunes = 0
        self.cumulative_despot_bound_invalid = 0
        self.cumulative_despot_bound_lower_sum = 0.0
        self.cumulative_despot_bound_upper_sum = 0.0
        self.cumulative_despot_bound_gap_sum = 0.0
        self.cumulative_despot_bound_decisions = 0
        self.cumulative_despot_fidelity_decisions = 0
        self.cumulative_despot_policy_decisions = 0
        self.cumulative_depth2_candidate_visits: list[int] = []
        self.depth2_decision_budget_records: list[dict[str, object]] = []
        self.cumulative_gumbel_selected_roots = [0] * 16
        self.cumulative_gumbel_q_rank_sums = [0.0] * 12
        self.cumulative_gumbel_policy_decisions = 0
        self.cumulative_cvar_active_decisions = 0
        self.cumulative_cvar_eligible_candidates = 0
        self.cumulative_cvar_mean_fallback_decisions = 0
        self.cumulative_cvar_state_bands = {"lead": 0, "deficit": 0, "parity": 0}
        self.cumulative_cvar_lower_active_decisions = 0
        self.cumulative_cvar_upper_active_decisions = 0
        self.cumulative_imm_backup_active_decisions = 0
        self.cumulative_imm_backup_fallback_decisions = 0
        self.cumulative_imm_backup_candidate_coverage = [0] * 12
        self.cumulative_imm_backup_legacy_sums = [0.0] * 12
        self.cumulative_imm_backup_heuristic_sums = [0.0] * 12
        self.cumulative_imm_backup_mixed_sums = [0.0] * 12
        self.cumulative_imm_backup_channel_decisions = 0
        self.max_depth2_active_roots = 0
        self.cumulative_posterior_ess_sum = 0.0
        self.cumulative_posterior_sampling_seconds = 0.0
        self.cumulative_decision_deadline_overrun_ms = 0.0
        self.cumulative_decision_deadline_overrun_count = 0
        self.cumulative_decision_deadline_overrun_gt100_count = 0
        self.max_decision_deadline_overrun_ms = 0.0
        self.cumulative_posterior_resampling_events = 0
        self.cumulative_posterior_proposal_normalizer = 0.0
        self.cumulative_posterior_valid_particles = 0
        self.cumulative_posterior_history_length = 0
        self.cumulative_posterior_fallback_reasons: dict[str, int] = {}
        self.cumulative_resample_move_attempted = 0
        self.cumulative_resample_move_accepted = 0
        self.cumulative_resample_move_unique_before_sum = 0
        self.cumulative_resample_move_unique_after_sum = 0
        self.cumulative_resample_move_ess_before_sum = 0.0
        self.cumulative_resample_move_ess_after_sum = 0.0
        self.cumulative_resample_move_complete_updates = 0
        self.cumulative_resample_move_updates = 0
        self.cumulative_draw_conditioned_updates = 0
        self.cumulative_draw_conditioned_full_updates = 0
        self._persistent_rack_particles = None
        self._persistent_rack_history_length = 0
        self._belief_previous_view: PublicView | None = None
        self._belief_previous_move: Move | None = None
        self._current_rack_posterior: RackPosterior | None = None
        self.cumulative_phase_posterior_t3 = 0
        self.cumulative_phase_posterior_t6 = 0
        self.last_stats: SearchStats | None = None

    @staticmethod
    def _remaining_decision_budget_ms(
        configured_cap_ms: float,
        deadline_ms: float | None,
        elapsed_ms: float,
        reserve_ms: float = 0.0,
    ) -> float:
        if deadline_ms is None:
            return max(0.0, float(configured_cap_ms))
        return max(
            0.0,
            min(
                float(configured_cap_ms),
                float(deadline_ms) - max(0.0, float(elapsed_ms)) - max(0.0, float(reserve_ms)),
            ),
        )

    def _accumulate_decision_stats(self, stats: SearchStats) -> None:
        self.root_playout_trials += stats.root_playout_trials
        if stats.depth2_candidate_visits:
            visits = [int(value) for value in stats.depth2_candidate_visits]
            self.depth2_decision_budget_records.append(
                {
                    "allocator": self.search_depth2_allocator,
                    "root_count": len(visits),
                    "eligible": len(visits) == 12,
                    "allocator_active": (
                        len(stats.depth2_candidate_root_ids) == 12
                        and len(visits) == 12
                        and sum(visits) == 96
                        if self.search_depth2_allocator in (
                            "parallel_paired_sequential_halving", "parallel_uniform_fixed12"
                        )
                        else None
                    ),
                    "root_ids": list(stats.depth2_candidate_root_ids),
                    "candidate_visits": visits,
                    "candidate_trial_elapsed_ns": [
                        list(values) for values in stats.depth2_candidate_trial_elapsed_ns
                    ],
                    "parallel_root_visits": list(stats.parallel_root_visits),
                    "parallel_worker_jobs": list(stats.parallel_worker_jobs),
                    "parallel_root_peak_in_flight": int(stats.parallel_root_peak_in_flight),
                    "requested_calls": sum(visits),
                    "completed_full_calls": int(stats.depth2_trials_full),
                    "fallback_calls": int(stats.depth2_trials_fallback_depth1),
                    "cap_hit": bool(stats.depth2_cap_hit),
                    "decision_ms": round(float(stats.rollout_elapsed_ms), 3),
                }
            )
        self.cumulative_cvar_active_decisions += int(stats.cvar_active)
        self.cumulative_cvar_eligible_candidates += int(stats.cvar_eligible_candidates)
        self.cumulative_cvar_mean_fallback_decisions += int(stats.cvar_mean_fallback)
        if stats.cvar_state_band == 1:
            self.cumulative_cvar_state_bands["lead"] += 1
        elif stats.cvar_state_band == -1:
            self.cumulative_cvar_state_bands["deficit"] += 1
        elif stats.cvar_state_band == 2:
            self.cumulative_cvar_state_bands["parity"] += 1
        self.cumulative_cvar_lower_active_decisions += int(stats.cvar_lower_active)
        self.cumulative_cvar_upper_active_decisions += int(stats.cvar_upper_active)
        self.cumulative_imm_backup_active_decisions += int(stats.imm_backup_active)
        self.cumulative_imm_backup_fallback_decisions += int(stats.imm_backup_fallback)
        for index, coverage in enumerate(stats.imm_backup_candidate_coverage[:12]):
            self.cumulative_imm_backup_candidate_coverage[index] += int(coverage)
        if stats.imm_backup_legacy_means:
            for index, value in enumerate(stats.imm_backup_legacy_means[:12]):
                self.cumulative_imm_backup_legacy_sums[index] += float(value)
            for index, value in enumerate(stats.imm_backup_heuristic_means[:12]):
                self.cumulative_imm_backup_heuristic_sums[index] += float(value)
            for index, value in enumerate(stats.imm_backup_mixed_means[:12]):
                self.cumulative_imm_backup_mixed_sums[index] += float(value)
            self.cumulative_imm_backup_channel_decisions += 1
        self.cumulative_depth2_trials_full += stats.depth2_trials_full
        self.cumulative_depth2_trials_fallback_depth1 += stats.depth2_trials_fallback_depth1
        self.cumulative_move_stability_rounds += stats.move_stability_rounds
        self.cumulative_move_stability_leader_changes += stats.move_stability_leader_changes
        self.cumulative_move_stability_early_stops += int(stats.move_stability_early_stop)
        if stats.depth2_effective_cap_ms > 0.0:
            self.cumulative_effective_caps_ms.append(stats.depth2_effective_cap_ms)
        if stats.depth2_cap_hit:
            self.cumulative_depth2_cap_hits += 1
        self.cumulative_rollout_elapsed_ms += stats.rollout_elapsed_ms
        self.cumulative_root_gen_seconds_by_decision.append(float(stats.root_gen_seconds))
        self.cumulative_exact_endgame_solves += stats.exact_solves
        self.cumulative_exact_endgame_nodes += stats.exact_nodes
        self.cumulative_exact_endgame_seconds += stats.exact_seconds
        self.cumulative_exact_endgame_win_certificate_attempts += int(
            stats.exact_win_certificate_attempted
        )
        self.cumulative_exact_endgame_win_certificate_solves += int(
            stats.exact_win_certificate_completed
        )
        self.cumulative_exact_endgame_win_certificate_nodes += stats.exact_win_certificate_nodes
        self.cumulative_exact_endgame_win_certificate_seconds += (
            stats.exact_win_certificate_seconds
        )
        self.cumulative_posterior_particles += stats.posterior_particles
        self.cumulative_posterior_choice_survivors += stats.posterior_choice_survivors
        self.cumulative_bingo_extension_trials += stats.depth2_bingo_extension_trials
        self.cumulative_bingo_threat_tests += stats.bingo_threat_tests
        self.cumulative_bingo_threats_found += stats.bingo_threats_found
        self.cumulative_bingo_threat_extension_trials += stats.bingo_threat_extension_trials
        self.cumulative_bingo_threats_closed += stats.bingo_threats_closed
        self.cumulative_bingo_threat_opponent_bingos += stats.bingo_threat_opponent_bingos
        self.cumulative_lead_flip_extension_trials += stats.lead_flip_extension_trials
        self.cumulative_cross_mask_entries_updated += stats.depth2_cross_mask_entries_updated
        self.cumulative_movegen_contexts_built += stats.depth2_movegen_contexts_built
        self.cumulative_movegen_contexts_reused += stats.depth2_movegen_contexts_reused
        self.cumulative_movegen_deadline_interruptions += int(
            stats.movegen_deadline_interrupted
        )
        self.cumulative_peg1_preendgame_finalists += stats.peg1_preendgame_finalists
        self.cumulative_peg1_preendgame_worlds_completed += stats.peg1_preendgame_worlds_completed
        self.cumulative_peg1_preendgame_nodes += stats.peg1_preendgame_nodes
        self.cumulative_peg1_preendgame_terminal_leaves += stats.peg1_preendgame_terminal_leaves
        self.cumulative_peg1_preendgame_greedy_leaves += stats.peg1_preendgame_greedy_leaves
        self.cumulative_peg1_preendgame_fallbacks += int(stats.peg1_preendgame_fallback)
        self.cumulative_peg1_preendgame_elapsed_ms += stats.peg1_preendgame_elapsed_ms
        if stats.peg1_preendgame_stage0_ranks:
            self.cumulative_peg1_preendgame_stage0_ranks.append(
                list(stats.peg1_preendgame_stage0_ranks)
            )
        self.cumulative_peg1_iterative_tt_stage0_candidates += stats.peg1_iterative_tt_stage0_candidates
        self.cumulative_peg1_iterative_tt_stage0_worlds_per_candidate = max(
            self.cumulative_peg1_iterative_tt_stage0_worlds_per_candidate,
            stats.peg1_iterative_tt_stage0_worlds_per_candidate,
        )
        self.cumulative_peg1_iterative_tt_probes += stats.peg1_iterative_tt_probes
        self.cumulative_peg1_iterative_tt_hits += stats.peg1_iterative_tt_hits
        self.cumulative_peg1_iterative_tt_cutoffs += stats.peg1_iterative_tt_cutoffs
        self.cumulative_peg1_iterative_tt_cross_world_probes += stats.peg1_iterative_tt_cross_world_probes
        self.cumulative_peg1_iterative_tt_cross_world_hits += stats.peg1_iterative_tt_cross_world_hits
        self.cumulative_peg1_iterative_tt_max_completed_depth = max(
            self.cumulative_peg1_iterative_tt_max_completed_depth,
            stats.peg1_iterative_tt_max_completed_depth,
        )
        self.cumulative_peg1_lmr_reductions += stats.peg1_lmr_reductions
        self.cumulative_peg1_lmr_researches += stats.peg1_lmr_researches
        self.cumulative_peg1_aspiration_fail_low += stats.peg1_aspiration_fail_low
        self.cumulative_peg1_aspiration_fail_high += stats.peg1_aspiration_fail_high
        self.cumulative_peg1_aspiration_researches += stats.peg1_aspiration_researches
        self.cumulative_peg1_pvs_scouts += stats.peg1_pvs_scouts
        self.cumulative_peg1_pvs_researches += stats.peg1_pvs_researches
        self.cumulative_peg1_bstar_expansions += stats.peg1_bstar_expansions
        self.cumulative_peg1_bstar_bound_updates += stats.peg1_bstar_bound_updates
        self.cumulative_peg1_bstar_proof_terminations += stats.peg1_bstar_proof_terminations
        self.cumulative_peg1_bstar_invalid_intervals += stats.peg1_bstar_invalid_intervals
        if stats.board_bingo_probabilities:
            self.cumulative_board_bingo_probabilities.append(list(stats.board_bingo_probabilities))
        self.cumulative_board_bingo_support_fallbacks += stats.board_bingo_support_fallbacks
        self.cumulative_board_bingo_stratum_trials += stats.board_bingo_stratum_trials
        self.cumulative_rave_shared_roots += stats.rave_shared_roots
        self.cumulative_rave_shared_samples += stats.rave_shared_samples
        if stats.rave_shared_roots > 0:
            self.cumulative_rave_adjustment_sum += stats.rave_mean_abs_adjustment
            self.cumulative_rave_adjustment_decisions += 1
        if len(self.cumulative_parallel_worker_jobs) < len(stats.parallel_worker_jobs):
            self.cumulative_parallel_worker_jobs.extend(
                [0] * (len(stats.parallel_worker_jobs) - len(self.cumulative_parallel_worker_jobs))
            )
        for index, jobs in enumerate(stats.parallel_worker_jobs):
            self.cumulative_parallel_worker_jobs[index] += int(jobs)
        for index, visits in enumerate(stats.parallel_root_visits[:12]):
            self.cumulative_parallel_root_visits[index] += int(visits)
        self.cumulative_parallel_root_peak_in_flight = max(
            self.cumulative_parallel_root_peak_in_flight, int(stats.parallel_root_peak_in_flight)
        )
        cv_samples = int(stats.rack_point_cv_samples)
        self.cumulative_rack_point_cv_samples += cv_samples
        self.cumulative_rack_point_cv_raw_variance_weighted += stats.rack_point_cv_raw_variance * cv_samples
        self.cumulative_rack_point_cv_adjusted_variance_weighted += stats.rack_point_cv_adjusted_variance * cv_samples
        self.cumulative_rack_point_cv_covariance_weighted += stats.rack_point_cv_covariance * cv_samples
        if stats.antithetic_pair_count > 0:
            self.cumulative_antithetic_pair_count += stats.antithetic_pair_count
            self.cumulative_antithetic_covariance_sum += stats.antithetic_pair_covariance
            self.cumulative_antithetic_correlation_sum += stats.antithetic_pair_correlation
            self.cumulative_antithetic_pair_decisions += 1
        self.cumulative_full_game_rollouts_completed += stats.full_game_rollouts_completed
        self.cumulative_full_game_rollouts_incomplete += stats.full_game_rollouts_incomplete
        self.cumulative_full_game_rollout_decisions += stats.full_game_rollout_decisions
        self.cumulative_full_game_rollouts_won += stats.full_game_rollouts_won
        self.cumulative_full_game_rollout_spread_sum += stats.full_game_rollout_spread_sum
        self.cumulative_full_game_rollout_elapsed_ms += stats.full_game_rollout_elapsed_ms
        self.cumulative_terminal_rollout_decisions += int(stats.terminal_rollout_active)
        self.cumulative_terminal_rollout_worlds_completed += stats.terminal_rollout_worlds_completed
        self.cumulative_terminal_rollout_fallback_count += int(stats.terminal_rollout_fallback)
        self.cumulative_terminal_rollout_elapsed_ms += stats.terminal_rollout_elapsed_ms
        self.cumulative_bagless_wdl_certification_decisions += int(
            stats.bagless_wdl_certification_active
        )
        self.cumulative_bagless_wdl_certification_attempts += int(
            stats.bagless_wdl_certification_attempts
        )
        self.cumulative_bagless_wdl_certification_completions += int(
            stats.bagless_wdl_certification_completions
        )
        self.cumulative_bagless_wdl_certification_changed += int(
            stats.bagless_wdl_certification_selected_changed
        )
        self.cumulative_bagless_wdl_certification_elapsed_ms += (
            stats.bagless_wdl_certification_elapsed_ms
        )
        self.cumulative_exact_small_bag_decisions += int(
            stats.exact_small_bag_active
        )
        self.cumulative_exact_small_bag_worlds += int(stats.exact_small_bag_worlds)
        self.cumulative_exact_small_bag_candidates += int(
            stats.exact_small_bag_candidates
        )
        self.cumulative_exact_small_bag_score_guard_overrides += int(
            stats.exact_small_bag_score_guard_overrides
        )
        self.cumulative_exact_small_bag_selected_not_equity_top += int(
            stats.exact_small_bag_selected_not_equity_top
        )
        self.cumulative_exact_small_bag_elapsed_ms += (
            stats.exact_small_bag_elapsed_ms
        )
        self.cumulative_early_rack_board_trajectory_decisions += int(
            stats.early_rack_board_trajectory_active
        )
        self.cumulative_early_rack_board_trajectory_aborted += int(
            stats.early_rack_board_trajectory_aborted
        )
        self.cumulative_early_rack_board_trajectory_worlds += int(
            stats.early_rack_board_trajectory_worlds
        )
        self.cumulative_early_rack_board_trajectory_candidates += int(
            stats.early_rack_board_trajectory_candidates
        )
        self.cumulative_early_rack_board_trajectory_score_guard_overrides += int(
            stats.early_rack_board_trajectory_score_guard_overrides
        )
        self.cumulative_early_rack_board_trajectory_selected_not_equity_top += int(
            stats.early_rack_board_trajectory_selected_not_equity_top
        )
        self.cumulative_early_rack_board_trajectory_elapsed_ms += (
            stats.early_rack_board_trajectory_elapsed_ms
        )
        self.cumulative_early_same_rack_correction_eligible += int(
            stats.early_same_rack_correction_eligible
        )
        self.cumulative_early_same_rack_correction_active += int(
            stats.early_same_rack_correction_active
        )
        self.cumulative_early_same_rack_correction_aborted += int(
            stats.early_same_rack_correction_aborted
        )
        self.cumulative_early_same_rack_correction_worlds += int(
            stats.early_same_rack_correction_worlds
        )
        self.cumulative_early_same_rack_correction_candidates += int(
            stats.early_same_rack_correction_candidates
        )
        self.cumulative_early_same_rack_correction_score_guard_overrides += int(
            stats.early_same_rack_correction_score_guard_overrides
        )
        self.cumulative_early_same_rack_correction_changed_vs_base += int(
            stats.early_same_rack_correction_changed_vs_base
        )
        self.cumulative_early_same_rack_correction_selected_not_equity_top += int(
            stats.early_same_rack_correction_selected_not_equity_top
        )
        self.cumulative_early_same_rack_correction_elapsed_ms += (
            stats.early_same_rack_correction_elapsed_ms
        )
        self.cumulative_learned_guard_disagreements += int(
            stats.learned_guard_disagreement
        )
        self.cumulative_learned_guard_overrides += int(stats.learned_guard_override)
        self.cumulative_learned_guard_fallbacks += int(stats.learned_guard_fallback)
        self.cumulative_learned_guard_elapsed_ms += stats.learned_guard_elapsed_ms
        self.cumulative_counter_exposure_active_decisions += int(
            stats.counter_exposure_active
        )
        self.cumulative_counter_exposure_reply_trials += int(
            stats.counter_exposure_reply_trials
        )
        self.cumulative_counter_exposure_reply_switches += int(
            stats.counter_exposure_reply_switches
        )
        self.cumulative_counter_exposure_root_comparisons += int(
            stats.counter_exposure_root_comparisons
        )
        self.cumulative_counter_exposure_root_switches += int(
            stats.counter_exposure_root_switches
        )
        self.cumulative_counter_exposure_counter_racks += int(
            stats.counter_exposure_counter_racks
        )
        self.cumulative_counter_exposure_elapsed_ms += (
            stats.counter_exposure_elapsed_ms
        )
        self.cumulative_counter_exposure_fallbacks += int(
            stats.counter_exposure_fallback
        )
        self.cumulative_bingo_access_eligible += int(stats.bingo_access_eligible)
        self.cumulative_bingo_access_active += int(stats.bingo_access_active)
        self.cumulative_bingo_access_fallbacks += int(stats.bingo_access_fallback)
        self.cumulative_bingo_access_candidates += int(stats.bingo_access_candidates)
        if stats.bingo_access_active:
            self.cumulative_bingo_access_instances += 1
            self.cumulative_bingo_access_worlds += int(stats.bingo_access_worlds)
            self.cumulative_bingo_access_draws_per_world += int(
                stats.bingo_access_draws_per_world
            )
            self.cumulative_bingo_access_draw_samples += int(
                stats.bingo_access_draw_samples
            )
            self.cumulative_bingo_access_changed_vs_native += int(
                stats.bingo_access_changed_vs_native
            )
            self.cumulative_bingo_access_selected_not_equity_top += int(
                stats.bingo_access_selected_not_equity_top
            )
            self.cumulative_bingo_access_score_guard_overrides += int(
                stats.bingo_access_score_guard_overrides
            )
            self.cumulative_bingo_access_selected_residual_sum += float(
                stats.bingo_access_selected_residual
            )
        self.cumulative_bingo_access_elapsed_ms += stats.bingo_access_elapsed_ms
        self.cumulative_mlmc_eligible += int(stats.mlmc_eligible)
        self.cumulative_mlmc_active += int(stats.mlmc_active)
        self.cumulative_mlmc_fallbacks += int(stats.mlmc_fallback)
        self.cumulative_mlmc_candidates += int(stats.mlmc_candidates)
        if stats.mlmc_active:
            self.cumulative_mlmc_instances += 1
            self.cumulative_mlmc_level1_worlds += int(stats.mlmc_level1_worlds)
            self.cumulative_mlmc_level2_worlds += int(stats.mlmc_level2_worlds)
            self.cumulative_mlmc_changed_vs_native += int(
                stats.mlmc_changed_vs_native
            )
            self.cumulative_mlmc_selected_not_equity_top += int(
                stats.mlmc_selected_not_equity_top
            )
            self.cumulative_mlmc_score_guard_overrides += int(
                stats.mlmc_score_guard_overrides
            )
            self.cumulative_mlmc_selected_value_sum += float(
                stats.mlmc_selected_value
            )
        self.cumulative_mlmc_level1_ms += stats.mlmc_level1_ms
        self.cumulative_mlmc_level2_ms += stats.mlmc_level2_ms
        self.cumulative_mlmc_elapsed_ms += stats.mlmc_elapsed_ms
        self.cumulative_a101_eligible += int(stats.a101_eligible)
        self.cumulative_a101_active += int(stats.a101_active)
        self.cumulative_a101_fallbacks += int(stats.a101_fallback)
        self.cumulative_a101_candidates += int(stats.a101_candidates)
        if stats.a101_active:
            self.cumulative_a101_changed_vs_native += int(
                stats.a101_changed_vs_native
            )
            self.cumulative_a101_selected_not_equity_top += int(
                stats.a101_selected_not_equity_top
            )
            self.cumulative_a101_score_guard_overrides += int(
                stats.a101_score_guard_overrides
            )
            self.cumulative_a101_selected_model_score_sum += float(
                stats.a101_selected_model_score
            )
        self.cumulative_a101_elapsed_ms += stats.a101_elapsed_ms
        self.cumulative_a102_eligible += int(stats.a102_eligible)
        self.cumulative_a102_active += int(stats.a102_active)
        self.cumulative_a102_fallbacks += int(stats.a102_fallback)
        self.cumulative_a102_candidates += int(stats.a102_candidates)
        if stats.a102_active:
            self.cumulative_a102_changed_vs_native += int(
                stats.a102_changed_vs_native
            )
            self.cumulative_a102_selected_not_equity_top += int(
                stats.a102_selected_not_equity_top
            )
            self.cumulative_a102_score_guard_overrides += int(
                stats.a102_score_guard_overrides
            )
            self.cumulative_a102_selected_model_score_sum += float(
                stats.a102_selected_model_score
            )
        self.cumulative_a102_elapsed_ms += stats.a102_elapsed_ms
        self.cumulative_a104_eligible += int(stats.a104_eligible)
        self.cumulative_a104_active += int(stats.a104_active)
        self.cumulative_a104_fallbacks += int(stats.a104_fallback)
        self.cumulative_a104_candidates += int(stats.a104_candidates)
        if stats.a104_active:
            self.cumulative_a104_changed_vs_native += int(
                stats.a104_changed_vs_native
            )
            self.cumulative_a104_selected_not_equity_top += int(
                stats.a104_selected_not_equity_top
            )
            self.cumulative_a104_score_guard_overrides += int(
                stats.a104_score_guard_overrides
            )
            self.cumulative_a104_selected_model_score_sum += float(
                stats.a104_selected_model_score
            )
        self.cumulative_a104_elapsed_ms += stats.a104_elapsed_ms
        self.cumulative_a105_eligible += int(stats.a105_eligible)
        self.cumulative_a105_active += int(stats.a105_active)
        self.cumulative_a105_fallbacks += int(stats.a105_fallback)
        self.cumulative_a105_candidates += int(stats.a105_candidates)
        if stats.a105_active:
            self.cumulative_a105_changed_vs_native += int(
                stats.a105_changed_vs_native
            )
            self.cumulative_a105_selected_not_equity_top += int(
                stats.a105_selected_not_equity_top
            )
            self.cumulative_a105_score_guard_overrides += int(
                stats.a105_score_guard_overrides
            )
            self.cumulative_a105_selected_model_score_sum += float(
                stats.a105_selected_model_score
            )
        self.cumulative_a105_elapsed_ms += stats.a105_elapsed_ms
        self.cumulative_a106_eligible += int(stats.a106_eligible)
        self.cumulative_a106_active += int(stats.a106_active)
        self.cumulative_a106_fallbacks += int(stats.a106_fallback)
        self.cumulative_a106_candidates += int(stats.a106_candidates)
        if stats.a106_active:
            self.cumulative_a106_changed_vs_native += int(
                stats.a106_changed_vs_native
            )
            self.cumulative_a106_selected_not_equity_top += int(
                stats.a106_selected_not_equity_top
            )
            self.cumulative_a106_score_guard_overrides += int(
                stats.a106_score_guard_overrides
            )
            self.cumulative_a106_selected_model_score_sum += float(
                stats.a106_selected_model_score
            )
        self.cumulative_a106_elapsed_ms += stats.a106_elapsed_ms
        self.cumulative_a107_eligible += int(stats.a107_eligible)
        self.cumulative_a107_active += int(stats.a107_active)
        self.cumulative_a107_fallbacks += int(stats.a107_fallback)
        self.cumulative_a107_candidates += int(stats.a107_candidates)
        if stats.a107_active:
            self.cumulative_a107_changed_vs_native += int(
                stats.a107_changed_vs_native
            )
            self.cumulative_a107_selected_not_equity_top += int(
                stats.a107_selected_not_equity_top
            )
            self.cumulative_a107_score_guard_overrides += int(
                stats.a107_score_guard_overrides
            )
            self.cumulative_a107_selected_model_score_sum += float(
                stats.a107_selected_model_score
            )
        self.cumulative_a107_elapsed_ms += stats.a107_elapsed_ms
        self.cumulative_a133_eligible += int(stats.a133_eligible)
        self.cumulative_a133_active += int(stats.a133_active)
        self.cumulative_a133_fallbacks += int(stats.a133_fallback)
        self.cumulative_a133_candidates += int(stats.a133_candidates)
        if stats.a133_active:
            self.cumulative_a133_changed_vs_native += int(
                stats.a133_changed_vs_native
            )
            self.cumulative_a133_selected_not_equity_top += int(
                stats.a133_selected_not_equity_top
            )
            self.cumulative_a133_score_guard_overrides += int(
                stats.a133_score_guard_overrides
            )
            self.cumulative_a133_selected_model_score_sum += float(
                stats.a133_selected_model_score
            )
        self.cumulative_a133_elapsed_ms += stats.a133_elapsed_ms
        self.cumulative_a141_eligible += int(stats.a141_eligible)
        self.cumulative_a141_active += int(stats.a141_active)
        self.cumulative_a141_fallbacks += int(stats.a141_fallback)
        self.cumulative_a141_candidates += int(stats.a141_candidates)
        if stats.a141_active:
            self.cumulative_a141_changed_vs_native += int(
                stats.a141_changed_vs_native
            )
            self.cumulative_a141_selected_not_equity_top += int(
                stats.a141_selected_not_equity_top
            )
            self.cumulative_a141_score_guard_overrides += int(
                stats.a141_score_guard_overrides
            )
            self.cumulative_a141_selected_model_score_sum += float(
                stats.a141_selected_model_score
            )
        self.cumulative_a141_elapsed_ms += stats.a141_elapsed_ms
        self.cumulative_value104_eligible += int(stats.value104_eligible)
        self.cumulative_value104_active += int(stats.value104_active)
        self.cumulative_value104_fallbacks += int(stats.value104_fallback)
        self.cumulative_value104_candidates += int(stats.value104_candidates)
        if stats.value104_active:
            self.cumulative_value104_changed_vs_native += int(
                stats.value104_changed_vs_native
            )
            self.cumulative_value104_selected_not_equity_top += int(
                stats.value104_selected_not_equity_top
            )
            self.cumulative_value104_score_guard_overrides += int(
                stats.value104_score_guard_overrides
            )
            self.cumulative_value104_selected_model_score_sum += float(
                stats.value104_selected_model_score
            )
        self.cumulative_value104_elapsed_ms += stats.value104_elapsed_ms
        self.cumulative_recovery111_eligible += int(stats.recovery111_eligible)
        self.cumulative_recovery111_active += int(stats.recovery111_active)
        self.cumulative_recovery111_fallbacks += int(stats.recovery111_fallback)
        self.cumulative_recovery111_candidates += int(stats.recovery111_candidates)
        if stats.recovery111_active:
            self.cumulative_recovery111_changed_vs_native += int(
                stats.recovery111_changed_vs_native
            )
            self.cumulative_recovery111_selected_not_equity_top += int(
                stats.recovery111_selected_not_equity_top
            )
            self.cumulative_recovery111_score_guard_overrides += int(
                stats.recovery111_score_guard_overrides
            )
            self.cumulative_recovery111_selected_model_score_sum += float(
                stats.recovery111_selected_model_score
            )
        self.cumulative_recovery111_elapsed_ms += stats.recovery111_elapsed_ms
        self.cumulative_value109_eligible += int(stats.value109_eligible)
        self.cumulative_value109_active += int(stats.value109_active)
        self.cumulative_value109_fallbacks += int(stats.value109_fallback)
        self.cumulative_value109_candidates += int(stats.value109_candidates)
        if stats.value109_active:
            self.cumulative_value109_changed_vs_native += int(
                stats.value109_changed_vs_native
            )
            self.cumulative_value109_selected_not_equity_top += int(
                stats.value109_selected_not_equity_top
            )
            self.cumulative_value109_score_guard_overrides += int(
                stats.value109_score_guard_overrides
            )
            self.cumulative_value109_selected_model_score_sum += float(
                stats.value109_selected_model_score
            )
        self.cumulative_value109_elapsed_ms += stats.value109_elapsed_ms
        self.cumulative_recovery112_eligible += int(stats.recovery112_eligible)
        self.cumulative_recovery112_active += int(stats.recovery112_active)
        self.cumulative_recovery112_fallbacks += int(stats.recovery112_fallback)
        self.cumulative_recovery112_candidates += int(stats.recovery112_candidates)
        if stats.recovery112_active:
            self.cumulative_recovery112_changed_vs_native += int(
                stats.recovery112_changed_vs_native
            )
            self.cumulative_recovery112_selected_not_equity_top += int(
                stats.recovery112_selected_not_equity_top
            )
            self.cumulative_recovery112_score_guard_overrides += int(
                stats.recovery112_score_guard_overrides
            )
            self.cumulative_recovery112_selected_model_score_sum += float(
                stats.recovery112_selected_model_score
            )
        self.cumulative_recovery112_elapsed_ms += stats.recovery112_elapsed_ms
        self.cumulative_g01_eligible += int(stats.g01_eligible)
        self.cumulative_g01_active += int(stats.g01_active)
        self.cumulative_g01_fallbacks += int(stats.g01_fallback)
        if stats.g01_active:
            self.cumulative_g01_other_available += int(stats.g01_other_available)
            self.cumulative_g01_distinct_boards += int(stats.g01_distinct_boards)
            self.cumulative_g01_switched += int(stats.g01_switched)
            self.cumulative_g01_incumbent_reply_mean_sum += float(
                stats.g01_incumbent_reply_mean
            )
            self.cumulative_g01_selected_reply_mean_sum += float(
                stats.g01_selected_reply_mean
            )
            self.cumulative_g01_improvement_sum += float(stats.g01_improvement)
            self.cumulative_g01_shrunk_improvement_sum += float(
                stats.g01_shrunk_improvement
            )
            self.cumulative_g01_rack_draws += int(stats.g01_rack_draws)
        self.cumulative_g01_elapsed_ms += stats.g01_elapsed_ms
        self.cumulative_g01_opening_eligible += int(stats.g01_opening_eligible)
        self.cumulative_g01_opening_switched += int(stats.g01_opening_switched)
        self.cumulative_g01_subsequent_eligible += int(
            stats.g01_subsequent_eligible
        )
        self.cumulative_g01_subsequent_switched += int(
            stats.g01_subsequent_switched
        )
        self.cumulative_mccfr_iterations += stats.mccfr_iterations
        self.cumulative_mccfr_response_visits += stats.mccfr_response_visits
        self.cumulative_mccfr_information_sets += stats.mccfr_information_sets
        self.cumulative_mccfr_fallback_decisions += int(stats.mccfr_fallback)
        if stats.mccfr_root_strategy:
            self.cumulative_mccfr_entropy_sum += stats.mccfr_root_entropy
            self.cumulative_mccfr_strategy_decisions += 1
            for index, probability in enumerate(stats.mccfr_root_strategy[:12]):
                self.cumulative_mccfr_strategy_probabilities[index] += probability
        if self.depth2_objective in ("despot", "despot_bound"):
            self.cumulative_despot_scenarios += stats.despot_scenarios
            self.cumulative_despot_observation_branches += stats.despot_observation_branches
            self.cumulative_despot_merged_scenarios += stats.despot_merged_scenarios
            self.cumulative_despot_policy_nodes += stats.despot_policy_nodes
            self.cumulative_despot_selected_policy_size += stats.despot_selected_policy_size
            self.cumulative_despot_branch_penalty += stats.despot_branch_penalty
            if self.depth2_objective == "despot_bound":
                self.cumulative_despot_bound_expansions += stats.despot_bound_expansions
                self.cumulative_despot_bound_updates += stats.despot_bound_updates
                self.cumulative_despot_bound_prunes += stats.despot_bound_prunes
                self.cumulative_despot_bound_invalid += stats.despot_bound_invalid
                self.cumulative_despot_bound_lower_sum += stats.despot_bound_lower
                self.cumulative_despot_bound_upper_sum += stats.despot_bound_upper
                self.cumulative_despot_bound_gap_sum += stats.despot_bound_gap
                self.cumulative_despot_bound_decisions += 1
            if stats.despot_scenarios or stats.despot_observation_branches:
                self.cumulative_despot_policy_decisions += 1
                if (
                    stats.despot_observation_branches >= 2
                    and sum(1 for count in stats.despot_candidate_coverage if count >= 16) >= 2
                ):
                    self.cumulative_despot_fidelity_decisions += 1
            for index, count in enumerate(stats.despot_candidate_coverage[:12]):
                self.cumulative_despot_candidate_coverage[index] += int(count)
        else:
            self.cumulative_ismcts_iterations += stats.ismcts_iterations
            self.cumulative_ismcts_response_visits += stats.ismcts_response_visits
            self.cumulative_ismcts_response_availability += stats.ismcts_response_availability
            self.cumulative_ismcts_information_sets += stats.ismcts_information_sets
            self.cumulative_ismcts_sampled_rack_worlds += stats.ismcts_sampled_rack_worlds
            self.cumulative_ismcts_fallback_decisions += int(stats.ismcts_fallback)
            if stats.ismcts_root_visits:
                self.cumulative_ismcts_entropy_sum += stats.ismcts_root_entropy
                self.cumulative_ismcts_strategy_decisions += 1
                for index, visits in enumerate(stats.ismcts_root_visits[:12]):
                    self.cumulative_ismcts_root_visits[index] += visits
                for index, value in enumerate(stats.ismcts_root_values[:12]):
                    self.cumulative_ismcts_root_value_sums[index] += value
        if stats.depth2_candidate_visits:
            if len(self.cumulative_depth2_candidate_visits) < len(stats.depth2_candidate_visits):
                self.cumulative_depth2_candidate_visits.extend(
                    [0] * (len(stats.depth2_candidate_visits) - len(self.cumulative_depth2_candidate_visits))
                )
            for index, visits in enumerate(stats.depth2_candidate_visits):
                self.cumulative_depth2_candidate_visits[index] += int(visits)
            self.max_depth2_active_roots = max(
                self.max_depth2_active_roots,
                sum(1 for visits in stats.depth2_candidate_visits if visits > 0),
            )
        if stats.gumbel_selected_roots:
            self.cumulative_gumbel_policy_decisions += 1
            for root_rank in stats.gumbel_selected_roots:
                if 1 <= root_rank <= len(self.cumulative_gumbel_selected_roots):
                    self.cumulative_gumbel_selected_roots[root_rank - 1] += 1
            for index, q_rank in enumerate(stats.gumbel_q_ranks[:12]):
                self.cumulative_gumbel_q_rank_sums[index] += float(q_rank)
        self.cumulative_posterior_ess_sum += stats.posterior_effective_sample_size
        self.cumulative_posterior_sampling_seconds += stats.posterior_sampling_seconds
        self.cumulative_posterior_resampling_events += stats.posterior_resampling_events
        self.cumulative_posterior_proposal_normalizer += stats.posterior_proposal_normalizer
        self.cumulative_posterior_valid_particles += stats.posterior_valid_particles
        self.cumulative_resample_move_attempted += stats.resample_move_attempted
        self.cumulative_resample_move_accepted += stats.resample_move_accepted
        self.cumulative_resample_move_unique_before_sum += stats.resample_move_unique_before
        self.cumulative_resample_move_unique_after_sum += stats.resample_move_unique_after
        self.cumulative_resample_move_ess_before_sum += stats.resample_move_ess_before
        self.cumulative_resample_move_ess_after_sum += stats.resample_move_ess_after
        self.cumulative_resample_move_complete_updates += int(stats.resample_move_complete)
        self.cumulative_resample_move_updates += int(stats.resample_move_eligible)
        self.cumulative_draw_conditioned_updates += int(stats.draw_conditioned_eligible)
        self.cumulative_draw_conditioned_full_updates += int(stats.draw_conditioned_full_update)
        self.cumulative_posterior_history_length = max(
            self.cumulative_posterior_history_length, stats.posterior_history_length
        )
        if stats.posterior_fallback_reason:
            reason = stats.posterior_fallback_reason
            self.cumulative_posterior_fallback_reasons[reason] = (
                self.cumulative_posterior_fallback_reasons.get(reason, 0) + 1
            )

    def _rust_rollout_eligible(self, *, ignore_decision_trace: bool = False) -> bool:
        pair_ok = not self.pair_trial_samples or self.rollout_depth in (1, 2, 4, 6)
        return (
            rust_engine_enabled()
            and self.rollout_depth in (1, 2, 4, 6)
            and (self.reply_eval not in ("equity_softmax_all", "equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream") or self.rollout_depth == 2)
            and pair_ok
            and not self.isolated_trial_sampling
            and not self.equity_reply_flip
            and self.reply_eval in ("max_score", "max_equity", "equity_softmax_all", "equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream")
            and (
                self.rollout_utility == "legacy"
                or (
                    self.rollout_utility == "max_equity_reply_legacy"
                    and self.reply_eval == "max_equity"
                )
            )
            and (
                self.reply_eval != "max_equity"
                or (
                    self.rollout_depth == 1
                    and not self.pair_trial_samples
                    and self.pair_trial_extra_roots == 0
                    and self.opponent_rack_model == "uniform"
                    and not self.endgame_aware_eval
                    and not self.pre_endgame_aware_eval
                    and not self.terminal_rollout_eval
                    and not self.bagless_horizon_endgame
                    and not self.bagless_wdl_certification
                    and self.exact_small_bag_enumeration_max == 0
                    and self.search_clock_policy == "flat"
                    and not self.isolated_trial_sampling
                )
            )
            and (ignore_decision_trace or not self.decision_trace or self.rollout_depth == 2)
            and self.candidate_pool in (
                "equity", "equity_score_union", "equity4_score8", "equity4_score8_budget96",
                "equity4_score8_capfill", "equity_score_union_capfill",
                "equity4_score8_fill12", "equity4_score4_fill8",
                "strategic_action_abstraction", "pareto_score_leave_exposure"
            )
        )

    def _inference_seconds(self, cap: float) -> float:
        if self.total_decision_deadline_ms is None or self._active_decision_started is None:
            return cap
        elapsed = 1000.0 * (time.perf_counter() - self._active_decision_started)
        return self._remaining_decision_budget_ms(
            1000.0 * cap, self.total_decision_deadline_ms, elapsed,
            self.search_decision_deadline_reserve_ms,
        ) / 1000.0

    def _prepare_posterior(self, view: PublicView) -> None:
        if self.opponent_rack_model == "draw_conditioned_observed_play":
            posterior_rng = random.Random(
                mix_seed(self._search_seed, self.decision_index, 0x0258)
            )
            self._current_rack_posterior = update_draw_conditioned_rack_posterior(
                self._belief_previous_view,
                self._belief_previous_move,
                view,
                rng=posterior_rng,
                particle_budget=128,
                temperature=6.0,
                inference_budget_seconds=self._inference_seconds(3.5),
            )
        elif self.opponent_rack_model == "resample_move_observed_play":
            posterior_rng = random.Random(
                mix_seed(self._search_seed, self.decision_index, 0x0257)
            )
            self._current_rack_posterior = update_resample_move_rack_posterior(
                self._belief_previous_view,
                self._belief_previous_move,
                view,
                rng=posterior_rng,
                particle_budget=128,
                temperature=6.0,
                move_proposals_per_particle=1,
                inference_budget_seconds=self._inference_seconds(4.0),
            )
        elif self.opponent_rack_model == "persistent_observed_play_smc":
            posterior_rng = random.Random(
                mix_seed(self._search_seed, self.decision_index, 0x0243)
            )
            self._current_rack_posterior = update_persistent_rack_posterior(
                self._belief_previous_view,
                self._belief_previous_move,
                view,
                self._persistent_rack_particles,
                rng=posterior_rng,
                particle_budget=256,
                temperature=6.0,
                resample_below_ess=128.0,
                history_length=self._persistent_rack_history_length,
            )
            self._persistent_rack_particles = (
                self._current_rack_posterior.persistent_states or None
            )
            self._persistent_rack_history_length = self._current_rack_posterior.history_length
        elif self.opponent_rack_model in ("observed_play_posterior", "counterfactual_choice_filter"):
            posterior_rng = random.Random(
                mix_seed(self._search_seed, self.decision_index, 0x0222)
            )
            self._current_rack_posterior = update_rack_posterior(
                self._belief_previous_view,
                self._belief_previous_move,
                view,
                rng=posterior_rng,
                particle_budget=256,
                temperature=6.0,
                counterfactual_choice_filter=self.opponent_rack_model == "counterfactual_choice_filter",
            )
        elif self.opponent_rack_model in (
            "observed_play_softmax_posterior",
            "observed_play_softmax_budgeted_posterior",
            "observed_play_softmax_budgeted_chunk4_posterior",
            "observed_play_softmax_native_budgeted_posterior",
            "observed_play_softmax_gaddag_posterior",
            "observed_play_softmax_adaptive_gaddag_posterior",
            "observed_play_softmax_phase_budgeted_posterior",
        ):
            posterior_rng = random.Random(
                mix_seed(self._search_seed, self.decision_index, 0x0279)
            )
            temperature = (
                phase_conditioned_action_temperature(
                    self._belief_previous_view, self._belief_previous_move, view
                )
                if self.opponent_rack_model == "observed_play_softmax_phase_budgeted_posterior"
                else 3.0
            )
            if self.opponent_rack_model == "observed_play_softmax_phase_budgeted_posterior":
                if temperature == 6.0:
                    self.cumulative_phase_posterior_t6 += 1
                else:
                    self.cumulative_phase_posterior_t3 += 1
            self._current_rack_posterior = update_rack_posterior(
                self._belief_previous_view,
                self._belief_previous_move,
                view,
                rng=posterior_rng,
                particle_budget=64,
                temperature=temperature,
                normalized_softmax=True,
                batch_normalized_softmax=True,
                gaddag_movegen=self.opponent_rack_model in (
                    "observed_play_softmax_gaddag_posterior",
                    "observed_play_softmax_adaptive_gaddag_posterior",
                ),
                adaptive_ess_threshold=(
                    45.0
                    if self.opponent_rack_model
                    == "observed_play_softmax_adaptive_gaddag_posterior"
                    else None
                ),
                adaptive_batch_size=16,
                max_particle_budget=(
                    128
                    if self.opponent_rack_model
                    == "observed_play_softmax_adaptive_gaddag_posterior"
                    else None
                ),
                max_inference_seconds=(
                    self._inference_seconds(0.500)
                    if self.opponent_rack_model in (
                        "observed_play_softmax_budgeted_posterior",
                        "observed_play_softmax_budgeted_chunk4_posterior",
                        "observed_play_softmax_native_budgeted_posterior",
                        "observed_play_softmax_phase_budgeted_posterior",
                    )
                    else None
                ),
                inference_batch_size=(
                    64 if self.opponent_rack_model in (
                        "observed_play_softmax_native_budgeted_posterior",
                        "observed_play_softmax_phase_budgeted_posterior",
                    )
                    else 4 if self.opponent_rack_model == "observed_play_softmax_budgeted_chunk4_posterior"
                    else 1
                ),
                deadline_aware_batch=self.opponent_rack_model
                in (
                    "observed_play_softmax_native_budgeted_posterior",
                    "observed_play_softmax_phase_budgeted_posterior",
                ),
            )
        else:
            self._current_rack_posterior = None

    def _choose_terminal_rollout(
        self, view: PublicView, stats: SearchStats, started: float
    ) -> Move:
        from .native_bridge import native_rank_search_candidates
        from .terminal_rollout import evaluate_candidates

        bag_count = int(view.bag_count)
        rack_total = len(view.rack) + int(view.opponent_rack_size)
        candidate_count = (
            self.terminal_rollout_bagless_candidates
            if (
                bag_count == 0
                and self.terminal_rollout_bagless_min_tiles
                <= rack_total
                <= self.terminal_rollout_bagless_max_tiles
            )
            else self.candidates
        )
        moves = list(
            native_rank_search_candidates(
                view,
                candidates=candidate_count,
                candidate_pool=self.candidate_pool,
            )
        )
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )
        budget_ms = self.terminal_rollout_deadline_ms
        if self.total_decision_deadline_ms is not None:
            budget_ms = min(
                budget_ms,
                max(
                    0.0,
                    self.total_decision_deadline_ms
                    - self.search_decision_deadline_reserve_ms,
                ),
            )
        deadline = decision_started + budget_ms / 1000.0
        if not moves:
            move = _fallback_exchange(view)
            result = {
                "selected_index": None,
                "worlds_completed": 0,
                "fallback": True,
            }
        else:
            world_seed_base = (
                (int(self._search_seed) * 1_000_003)
                ^ (int(self.decision_index) * 9_176)
                ^ 0x5445524D
            ) & 0x7FFF_FFFF_FFFF_FFFF
            result = evaluate_candidates(
                view,
                moves,
                worlds=(
                    1
                    if int(view.bag_count) == 0
                    else self.terminal_rollout_worlds
                ),
                world_seed_base=world_seed_base,
                deadline=deadline,
                guard_score_limit=(
                    moves[0].score if self.terminal_rollout_guard else None
                ),
                opponent_replies=(
                    self.terminal_rollout_bagless_opponent_replies
                    if bag_count == 0
                    else 1
                ),
                opponent_reply_aggregate=self.terminal_rollout_bagless_opponent_reply_aggregate,
            )
            move = moves[result["selected_index"]]
        stats.terminal_rollout_active = True
        stats.candidates = len(moves)
        stats.terminal_rollout_candidates = len(moves)
        stats.terminal_rollout_worlds_completed = int(result["worlds_completed"])
        stats.terminal_rollout_selected_index = result["selected_index"]
        stats.terminal_rollout_fallback = bool(result["fallback"])
        stats.simulations = int(result["worlds_completed"]) * len(moves)
        stats.wall_seconds = time.perf_counter() - started
        stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
        stats.terminal_rollout_elapsed_ms = stats.rollout_elapsed_ms
        if self.total_decision_deadline_ms is not None:
            stats.decision_deadline_overrun_ms = max(
                0.0, stats.rollout_elapsed_ms - self.total_decision_deadline_ms
            )
        self._accumulate_decision_stats(stats)
        self.last_stats = stats
        if self.decision_trace:
            self.last_decision_diagnostics = {
                "schema": "terminal-rollout-decision-v1",
                "decision_index": int(self.decision_index),
                "selected_notation": notation(view.board, move),
                "candidate_count": len(moves),
                "worlds_completed": int(result["worlds_completed"]),
                "fallback": bool(result["fallback"]),
                "selected_index": result["selected_index"],
                "elapsed_ms": float(stats.rollout_elapsed_ms),
            }
        self.decision_index += 1
        _remember_placement_key(self, move)
        return move

    def _apply_bagless_wdl_certification(
        self, view: PublicView, move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .native_bridge import (
            native_prove_endgame_outcome_bounded,
            native_rank_search_candidates,
        )

        t0 = time.perf_counter()
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return self.bagless_wdl_certification_candidate_budget_ms
            elapsed_ms = (time.perf_counter() - decision_started) * 1000.0
            return min(
                self.bagless_wdl_certification_candidate_budget_ms,
                self.total_decision_deadline_ms
                - elapsed_ms
                - self.search_decision_deadline_reserve_ms
                - 5.0,
            )

        def same_move(left: Move, right: Move) -> bool:
            if left.kind != right.kind or len(left.placements) != len(right.placements):
                return False
            lp = sorted(
                (p.row, p.col, p.letter, bool(p.is_blank)) for p in left.placements
            )
            rp = sorted(
                (p.row, p.col, p.letter, bool(p.is_blank)) for p in right.placements
            )
            return lp == rp and tuple(sorted(left.exchange)) == tuple(
                sorted(right.exchange)
            )

        def prove(candidate: Move) -> int | None:
            stats.bagless_wdl_certification_attempts += 1
            game = game_from_public_view(view)
            game.apply(candidate)
            if game.over:
                diff = int(
                    game.scores[view.player] - game.scores[1 - view.player]
                )
                category = 1 if diff > 0 else 0 if diff == 0 else -1
                stats.bagless_wdl_certification_completions += 1
                return category
            budget_ms = remaining_budget_ms()
            if budget_ms < 5.0:
                return None
            category, _nodes, completed, _elapsed = (
                native_prove_endgame_outcome_bounded(
                    game,
                    root_player=view.player,
                    time_budget_ms=max(1, int(budget_ms)),
                    max_rack_tiles=self.bagless_wdl_certification_max_tiles,
                )
            )
            if completed and category is not None:
                stats.bagless_wdl_certification_completions += 1
                return int(category)
            return None

        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        if moves and not any(same_move(m, move) for m in moves):
            moves.append(move)
        if not moves:
            stats.bagless_wdl_certification_active = True
            stats.bagless_wdl_certification_selected_changed = False
            stats.bagless_wdl_certification_elapsed_ms = (
                time.perf_counter() - t0
            ) * 1000.0
            return move
        ctrl_idx = next(i for i, m in enumerate(moves) if same_move(m, move))
        control_category = prove(move)
        selected = move
        selected_category = control_category
        best_draw: Move | None = None
        if control_category != 1:
            for index, candidate in enumerate(moves):
                if index == ctrl_idx:
                    continue
                if remaining_budget_ms() < 5.0:
                    break
                category = prove(candidate)
                if category == 1:
                    selected = candidate
                    selected_category = 1
                    break
                if category == 0 and best_draw is None:
                    best_draw = candidate
            if (
                selected is move
                and control_category == -1
                and best_draw is not None
            ):
                selected = best_draw
                selected_category = 0
        stats.bagless_wdl_certification_active = True
        stats.bagless_wdl_certification_selected_changed = not same_move(
            selected, move
        )
        stats.bagless_wdl_certification_control_category = control_category
        stats.bagless_wdl_certification_selected_category = selected_category
        stats.bagless_wdl_certification_elapsed_ms = (
            time.perf_counter() - t0
        ) * 1000.0
        return selected

    def _choose_early_rack_board_trajectory(
        self, view: PublicView, stats: SearchStats, started: float
    ) -> Move | None:
        from .native_bridge import (
            native_best_play,
            native_best_play_static_equity,
            native_rank_search_candidates,
        )

        t0 = time.perf_counter()
        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        if not moves:
            return None
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        def abort() -> None:
            stats.early_rack_board_trajectory_aborted = True
            stats.early_rack_board_trajectory_elapsed_ms = (
                time.perf_counter() - t0
            ) * 1000.0
            return None

        unseen_counts = {
            str(token): int(count)
            for token, count in view.unseen.items()
            if int(count) > 0
        }
        rng = random.Random(
            mix_seed(self._search_seed, self.decision_index, 0xE01)
        )
        worlds: list[tuple[tuple[Tile, ...], tuple[str, ...]]] = []
        for _ in range(self.early_rack_board_worlds):
            opponent_tiles = sample_opponent_rack(
                unseen_counts, int(view.opponent_rack_size), rng
            )
            residual_counts = dict(unseen_counts)
            for tile in opponent_tiles:
                token = "?" if tile.is_blank else tile.letter
                residual_counts[token] = residual_counts.get(token, 0) - 1
            residual_tokens: list[str] = []
            for token, count in sorted(residual_counts.items()):
                if count > 0:
                    residual_tokens.extend([token] * count)
            rng.shuffle(residual_tokens)
            worlds.append((tuple(opponent_tiles), tuple(residual_tokens)))
        candidate_values: list[tuple[Move, float]] = []
        for move_index, move in enumerate(moves):
            if move.kind != "play":
                return abort()
            board_after = view.board.copy()
            for placement in move.placements:
                board_after.place(
                    placement.row,
                    placement.col,
                    Tile(placement.letter, bool(placement.is_blank)),
                )
            kept_tokens = remaining_letters(view.rack, move.placements)
            leave_kept = leave_value(
                kept_tokens, lexicon_name=view.lexicon.name
            )
            total = 0.0
            for opponent_tiles, residual_tokens in worlds:
                if remaining_budget_ms() < 80.0:
                    return abort()
                draw_count = min(len(move.placements), len(residual_tokens))
                refilled_tokens = kept_tokens + list(
                    residual_tokens[:draw_count]
                )
                our_tiles = [
                    Tile("?", True) if token == "?" else Tile(token, False)
                    for token in refilled_tokens
                ]
                reply = native_best_play(
                    board_after, list(opponent_tiles), view.lexicon
                ).best
                if reply is not None and reply.kind == "play":
                    reply_score = int(reply.score)
                    board_next = board_after.copy()
                    for placement in reply.placements:
                        board_next.place(
                            placement.row,
                            placement.col,
                            Tile(placement.letter, bool(placement.is_blank)),
                        )
                else:
                    reply_score = 0
                    board_next = board_after
                next_move = native_best_play_static_equity(
                    board_next, our_tiles, view.lexicon
                ).best
                if next_move is not None and next_move.kind == "play":
                    next_score = int(next_move.score)
                    next_leave = leave_value(
                        remaining_letters(our_tiles, next_move.placements),
                        lexicon_name=view.lexicon.name,
                    )
                else:
                    next_score = 0
                    next_leave = leave_value(
                        refilled_tokens, lexicon_name=view.lexicon.name
                    )
                next_equity = next_score + next_leave
                residual = next_equity - leave_kept
                total += (
                    int(move.score) - reply_score + leave_kept + residual
                )
            candidate_values.append((move, total / len(worlds)))
        best_move, best_value = candidate_values[0]
        for move, value in candidate_values[1:]:
            if value > best_value:
                best_move, best_value = move, value
        guard_overridden = False
        if (
            self.reject_score_sacrifice_override
            and best_move.score < moves[0].score
        ):
            best_move = moves[0]
            guard_overridden = True
        stats.early_rack_board_trajectory_active = True
        stats.early_rack_board_trajectory_worlds = len(worlds)
        stats.early_rack_board_trajectory_candidates = len(moves)
        stats.early_rack_board_trajectory_score_guard_overrides = int(
            guard_overridden
        )
        stats.early_rack_board_trajectory_selected_not_equity_top = bool(
            best_move.placements != moves[0].placements
            or best_move.kind != moves[0].kind
        )
        stats.early_rack_board_trajectory_elapsed_ms = (
            time.perf_counter() - t0
        ) * 1000.0
        stats.rollout_depth_used = 1
        return best_move

    def _apply_early_rack_board_same_rack_correction(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .native_bridge import (
            native_best_play,
            native_best_play_static_equity,
            native_rank_search_candidates,
        )

        stats.early_same_rack_correction_eligible = True
        t0 = time.perf_counter()
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        def abort() -> Move:
            stats.early_same_rack_correction_aborted = True
            stats.early_same_rack_correction_elapsed_ms = (
                time.perf_counter() - t0
            ) * 1000.0
            return native_move

        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        estimates = list(
            getattr(self, "last_native_rollout_candidate_estimates", []) or []
        )
        if not moves or len(moves) != len(estimates):
            return abort()
        if any(
            int(move.score) != int(estimate[0])
            for move, estimate in zip(moves, estimates)
        ):
            return abort()
        if self.early_rack_board_correction_shrink == 0.0:
            return native_move
        base_values = [float(estimate[1]) for estimate in estimates]
        unseen_counts = {
            str(token): int(count)
            for token, count in view.unseen.items()
            if int(count) > 0
        }
        rng = random.Random(
            mix_seed(self._search_seed, self.decision_index, 0xE02)
        )
        worlds: list[tuple[tuple[Tile, ...], tuple[str, ...]]] = []
        for _ in range(self.early_rack_board_worlds):
            opponent_tiles = sample_opponent_rack(
                unseen_counts, int(view.opponent_rack_size), rng
            )
            residual_counts = dict(unseen_counts)
            for tile in opponent_tiles:
                token = "?" if tile.is_blank else tile.letter
                residual_counts[token] = residual_counts.get(token, 0) - 1
            residual_tokens: list[str] = []
            for token, count in sorted(residual_counts.items()):
                if count > 0:
                    residual_tokens.extend([token] * count)
            rng.shuffle(residual_tokens)
            worlds.append((tuple(opponent_tiles), tuple(residual_tokens)))
        correction_sums = [0.0] * len(moves)
        for opponent_tiles, residual_tokens in worlds:
            if remaining_budget_ms() < 80.0:
                return abort()
            raw_by_candidate: list[float] = []
            for move in moves:
                if remaining_budget_ms() < 80.0:
                    return abort()
                if move.kind != "play":
                    return abort()
                board_after = view.board.copy()
                for placement in move.placements:
                    board_after.place(
                        placement.row,
                        placement.col,
                        Tile(placement.letter, bool(placement.is_blank)),
                    )
                kept_tokens = remaining_letters(view.rack, move.placements)
                draw_count = min(len(move.placements), len(residual_tokens))
                refilled_tokens = kept_tokens + list(
                    residual_tokens[:draw_count]
                )
                our_tiles = [
                    Tile("?", True) if token == "?" else Tile(token, False)
                    for token in refilled_tokens
                ]
                reply = native_best_play(
                    board_after, list(opponent_tiles), view.lexicon
                ).best
                if reply is not None and reply.kind == "play":
                    board_after_reply = board_after.copy()
                    for placement in reply.placements:
                        board_after_reply.place(
                            placement.row,
                            placement.col,
                            Tile(placement.letter, bool(placement.is_blank)),
                        )
                else:
                    board_after_reply = board_after
                after_move = native_best_play_static_equity(
                    board_after_reply, our_tiles, view.lexicon
                ).best
                if after_move is not None and after_move.kind == "play":
                    after_equity = int(after_move.score) + leave_value(
                        remaining_letters(our_tiles, after_move.placements),
                        lexicon_name=view.lexicon.name,
                    )
                else:
                    after_equity = leave_value(
                        refilled_tokens, lexicon_name=view.lexicon.name
                    )
                base_move = native_best_play_static_equity(
                    view.board, our_tiles, view.lexicon
                ).best
                if base_move is not None and base_move.kind == "play":
                    base_equity = int(base_move.score) + leave_value(
                        remaining_letters(our_tiles, base_move.placements),
                        lexicon_name=view.lexicon.name,
                    )
                else:
                    base_equity = leave_value(
                        refilled_tokens, lexicon_name=view.lexicon.name
                    )
                raw_by_candidate.append(after_equity - base_equity)
            world_mean = math.fsum(raw_by_candidate) / len(raw_by_candidate)
            for index, raw_value in enumerate(raw_by_candidate):
                correction_sums[index] += raw_value - world_mean
        corrections = [
            value / len(worlds) for value in correction_sums
        ]
        final_values = [
            base_value
            + self.early_rack_board_correction_shrink * correction
            for base_value, correction in zip(base_values, corrections)
        ]
        best_index = 0
        best_value = final_values[0]
        for index in range(1, len(final_values)):
            if final_values[index] > best_value:
                best_index = index
                best_value = final_values[index]
        chosen = moves[best_index]
        guard_overridden = False
        if (
            self.reject_score_sacrifice_override
            and chosen.score < moves[0].score
        ):
            chosen = moves[0]
            guard_overridden = True

        def same_move(left: Move, right: Move) -> bool:
            return (
                left.kind == right.kind
                and left.placements == right.placements
                and tuple(sorted(left.exchange)) == tuple(sorted(right.exchange))
            )

        stats.early_same_rack_correction_active = True
        stats.early_same_rack_correction_worlds = len(worlds)
        stats.early_same_rack_correction_candidates = len(moves)
        stats.early_same_rack_correction_score_guard_overrides = int(
            guard_overridden
        )
        stats.early_same_rack_correction_changed_vs_base = not same_move(
            chosen, native_move
        )
        stats.early_same_rack_correction_selected_not_equity_top = not same_move(
            chosen, moves[0]
        )
        stats.early_same_rack_correction_elapsed_ms = (
            time.perf_counter() - t0
        ) * 1000.0
        return chosen

    def _apply_learned_score_sacrifice_guard(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .e03_score_guard_model import FEATURE_NAMES, predict_positive
        from .native_bridge import native_rank_search_candidates

        t0 = time.perf_counter()
        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        estimates = list(
            getattr(self, "last_native_rollout_candidate_estimates", []) or []
        )
        if not moves or len(moves) != len(estimates) or any(
            int(move.score) != int(estimate[0])
            for move, estimate in zip(moves, estimates)
        ):
            stats.learned_guard_fallback = True
            stats.learned_guard_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move
        best_index = 0
        best_value = -1e18
        for index, (_, mean_value) in enumerate(estimates):
            if float(mean_value) > best_value:
                best_value = float(mean_value)
                best_index = index
        if best_index == 0:
            stats.learned_guard_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move
        challenger = moves[best_index]
        equity_top = moves[0]
        if int(challenger.score) >= int(equity_top.score):
            stats.learned_guard_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move
        stats.learned_guard_disagreement = True
        try:
            def leave_details(move: Move):
                tokens = remaining_letters(view.rack, move.placements)
                value = leave_value(tokens, lexicon_name=view.lexicon.name)
                vowels = sum(1 for token in tokens if token in "AEIOU?")
                return tokens, value, vowels

            tokens_c, leave_c, vowels_c = leave_details(challenger)
            tokens_t, leave_t, vowels_t = leave_details(equity_top)
            bag = int(view.bag_count)
            margin = int(view.scores[view.player] - view.scores[1 - view.player])
            values = [
                float(equity_top.score - challenger.score),
                float(leave_c - leave_t),
                float(best_value - float(estimates[0][1])),
                float(
                    len(challenger.placements) - len(equity_top.placements)
                ),
                1.0
                if (
                    challenger.score >= 50
                    or len(challenger.placements) == 7
                )
                else 0.0,
                bag / 75.0,
                margin / 100.0,
                float(view.opponent_rack_size) / 7.0,
                float(
                    exposure_penalty(view.board, challenger.placements)
                    - exposure_penalty(view.board, equity_top.placements)
                ),
                float(len(tokens_c) - len(tokens_t)),
                (
                    float(vowels_c) / len(tokens_c)
                    if tokens_c
                    else 0.5
                )
                - (
                    float(vowels_t) / len(tokens_t)
                    if tokens_t
                    else 0.5
                ),
                1.0 if "?" in tokens_c else 0.0,
            ]
            assert len(values) == len(FEATURE_NAMES)
            probability, override = predict_positive(values)
            stats.learned_guard_probability = float(probability)
            if override:
                stats.learned_guard_override = True
                stats.learned_guard_elapsed_ms = (
                    time.perf_counter() - t0
                ) * 1000.0
                return challenger
        except Exception:
            stats.learned_guard_fallback = True
        stats.learned_guard_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return native_move

    def _apply_bingo_access_residual(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .native_bridge import (
            native_bingo_access_residuals,
            native_rank_search_candidates,
        )

        stats.bingo_access_eligible = True
        t0 = time.perf_counter()
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        def abort() -> Move:
            stats.bingo_access_fallback = True
            stats.bingo_access_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        if remaining_budget_ms() < 160.0:
            return abort()
        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        estimates = list(
            getattr(self, "last_native_rollout_candidate_estimates", []) or []
        )
        if not moves or len(moves) != len(estimates):
            return abort()
        if any(
            int(move.score) != int(estimate[0])
            for move, estimate in zip(moves, estimates)
        ):
            return abort()
        if any(move.kind != "play" for move in moves):
            return abort()
        budget = remaining_budget_ms() - 120.0
        if not math.isfinite(budget) or budget <= 0.0:
            if not math.isinf(budget):
                return abort()
        residuals, completed = native_bingo_access_residuals(
            view,
            moves,
            mix_seed(self._search_seed, self.decision_index, 0xE04),
            time_budget_ms=None if math.isinf(budget) else budget,
        )
        if not completed or len(residuals) != len(moves):
            return abort()
        final_values = [
            float(estimate[1]) + BINGO_ACCESS_VALUE * float(residual)
            for estimate, residual in zip(estimates, residuals)
        ]
        best_index = 0
        best_value = final_values[0]
        for index in range(1, len(final_values)):
            if final_values[index] > best_value:
                best_index = index
                best_value = final_values[index]
        chosen = moves[best_index]
        guard_overridden = False
        if (
            self.reject_score_sacrifice_override
            and chosen.score < moves[0].score
        ):
            chosen = moves[0]
            guard_overridden = True

        def same_move(left: Move, right: Move) -> bool:
            return (
                left.kind == right.kind
                and left.placements == right.placements
                and tuple(sorted(left.exchange)) == tuple(sorted(right.exchange))
            )

        stats.bingo_access_active = True
        stats.bingo_access_candidates = len(moves)
        stats.bingo_access_worlds = BINGO_ACCESS_WORLDS
        stats.bingo_access_draws_per_world = BINGO_ACCESS_DRAWS_PER_WORLD
        stats.bingo_access_draw_samples = (
            len(moves)
            * BINGO_ACCESS_WORLDS
            * BINGO_ACCESS_DRAWS_PER_WORLD
        )
        stats.bingo_access_changed_vs_native = not same_move(chosen, native_move)
        stats.bingo_access_selected_not_equity_top = not same_move(chosen, moves[0])
        stats.bingo_access_score_guard_overrides = int(guard_overridden)
        stats.bingo_access_selected_residual = float(
            residuals[0] if guard_overridden else residuals[best_index]
        )
        stats.bingo_access_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return chosen

    def _apply_mlmc_turn_pair(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .native_bridge import (
            native_mlmc_turn_pair_values,
            native_rank_search_candidates,
        )

        stats.mlmc_eligible = True
        t0 = time.perf_counter()
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        def abort() -> Move:
            stats.mlmc_fallback = True
            stats.mlmc_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        if remaining_budget_ms() < 300.0:
            return abort()
        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        if not moves or any(move.kind != "play" for move in moves):
            return abort()
        budget = remaining_budget_ms() - 150.0
        if not math.isinf(budget) and budget <= 0.0:
            return abort()
        (
            values,
            _v1_means,
            _paired_v1_means,
            _paired_v2_means,
            completed,
            level1_ms,
            level2_ms,
            worlds1,
            worlds2,
        ) = native_mlmc_turn_pair_values(
            view,
            moves,
            mix_seed(self._search_seed, self.decision_index, 0x502),
            time_budget_ms=None if math.isinf(budget) else budget,
            level1_worlds=MLMC_LEVEL1_WORLDS,
            level2_worlds=MLMC_LEVEL2_WORLDS,
        )
        if not completed or len(values) != len(moves):
            return abort()
        best_index = 0
        best_value = values[0]
        for index in range(1, len(values)):
            if values[index] > best_value:
                best_index = index
                best_value = values[index]
        chosen = moves[best_index]
        guard_overridden = False
        if (
            self.reject_score_sacrifice_override
            and chosen.score < moves[0].score
        ):
            chosen = moves[0]
            guard_overridden = True

        def same_move(left: Move, right: Move) -> bool:
            return (
                left.kind == right.kind
                and left.placements == right.placements
                and tuple(sorted(left.exchange)) == tuple(sorted(right.exchange))
            )

        stats.mlmc_active = True
        stats.mlmc_candidates = len(moves)
        stats.mlmc_level1_worlds = int(worlds1)
        stats.mlmc_level2_worlds = int(worlds2)
        stats.mlmc_changed_vs_native = not same_move(chosen, native_move)
        stats.mlmc_selected_not_equity_top = not same_move(chosen, moves[0])
        stats.mlmc_score_guard_overrides = int(guard_overridden)
        stats.mlmc_selected_value = float(
            values[0] if guard_overridden else values[best_index]
        )
        stats.mlmc_level1_ms = float(level1_ms)
        stats.mlmc_level2_ms = float(level2_ms)
        stats.mlmc_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return chosen

    def _apply_a101_paired_advantage(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .a101_paired_advantage_model import score_features, move_features
        from .native_bridge import native_rank_search_candidates

        stats.a101_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a101_fallback = True
            stats.a101_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        try:
            moves = list(
                native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
            )
            if not moves or any(move.kind != "play" for move in moves):
                return abort()
            scores = [score_features(move_features(view, move)) for move in moves]
            best_index = max(range(len(moves)), key=lambda i: (scores[i], -i))
            chosen = moves[best_index]
            guard_overridden = False
            if (
                self.reject_score_sacrifice_override
                and chosen.score < moves[0].score
            ):
                chosen = moves[0]
                guard_overridden = True

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a101_active = True
            stats.a101_candidates = len(moves)
            stats.a101_changed_vs_native = not same_move(chosen, native_move)
            stats.a101_selected_not_equity_top = not same_move(chosen, moves[0])
            stats.a101_score_guard_overrides = int(guard_overridden)
            stats.a101_selected_model_score = float(
                scores[0] if guard_overridden else scores[best_index]
            )
            stats.a101_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a102_direct_match_equity(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .a102_match_equity_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            load_candidate_weights,
            match_equity,
        )
        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value_conversion_model import post_reply_features

        stats.a102_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a102_fallback = True
            stats.a102_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            actor = int(view.player)
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]

            def mp_of(spread: float) -> float:
                return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)

            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += mp_of(
                            float(int(game.scores[actor]) - int(game.scores[1 - actor]))
                        )
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += mp_of(
                            float(int(game.scores[actor]) - int(game.scores[1 - actor]))
                        )
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(
                        pv, game.history
                    )
                    total += match_equity(weights, cand_features)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a102_active = True
            stats.a102_candidates = len(support)
            stats.a102_changed_vs_native = not same_move(chosen, native_move)
            stats.a102_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a102_score_guard_overrides = 0
            stats.a102_selected_model_score = float(values[best_index])
            stats.a102_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a104_td_afterstate(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .a104_td_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            load_candidate_weights,
            td_value,
        )
        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value_conversion_model import post_reply_features

        stats.a104_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a104_fallback = True
            stats.a104_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            actor = int(view.player)
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += float(
                            int(game.scores[actor]) - int(game.scores[1 - actor])
                        )
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += float(
                            int(game.scores[actor]) - int(game.scores[1 - actor])
                        )
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(
                        pv, game.history
                    )
                    total += td_value(weights, cand_features)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a104_active = True
            stats.a104_candidates = len(support)
            stats.a104_changed_vs_native = not same_move(chosen, native_move)
            stats.a104_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a104_score_guard_overrides = 0
            stats.a104_selected_model_score = float(values[best_index])
            stats.a104_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a105_sparse_pairs(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .a105_pairs_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            load_candidate_weights,
            pair_value,
        )
        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value_conversion_model import post_reply_features

        stats.a105_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a105_fallback = True
            stats.a105_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            actor = int(view.player)
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += float(
                            int(game.scores[actor]) - int(game.scores[1 - actor])
                        )
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += float(
                            int(game.scores[actor]) - int(game.scores[1 - actor])
                        )
                        continue
                    pv = game.public_view()
                    _cand_features, base_features = post_reply_features(pv, [])
                    total += pair_value(weights, base_features, pv)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a105_active = True
            stats.a105_candidates = len(support)
            stats.a105_changed_vs_native = not same_move(chosen, native_move)
            stats.a105_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a105_score_guard_overrides = 0
            stats.a105_selected_model_score = float(values[best_index])
            stats.a105_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a106_future_points(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .a106_decomp_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            future_value,
            load_candidate_weights,
        )
        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value_conversion_model import post_reply_features

        stats.a106_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a106_fallback = True
            stats.a106_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            actor = int(view.player)
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += float(
                            int(game.scores[actor]) - int(game.scores[1 - actor])
                        )
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += float(
                            int(game.scores[actor]) - int(game.scores[1 - actor])
                        )
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(pv, [])
                    total += future_value(weights, cand_features)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a106_active = True
            stats.a106_candidates = len(support)
            stats.a106_changed_vs_native = not same_move(chosen, native_move)
            stats.a106_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a106_score_guard_overrides = 0
            stats.a106_selected_model_score = float(values[best_index])
            stats.a106_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a107_policy_distill(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .a107_distill_model import distill_score, load_candidate_weights
        from .native_bridge import native_rank_search_candidates

        stats.a107_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a107_fallback = True
            stats.a107_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            scores = {i: distill_score(weights, view, support[i]) for i in eligible}
            best_index = max(eligible, key=lambda i: (scores[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a107_active = True
            stats.a107_candidates = len(support)
            stats.a107_changed_vs_native = not same_move(chosen, native_move)
            stats.a107_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a107_score_guard_overrides = 0
            stats.a107_selected_model_score = float(scores[best_index])
            stats.a107_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a133_edge_migration(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .a133_edge_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            load_candidate_weights,
            mobility_prediction,
        )
        from .evaluate import equity
        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value_conversion_model import post_reply_features

        stats.a133_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a133_fallback = True
            stats.a133_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            eqs = {
                i: float(
                    equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)
                )
                for i in eligible
            }
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += -10.0
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += -10.0
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(
                        pv, game.history
                    )
                    total += eqs[i] + mobility_prediction(weights, cand_features, pv)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a133_active = True
            stats.a133_candidates = len(support)
            stats.a133_changed_vs_native = not same_move(chosen, native_move)
            stats.a133_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a133_score_guard_overrides = 0
            stats.a133_selected_model_score = float(values[best_index])
            stats.a133_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a141_bingo_cost(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .a141_bingo_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            load_candidate_weights,
            incremental_prediction,
        )
        from .evaluate import equity
        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value_conversion_model import post_reply_features

        stats.a141_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.a141_fallback = True
            stats.a141_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_candidate_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if not eligible:
                return abort()
            eqs = {
                i: float(
                    equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)
                )
                for i in eligible
            }
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += -10.0
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += -10.0
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(
                        pv, game.history
                    )
                    total += eqs[i] + incremental_prediction(weights, cand_features)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.a141_active = True
            stats.a141_candidates = len(support)
            stats.a141_changed_vs_native = not same_move(chosen, native_move)
            stats.a141_selected_not_equity_top = not same_move(chosen, support[0])
            stats.a141_score_guard_overrides = 0
            stats.a141_selected_model_score = float(values[best_index])
            stats.a141_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_value104_option_value(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value104_option_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            load_td_weights,
            td_prediction,
        )
        from .value_conversion_model import post_reply_features

        stats.value104_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.value104_fallback = True
            stats.value104_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            weights = load_td_weights()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if len(eligible) < 2:
                stats.value104_active = True
                stats.value104_candidates = len(eligible)
                stats.value104_changed_vs_native = False
                stats.value104_elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return native_move
            actor = int(view.player)
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    game.apply(support[i])
                    if game.over:
                        total += float(int(game.scores[actor]) - int(game.scores[1 - actor]))
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    game.apply(reply)
                    if game.over:
                        total += float(int(game.scores[actor]) - int(game.scores[1 - actor]))
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(
                        pv, game.history
                    )
                    total += td_prediction(weights, cand_features)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.value104_active = True
            stats.value104_candidates = len(support)
            stats.value104_changed_vs_native = not same_move(chosen, native_move)
            stats.value104_selected_not_equity_top = not same_move(chosen, support[0])
            stats.value104_score_guard_overrides = 0
            stats.value104_selected_model_score = float(values[best_index])
            stats.value104_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_recovery111_price(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .evaluate import equity
        from .native_bridge import native_max_play_score, native_rank_search_candidates
        from .recovery111_model import (
            SELECTION_WORLDS,
            WEAK_MAX,
            WORLD_SEED_BASE,
            foregone_one_world,
        )
        from .tiles import rack_token

        stats.recovery111_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.recovery111_fallback = True
            stats.recovery111_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if len(eligible) < 2:
                stats.recovery111_active = True
                stats.recovery111_candidates = len(eligible)
                stats.recovery111_changed_vs_native = False
                stats.recovery111_elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return native_move
            max_score = int(
                native_max_play_score(view.board, view.rack, view.lexicon).max_score
            )
            if max_score > WEAK_MAX:
                stats.recovery111_elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return native_move
            actor = int(view.player)
            eqs = {
                i: float(
                    equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)
                )
                for i in eligible
            }
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                fore_total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    fore_total += foregone_one_world(view, support[i], ws, actor)
                values[i] = eqs[i] - fore_total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.recovery111_active = True
            stats.recovery111_candidates = len(support)
            stats.recovery111_changed_vs_native = not same_move(chosen, native_move)
            stats.recovery111_selected_not_equity_top = not same_move(chosen, support[0])
            stats.recovery111_score_guard_overrides = 0
            stats.recovery111_selected_model_score = float(values[best_index])
            stats.recovery111_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_value109_event_hazards(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .native_bridge import native_best_play, native_rank_search_candidates
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .tiles import rack_token
        from .value109_event_model import (
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            ev2,
            load_models,
        )
        from .value_conversion_model import post_reply_features

        stats.value109_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.value109_fallback = True
            stats.value109_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            models, prices = load_models()
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            if len(eligible) < 2:
                stats.value109_active = True
                stats.value109_candidates = len(eligible)
                stats.value109_changed_vs_native = False
                stats.value109_elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return native_move
            actor = int(view.player)
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    game = make_public_world(view, ws)
                    s0 = int(support[i].score) if support[i].kind == "play" else 0
                    game.apply(support[i])
                    if game.over:
                        total += float(int(game.scores[actor]) - int(game.scores[1 - actor]))
                        continue
                    opp_view = game.public_view()
                    reply = native_best_play(
                        opp_view.board, opp_view.rack, opp_view.lexicon
                    ).best
                    if reply is None:
                        reply = static_equity_continuation(game)
                    o0 = int(reply.score) if reply.kind == "play" else 0
                    game.apply(reply)
                    if game.over:
                        total += float(int(game.scores[actor]) - int(game.scores[1 - actor]))
                        continue
                    pv = game.public_view()
                    cand_features, _base_features = post_reply_features(
                        pv, game.history
                    )
                    total += float(s0 - o0) + ev2(models, prices, cand_features)
                values[i] = total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.value109_active = True
            stats.value109_candidates = len(support)
            stats.value109_changed_vs_native = not same_move(chosen, native_move)
            stats.value109_selected_not_equity_top = not same_move(chosen, support[0])
            stats.value109_score_guard_overrides = 0
            stats.value109_selected_model_score = float(values[best_index])
            stats.value109_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_recovery112_dupclear(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        import hashlib

        from .evaluate import equity, remaining_letters
        from .native_bridge import native_rank_search_candidates
        from .recovery112_model import (
            PENALTY,
            SELECTION_WORLDS,
            WORLD_SEED_BASE,
            dup_excess,
            rack_tokens,
            retained_one_world,
        )
        from .tiles import rack_token

        stats.recovery112_eligible = True
        t0 = time.perf_counter()

        def abort() -> Move:
            stats.recovery112_fallback = True
            stats.recovery112_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        def low_on_time() -> bool:
            deadline = getattr(self, "total_decision_deadline_ms", None)
            if deadline is None:
                return False
            reserve = float(
                getattr(self, "search_decision_deadline_reserve_ms", 250.0) or 250.0
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return elapsed_ms > float(deadline) - max(reserve, 350.0)

        try:
            support = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not support:
                return abort()
            floor = int(support[0].score)
            eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
            init_dup = dup_excess(rack_tokens(view.rack))
            kept_excess = {
                i: dup_excess(remaining_letters(view.rack, support[i].placements))
                for i in eligible
            }
            kept_varies = (
                len(eligible) >= 2
                and (max(kept_excess.values()) - min(kept_excess.values()) >= 1)
            )
            if len(eligible) < 2 or init_dup < 1 or not kept_varies:
                stats.recovery112_elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return native_move
            actor = int(view.player)
            eqs = {
                i: float(
                    equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)
                )
                for i in eligible
            }
            fp_src = "|".join(
                [
                    str(view.board.fingerprint()),
                    ",".join(str(int(s)) for s in view.scores),
                    rack_token(view.rack),
                    str(int(view.bag_count)),
                ]
            )
            base_int = (
                int.from_bytes(hashlib.sha256(fp_src.encode("ascii")).digest()[:8], "little")
                % 100_000_000
            )
            world_seeds = [
                WORLD_SEED_BASE + base_int * SELECTION_WORLDS + w
                for w in range(SELECTION_WORLDS)
            ]
            values: dict[int, float] = {}
            for i in eligible:
                fore_total = 0.0
                for ws in world_seeds:
                    if low_on_time():
                        return abort()
                    fore_total += retained_one_world(view, support[i], ws, actor)
                values[i] = eqs[i] - PENALTY * fore_total / float(SELECTION_WORLDS)
            best_index = max(eligible, key=lambda i: (values[i], -i))
            chosen = support[best_index]

            def same_move(left: Move, right: Move) -> bool:
                return (
                    left.kind == right.kind
                    and left.placements == right.placements
                    and tuple(sorted(left.exchange))
                    == tuple(sorted(right.exchange))
                )

            stats.recovery112_active = True
            stats.recovery112_candidates = len(support)
            stats.recovery112_changed_vs_native = not same_move(chosen, native_move)
            stats.recovery112_selected_not_equity_top = not same_move(chosen, support[0])
            stats.recovery112_score_guard_overrides = 0
            stats.recovery112_selected_model_score = float(values[best_index])
            stats.recovery112_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_a103_quantile_forecast(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .a103_quantile_model import integrated_utility, load_model
        from .native_bridge import (
            native_best_play,
            native_rank_search_candidates,
        )
        from .terminal_rollout import make_public_world, static_equity_continuation
        from .value_conversion_model import post_reply_features

        stats.a103_eligible = True
        t0 = time.perf_counter()
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        def abort() -> Move:
            stats.a103_fallback = True
            stats.a103_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        if remaining_budget_ms() < 200.0:
            return abort()
        try:
            moves = [
                m
                for m in native_rank_search_candidates(
                    view,
                    candidates=self.candidates,
                    candidate_pool=self.candidate_pool,
                )
                if m.kind == "play"
            ]
            if not moves:
                return abort()
            floor = int(moves[0].score)
            eligible = [m for m in moves if int(m.score) >= floor]
            if len(eligible) < 2:
                stats.a103_active = True
                stats.a103_candidates = len(eligible)
                stats.a103_changed_vs_native = False
                stats.a103_elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return native_move
            model = load_model()
            n_worlds = 12
            sums = [0.0] * len(eligible)
            actor = int(view.player)
            world_seeds = [
                mix_seed(self._search_seed, self.decision_index, 0xA103 + w)
                for w in range(n_worlds)
            ]
            for world_seed in world_seeds:
                for index, move in enumerate(eligible):
                    if remaining_budget_ms() < 50.0:
                        return abort()
                    game = make_public_world(view, int(world_seed))
                    game.apply(move)
                    if game.over:
                        spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                        value = 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)
                    else:
                        opp = game.public_view()
                        reply = native_best_play(
                            opp.board, opp.rack, opp.lexicon
                        ).best
                        if reply is None:
                            reply = static_equity_continuation(game)
                        game.apply(reply)
                        if game.over:
                            spread = int(game.scores[actor]) - int(
                                game.scores[1 - actor]
                            )
                            value = (
                                1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)
                            )
                        else:
                            post_view = game.public_view()
                            features, _base = post_reply_features(
                                post_view, game.history
                            )
                            value = integrated_utility(features, model)
                    sums[index] += float(value)
            best = max(range(len(eligible)), key=lambda i: (sums[i], -i))
            chosen = eligible[best]
            stats.a103_active = True
            stats.a103_candidates = len(eligible)
            stats.a103_changed_vs_native = (
                chosen.placements != native_move.placements
                or chosen.kind != native_move.kind
            )
            stats.a103_selected_value = float(sums[best] / n_worlds)
            stats.a103_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return chosen
        except Exception:
            return abort()

    def _apply_g01_same_score_geometry(
        self, view: PublicView, native_move: Move, stats: SearchStats, started: float
    ) -> Move:
        from .native_bridge import native_g01_geometry_alternative

        stats.g01_eligible = True
        opening = int(view.board.tile_count()) <= G01_OPENING_MAX_BOARD_TILES
        if opening:
            stats.g01_opening_eligible = True
        else:
            stats.g01_subsequent_eligible = True
        t0 = time.perf_counter()
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        def abort() -> Move:
            stats.g01_fallback = True
            stats.g01_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move

        if remaining_budget_ms() < 220.0:
            return abort()
        if native_move.kind != "play" or not native_move.placements:
            stats.g01_active = True
            stats.g01_other_available = False
            stats.g01_elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return native_move
        budget = remaining_budget_ms() - 150.0
        if not math.isinf(budget) and budget <= 0.0:
            return abort()
        try:
            (
                selected,
                completed,
                other_available,
                distinct_boards,
                incumbent_mean,
                selected_mean,
                improvement,
                shrunk,
                rack_draws,
                _native_elapsed_ms,
            ) = native_g01_geometry_alternative(
                view,
                native_move,
                mix_seed(self._search_seed, self.decision_index, 0x601),
                time_budget_ms=None if math.isinf(budget) else budget,
            )
        except Exception:
            return abort()
        if not completed:
            return abort()

        def spent_signature(move: Move) -> tuple:
            return tuple(
                sorted(
                    "?" if placement.is_blank else str(placement.letter).upper()
                    for placement in move.placements
                )
            )

        chosen = native_move
        switched = False
        if selected is not None:
            if (
                selected.kind == "play"
                and int(selected.score) == int(native_move.score)
                and spent_signature(selected) == spent_signature(native_move)
            ):
                chosen = selected
                switched = True
        stats.g01_active = True
        stats.g01_other_available = bool(other_available)
        stats.g01_distinct_boards = int(distinct_boards)
        stats.g01_switched = switched
        stats.g01_incumbent_reply_mean = float(incumbent_mean)
        stats.g01_selected_reply_mean = float(selected_mean)
        stats.g01_improvement = float(improvement) if switched else 0.0
        stats.g01_shrunk_improvement = float(shrunk)
        stats.g01_rack_draws = int(rack_draws)
        stats.g01_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        if switched:
            if opening:
                stats.g01_opening_switched = True
            else:
                stats.g01_subsequent_switched = True
        return chosen

    def _choose_exact_small_bag(
        self, view: PublicView, stats: SearchStats, started: float
    ) -> Move | None:
        from .native_bridge import (
            native_max_play_score_batch,
            native_rank_search_candidates,
        )

        t0 = time.perf_counter()
        moves = list(
            native_rank_search_candidates(
                view,
                candidates=self.candidates,
                candidate_pool=self.candidate_pool,
            )
        )
        if not moves:
            return None
        bag_count = int(view.bag_count)
        opponent_rack_size = int(view.opponent_rack_size)
        counts = {
            str(token): int(count)
            for token, count in view.unseen.items()
            if int(count) > 0
        }
        items = sorted(counts.items())
        worlds: list[tuple[tuple[Tile, ...], int]] = []

        def enumerate_worlds(index: int, remaining: int, chosen: dict[str, int]) -> None:
            if remaining == 0:
                weight = 1
                for token, take in chosen.items():
                    weight *= math.comb(counts[token], take)
                racks: list[Tile] = []
                for token, count in items:
                    left = count - chosen.get(token, 0)
                    if left > 0:
                        tile = Tile("?", True) if token == "?" else Tile(token, False)
                        racks.extend([tile] * left)
                if len(racks) != opponent_rack_size:
                    raise ValueError(
                        "exact small-bag enumeration produced inconsistent rack size"
                    )
                worlds.append((tuple(racks), weight))
                return
            if index >= len(items):
                return
            token, available = items[index]
            remaining_capacity = sum(count for _, count in items[index + 1 :])
            max_take = min(available, remaining)
            for take in range(max_take + 1):
                if remaining - take > remaining_capacity:
                    continue
                if take:
                    chosen[token] = take
                enumerate_worlds(index + 1, remaining - take, chosen)
                if take:
                    del chosen[token]

        enumerate_worlds(0, bag_count, {})
        if not worlds:
            return None
        decision_started = (
            self._active_decision_started
            if self._active_decision_started is not None
            else started
        )

        def remaining_budget_ms() -> float:
            if self.total_decision_deadline_ms is None:
                return math.inf
            return (
                self.total_decision_deadline_ms
                - (time.perf_counter() - decision_started) * 1000.0
                - self.search_decision_deadline_reserve_ms
            )

        if remaining_budget_ms() < 40.0:
            return None
        total_weight = sum(weight for _, weight in worlds)
        candidate_values: list[tuple[Move, float]] = []
        worst_chunk_ms = 0.0
        eval_started = time.perf_counter()
        for move_index, move in enumerate(moves):
            board_after = view.board.copy()
            for placement in move.placements:
                board_after.place(
                    placement.row,
                    placement.col,
                    Tile(placement.letter, bool(placement.is_blank)),
                )
            weighted_reply = 0.0
            for offset in range(0, len(worlds), 48):
                margin = max(40.0, worst_chunk_ms * 1.5 + 25.0)
                if remaining_budget_ms() < margin:
                    return None
                chunk = worlds[offset : offset + 48]
                chunk_started = time.perf_counter()
                summaries = native_max_play_score_batch(
                    board_after, [rack for rack, _ in chunk], view.lexicon
                )
                worst_chunk_ms = max(
                    worst_chunk_ms, (time.perf_counter() - chunk_started) * 1000.0
                )
                for (_, weight), summary in zip(chunk, summaries):
                    weighted_reply += weight * int(summary.max_score)
            expected_reply = weighted_reply / total_weight
            leave = leave_value(
                remaining_letters(view.rack, move.placements),
                lexicon_name=view.lexicon.name,
            )
            candidate_values.append(
                (move, float(move.score) - expected_reply + float(leave))
            )
            if move_index + 1 < len(moves):
                per_candidate_ms = (
                    (time.perf_counter() - eval_started)
                    * 1000.0
                    / (move_index + 1)
                )
                if remaining_budget_ms() < (
                    per_candidate_ms * (len(moves) - move_index - 1) * 1.2 + 50.0
                ):
                    return None
        best_move, best_value = candidate_values[0]
        for move, value in candidate_values[1:]:
            if value > best_value:
                best_move, best_value = move, value
        guard_overridden = False
        if (
            self.reject_score_sacrifice_override
            and best_move.score < moves[0].score
        ):
            best_move = moves[0]
            guard_overridden = True
        stats.exact_small_bag_active = True
        stats.exact_small_bag_worlds = len(worlds)
        stats.exact_small_bag_candidates = len(moves)
        stats.exact_small_bag_score_guard_overrides = int(guard_overridden)
        stats.exact_small_bag_selected_not_equity_top = bool(
            best_move.placements != moves[0].placements
            or best_move.kind != moves[0].kind
        )
        stats.exact_small_bag_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        stats.rollout_depth_used = 1
        stats.simulations = len(moves) * len(worlds)
        return best_move

    def choose(self, view: PublicView) -> Move:
        full_decision_started = time.perf_counter()
        self.last_m695_stats = {}
        initial_decision_index = self.decision_index
        decision_started = (
            full_decision_started
            if self.game_time_bank is not None
            else time.perf_counter() if self.total_decision_deadline_ms is not None else None
        )
        previous_started = self._active_decision_started
        self._active_decision_started = decision_started
        rollout_cap = self.rollout_depth_ms_cap
        rollout_deadline = self.total_decision_deadline_ms
        base_trials = self.trials
        active_decision_deadline_ms = rollout_deadline
        game_bank_cap_ms = None
        try:
            if self.game_time_bank is not None:
                game_bank_cap_ms = self.game_time_bank.next_cap_ms()
                if rollout_deadline is not None:
                    game_bank_cap_ms = min(game_bank_cap_ms, rollout_deadline)
                self.rollout_depth_ms_cap = game_bank_cap_ms
                self.total_decision_deadline_ms = game_bank_cap_ms
                active_decision_deadline_ms = game_bank_cap_ms
                if self.search_clock_policy == "game_time_bank":
                    self.trials = self.game_time_bank.trial_budget_for_cap(game_bank_cap_ms)
                else:
                    self.game_time_bank.assigned_trial_budgets.append(base_trials)
            self._prepare_posterior(view)
            reserve_ms = self.search_decision_deadline_reserve_ms
            if self.total_decision_deadline_ms is not None:
                elapsed_ms = (time.perf_counter() - decision_started) * 1000.0
                self.rollout_depth_ms_cap = self._remaining_decision_budget_ms(
                    self.rollout_depth_ms_cap,
                    self.total_decision_deadline_ms,
                    elapsed_ms,
                    reserve_ms,
                )
            elif self.opponent_rack_model in (
                "resample_move_observed_play", "draw_conditioned_observed_play",
            ) and self._current_rack_posterior is not None:
                self.rollout_depth_ms_cap = max(
                    0.0, rollout_cap - self._current_rack_posterior.sampling_seconds * 1000.0,
                )
            move = self._choose_impl(view)
        finally:
            # Allocation and inference can fail before the search starts.
            # Restore first so that even a failing debit cannot leak a cap.
            self.rollout_depth_ms_cap = rollout_cap
            self.trials = base_trials
            self.total_decision_deadline_ms = rollout_deadline
            self._active_decision_started = previous_started
            if game_bank_cap_ms is not None:
                elapsed_ms = (time.perf_counter() - full_decision_started) * 1000.0
                self.game_time_bank.debit(elapsed_ms)
        if move is not None and move.kind == "play" and len(move.placements) == 7:
            self.cumulative_realized_bingos += 1
        if (
            active_decision_deadline_ms is not None
            and decision_started is not None
            and self.last_stats is not None
        ):
            elapsed_ms = (time.perf_counter() - decision_started) * 1000.0
            self.last_stats.decision_deadline_overrun_ms = max(
                0.0, elapsed_ms - active_decision_deadline_ms
            )
            self.cumulative_decision_deadline_overrun_ms += (
                self.last_stats.decision_deadline_overrun_ms
            )
            self.cumulative_decision_deadline_overrun_count += int(
                self.last_stats.decision_deadline_overrun_ms > 0.0
            )
            self.cumulative_decision_deadline_overrun_gt100_count += int(
                self.last_stats.decision_deadline_overrun_ms > 100.0
            )
            self.max_decision_deadline_overrun_ms = max(
                self.max_decision_deadline_overrun_ms,
                self.last_stats.decision_deadline_overrun_ms,
            )
        if self.opponent_rack_model != "uniform":
            self._belief_previous_view = view
            self._belief_previous_move = move
        full_decision_wall_ms = (time.perf_counter() - full_decision_started) * 1000.0
        completed_stats = (
            self.last_stats if self.decision_index > initial_decision_index else None
        )
        if completed_stats is not None:
            completed_stats.full_decision_wall_ms = full_decision_wall_ms
        self.cumulative_root_movegen_ms_by_decision.append(
            float(completed_stats.root_movegen_ms) if completed_stats is not None else 0.0
        )
        self.cumulative_native_search_call_ms_by_decision.append(
            float(completed_stats.native_search_call_ms) if completed_stats is not None else 0.0
        )
        self.cumulative_full_decision_wall_ms_by_decision.append(full_decision_wall_ms)
        return move

    def _choose_impl(self, view: PublicView) -> Move:
        started = time.perf_counter()
        self.last_rollout_lead = None
        self.last_decision_trace = None
        self.last_decision_diagnostics = None
        move_gen_context.clear_board_gen_context_cache()
        stats = SearchStats(candidates=self.candidates, trials=self.trials)
        posterior = self._current_rack_posterior
        if posterior is not None:
            started -= posterior.sampling_seconds
            stats.posterior_updates = int(posterior.updated)
            stats.posterior_particles = posterior.particle_count
            stats.posterior_effective_sample_size = posterior.effective_sample_size
            stats.posterior_choice_survivors = posterior.choice_survivors
            stats.posterior_sampling_seconds = posterior.sampling_seconds
            stats.posterior_fallbacks = int(not posterior.updated)
            stats.posterior_resampling_events = posterior.resampling_events
            stats.posterior_history_length = posterior.history_length
            stats.posterior_valid_particles = posterior.valid_particle_count
            stats.posterior_proposal_normalizer = posterior.proposal_normalizer_mean
            stats.posterior_fallback_reason = posterior.fallback_reason
            stats.resample_move_attempted = posterior.resample_move_attempted
            stats.resample_move_accepted = posterior.resample_move_accepted
            stats.resample_move_unique_before = posterior.resample_move_unique_before
            stats.resample_move_unique_after = posterior.resample_move_unique_after
            stats.resample_move_ess_before = posterior.resample_move_ess_before
            stats.resample_move_ess_after = posterior.resample_move_ess_after
            stats.resample_move_complete = posterior.resample_move_complete
            stats.resample_move_eligible = posterior.resample_move_eligible
            stats.draw_conditioned_eligible = posterior.draw_conditioned_eligible
            stats.draw_conditioned_full_update = posterior.draw_conditioned_full_update
            self.cumulative_posterior_updates += int(posterior.updated)
            self.cumulative_posterior_fallbacks += int(not posterior.updated)
        if self.opponent_rack_model != "uniform" and not self._rust_rollout_eligible():
            raise ValueError("opponent rack belief requires the Rust depth-2 court")
        if self.search_depth2_mccfr_rack_response and not self._rust_rollout_eligible():
            raise ValueError("search_depth2_mccfr_rack_response requires the Rust depth-2 court")
        if self.search_depth2_ismcts_rack_response and not self._rust_rollout_eligible():
            raise ValueError("search_depth2_ismcts_rack_response requires the Rust depth-2 court")
        if self.search_depth2_movegen_context_cache and not self._rust_rollout_eligible():
            raise ValueError("search_depth2_movegen_context_cache requires the Rust depth-2 court")
        if self.search_depth2_parallel_inner_movegen and not self._rust_rollout_eligible():
            raise ValueError("search_depth2_parallel_inner_movegen requires the Rust depth-2 court")
        if self.search_gumbel_root_policy_improvement and not self._rust_rollout_eligible():
            raise ValueError("search_gumbel_root_policy_improvement requires the Rust depth-2 court")
        if self.depth2_peg1_preendgame and not self._rust_rollout_eligible():
            raise ValueError("depth2_peg1_preendgame requires the Rust depth-2 court")
        if (self.depth2_peg1_iterative_tt or self.depth2_peg1_lmr or self.depth2_peg1_aspiration or self.depth2_peg1_pvs) and not self._rust_rollout_eligible():
            raise ValueError("depth2_peg1_iterative_tt requires the Rust depth-2 court")
        if self.exact_endgame and public_view_exact_eligible(
            view, self.exact_endgame_tile_threshold
        ):
            exact_started = time.perf_counter()
            try:
                game = game_from_public_view(view)
                if rust_engine_enabled():
                    if (
                        self.total_decision_deadline_ms is not None
                        and self._active_decision_started is not None
                    ):
                        from .native_bridge import native_solve_exact_bounded

                        elapsed_ms = (time.perf_counter() - self._active_decision_started) * 1000.0
                        exact_budget_ms = self._remaining_decision_budget_ms(
                            self.total_decision_deadline_ms,
                            self.total_decision_deadline_ms,
                            elapsed_ms,
                            self.search_decision_deadline_reserve_ms,
                        )
                        result, completed, exact_elapsed_ms = native_solve_exact_bounded(
                            game,
                            time_budget_ms=int(exact_budget_ms),
                            root_player=view.player,
                            max_rack_tiles=self.exact_endgame_tile_threshold,
                            preserve_completed_root_action=self.exact_endgame_keep_completed_action,
                            root_order=self.exact_endgame_root_order,
                        )
                        stats.exact_seconds = exact_elapsed_ms / 1000.0
                        stats.exact_solves = int(completed)
                        stats.exact_endgame_fallback = not completed
                    else:
                        from .native_bridge import native_solve_exact

                        result = native_solve_exact(
                            game,
                            root_player=view.player,
                            max_rack_tiles=self.exact_endgame_tile_threshold,
                            root_order=self.exact_endgame_root_order,
                        )
                        stats.exact_seconds = time.perf_counter() - exact_started
                        stats.exact_solves = 1
                else:
                    deadline = None
                    if self.total_decision_deadline_ms is not None:
                        deadline = self._active_decision_started + (
                            self.total_decision_deadline_ms - self.search_decision_deadline_reserve_ms
                        ) / 1000.0
                    result = solve_exact(
                        game,
                        root_player=view.player,
                        tile_threshold=self.exact_endgame_tile_threshold,
                        deadline=deadline,
                    )
                    stats.exact_seconds = time.perf_counter() - exact_started
                    stats.exact_solves = int(result.exact)
                    stats.exact_endgame_fallback = not result.exact
                stats.exact_nodes = result.nodes
                stats.wall_seconds = time.perf_counter() - started
                stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
                self._accumulate_decision_stats(stats)
                self.last_stats = stats
                if result.move is not None:
                    self.last_rollout_lead = None
                    if self.decision_trace:
                        self.last_decision_diagnostics = {
                            "schema": "exact-endgame-decision-v1",
                            "decision_index": int(self.decision_index),
                            "selected_notation": notation(view.board, result.move),
                            "exact_completed": bool(stats.exact_solves),
                            "exact_nodes": int(stats.exact_nodes),
                            "exact_elapsed_ms": float(stats.exact_seconds * 1000.0),
                        }
                    self.decision_index += 1
                    _remember_placement_key(self, result.move)
                    return result.move
            except FuturesTimeoutError:
                stats.exact_seconds = time.perf_counter() - exact_started
                stats.exact_endgame_fallback = True
        bag_count = int(view.bag_count)
        rack_total = len(view.rack) + int(view.opponent_rack_size)
        terminal_rollout_window = (
            1 <= bag_count <= self.terminal_rollout_max_bag
            or (
                bag_count == 0
                and self.terminal_rollout_bagless_min_tiles
                <= rack_total
                <= self.terminal_rollout_bagless_max_tiles
            )
        )
        if self.terminal_rollout_eval and terminal_rollout_window:
            return self._choose_terminal_rollout(view, stats, started)
        if (
            self.bagless_horizon_endgame
            and view.bag_count == 0
            and self.exact_endgame_tile_threshold
            < len(view.rack) + view.opponent_rack_size
            <= 14
        ):
            from .native_bridge import native_bagless_horizon_search

            remaining_ms = max(
                0,
                int(self.rollout_depth_ms_cap - (time.perf_counter() - started) * 1000.0),
            )
            move, horizon = native_bagless_horizon_search(
                view,
                budget_ms=remaining_ms,
                candidates=self.candidates,
                deep_width=4,
                max_depth=6,
                candidate_pool=self.candidate_pool,
                workers=self.bagless_horizon_workers,
                conservation=self.bagless_horizon_conservation,
                fast_stuck_scan=self.bagless_horizon_conservation_fast_scan,
            )
            stats.bagless_horizon_calls = 1
            stats.bagless_horizon_candidate_count = horizon["candidate_count"]
            stats.bagless_horizon_valid_candidates = horizon["valid_candidates"]
            stats.bagless_horizon_completed_depth = horizon["completed_depth"]
            stats.bagless_horizon_nodes = horizon["nodes"]
            stats.bagless_horizon_value = horizon["value"]
            stats.bagless_horizon_fallback = horizon["fallback"]
            stats.bagless_horizon_elapsed_ms = horizon["elapsed_ms"]
            stats.wall_seconds = time.perf_counter() - started
            stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
            self._accumulate_decision_stats(stats)
            self.last_stats = stats
            if self.decision_trace:
                self.last_decision_diagnostics = {
                    "schema": "bagless-horizon-decision-v1",
                    "decision_index": int(self.decision_index),
                    "selected_notation": notation(view.board, move),
                    "candidate_count": int(horizon["candidate_count"]),
                    "completed_depth": int(horizon["completed_depth"]),
                    "nodes": int(horizon["nodes"]),
                    "fallback": bool(horizon["fallback"]),
                    "elapsed_ms": float(horizon["elapsed_ms"]),
                }
            self.decision_index += 1
            _remember_placement_key(self, move)
            return move
        if (
            self.early_rack_board_trajectory_residual
            and int(view.bag_count) >= self.early_rack_board_min_bag
            and int(view.opponent_rack_size) > 0
        ):
            trajectory_move = self._choose_early_rack_board_trajectory(
                view, stats, started
            )
            if trajectory_move is not None:
                stats.wall_seconds = time.perf_counter() - started
                stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
                self._accumulate_decision_stats(stats)
                self.last_stats = stats
                self.decision_index += 1
                _remember_placement_key(self, trajectory_move)
                return trajectory_move
        if (
            self.exact_small_bag_enumeration_max > 0
            and 1 <= int(view.bag_count) <= self.exact_small_bag_enumeration_max
            and int(view.opponent_rack_size) > 0
        ):
            exact_move = self._choose_exact_small_bag(view, stats, started)
            if exact_move is not None:
                stats.wall_seconds = time.perf_counter() - started
                stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
                self._accumulate_decision_stats(stats)
                self.last_stats = stats
                self.decision_index += 1
                _remember_placement_key(self, exact_move)
                return exact_move
        if self.depth2_inner_eval != "score" and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_inner_eval=static_equity requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_transition == "legal_state" and not self._rust_rollout_eligible():
            raise ValueError("legal_state requires the rust depth-2 court")
        if self.search_clock_policy != "flat" and not self._rust_rollout_eligible():
            raise ValueError("non-flat clock policies require the Rust depth-2 court")
        if self.depth2_sequential_halving and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_sequential_halving requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_peg1_worlds and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_peg1_worlds requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_stop99 and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_stop99 requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_reply_topk > 0 and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_reply_topk requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_pure_trials and not self._rust_rollout_eligible():
            raise ValueError("depth2_pure_trials requires the rust depth-2 court")
        if self.depth2_objective == "win_prob" and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_objective=win_prob requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_objective in ("cvar25", "margin_cvar25") and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_objective=cvar25 requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_objective in ("despot", "despot_bound") and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_objective=despot requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self.depth2_objective == "imm_backup" and not self._rust_rollout_eligible():
            raise ValueError("depth2_objective=imm_backup requires SCRABBLE_ENGINE=rust depth-2 rollouts")
        if self.search_depth2_allocator == "serial_top_two_ids_gk16" and not self._rust_rollout_eligible():
            raise ValueError(
                "serial_top_two_ids_gk16 requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
        if self._rust_rollout_eligible():
            from .native_bridge import (
                native_search_choose,
                native_search_choose_depth2,
                native_solve_endgame_outcome_bounded,
                native_solve_exact_fast_bounded,
            )

            if self.adaptive_early_game_depth4:
                effective_rollout_depth = 4 if view.bag_count > 45 else 1
            elif self.rollout_depth == 2:
                effective_rollout_depth = adaptive_late_rollout_depth(
                    view.bag_count + view.opponent_rack_size,
                    self.adaptive_late_game_depth,
                    self.adaptive_late_game_depth_plies,
                )
            else:
                effective_rollout_depth = self.rollout_depth
            stats.rollout_depth_used = effective_rollout_depth
            self.cumulative_rollout_depths.append(effective_rollout_depth)
            if self.rollout_depth in (2, 4, 6) or self.adaptive_late_game_depth:
                if (
                    self.total_decision_deadline_ms is not None
                    and self._active_decision_started is not None
                ):
                    elapsed_ms = (time.perf_counter() - self._active_decision_started) * 1000.0
                    self.rollout_depth_ms_cap = self._remaining_decision_budget_ms(
                        self.rollout_depth_ms_cap,
                        self.total_decision_deadline_ms,
                        elapsed_ms,
                        self.search_decision_deadline_reserve_ms,
                    )
                move = native_search_choose_depth2(
                    view,
                    self,
                    stats=stats,
                    rollout_depth_override=effective_rollout_depth,
                )
            else:
                move = native_search_choose(view, self, stats=stats)
            if (
                self.search_cooperative_movegen_deadline
                and stats.root_movegen_interrupted
                and not stats.depth2_cap_hit
                and self.total_decision_deadline_ms is None
            ):
                # Native root movegen may return an incomplete candidate list.
                # Rebuild the full legal list so search never ranks a prefix.
                root_started = time.perf_counter()
                plays = generate_plays(view.board, view.rack, view.lexicon)
                stats.root_generations += 1
                stats.root_legal_moves = len(plays)
                stats.root_gen_seconds += time.perf_counter() - root_started
                if plays:
                    ranked = _rank_search_candidates(
                        plays,
                        view,
                        candidates=self.candidates,
                        candidate_pool=self.candidate_pool,
                    )
                    move = ranked[0]
            if move is None:
                move = _fallback_exchange(view)
            if (
                self.bagless_wdl_certification
                and int(view.bag_count) == 0
                and self.bagless_wdl_certification_min_tiles
                <= len(view.rack) + int(view.opponent_rack_size)
                <= self.bagless_wdl_certification_max_tiles
                and abs(
                    int(view.scores[view.player] - view.scores[1 - view.player])
                )
                <= self.bagless_wdl_certification_margin_limit
            ):
                move = self._apply_bagless_wdl_certification(
                    view, move, stats, started
                )
            if (
                self.early_rack_board_same_rack_correction
                and self.early_rack_board_correction_shrink > 0.0
                and int(view.bag_count) >= self.early_rack_board_min_bag
                and int(view.opponent_rack_size) > 0
            ):
                move = self._apply_early_rack_board_same_rack_correction(
                    view, move, stats, started
                )
            if (
                self.learned_score_sacrifice_guard
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
            ):
                move = self._apply_learned_score_sacrifice_guard(
                    view, move, stats, started
                )
            if (
                self.bingo_access_residual
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
            ):
                move = self._apply_bingo_access_residual(
                    view, move, stats, started
                )
            if (
                self.mlmc_turn_pair
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_mlmc_turn_pair(
                    view, move, stats, started
                )
            if (
                self.a101_paired_advantage
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a101_paired_advantage(
                    view, move, stats, started
                )
            if (
                self.a102_direct_match_equity
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a102_direct_match_equity(
                    view, move, stats, started
                )
            if (
                self.a104_td_afterstate
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a104_td_afterstate(
                    view, move, stats, started
                )
            if (
                self.a105_sparse_pairs
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a105_sparse_pairs(
                    view, move, stats, started
                )
            if (
                self.a106_future_points
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a106_future_points(
                    view, move, stats, started
                )
            if (
                self.a107_policy_distill
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a107_policy_distill(
                    view, move, stats, started
                )
            if (
                self.a133_edge_migration
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a133_edge_migration(
                    view, move, stats, started
                )
            if (
                self.a141_bingo_cost
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a141_bingo_cost(
                    view, move, stats, started
                )
            if (
                self.value104_option_value
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_value104_option_value(
                    view, move, stats, started
                )
            if (
                self.recovery111_price
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_recovery111_price(
                    view, move, stats, started
                )
            if (
                self.value109_event_hazards
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_value109_event_hazards(
                    view, move, stats, started
                )
            if (
                self.recovery112_dupclear
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_recovery112_dupclear(
                    view, move, stats, started
                )
            if (
                self.g01_same_score_geometry
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_g01_same_score_geometry(
                    view, move, stats, started
                )
            if (
                self.a103_quantile_forecast
                and int(view.bag_count) >= 20
                and int(view.opponent_rack_size) > 0
                and move is not None
            ):
                move = self._apply_a103_quantile_forecast(
                    view, move, stats, started
                )
            anytime_exact_attempted = False
            anytime_exact_completed = False
            anytime_exact_nodes = 0
            anytime_exact_ms = 0.0
            anytime_win_certificate_requested_ms = int(
                self.exact_endgame_anytime_win_certificate_ms
            )
            anytime_win_certificate_attempted = False
            anytime_win_certificate_completed = False
            anytime_win_certificate_nodes = 0
            anytime_win_certificate_ms = 0.0
            anytime_tiles = self.exact_endgame_anytime_tiles
            anytime_total = len(view.rack) + int(view.opponent_rack_size)
            if (
                anytime_tiles > 0
                and self.exact_endgame
                and int(view.bag_count) == 0
                and 0 < anytime_total <= anytime_tiles
                and move is not None
            ):
                if self._active_decision_started is not None and self.total_decision_deadline_ms is not None:
                    elapsed_ms = (time.perf_counter() - self._active_decision_started) * 1000.0
                    remaining_ms = (
                        self.total_decision_deadline_ms
                        - elapsed_ms
                        - self.search_decision_deadline_reserve_ms
                        - 15.0
                    )
                else:
                    elapsed_ms = (time.perf_counter() - started) * 1000.0
                    remaining_ms = self.rollout_depth_ms_cap - elapsed_ms - 15.0
                remaining_ms = max(0.0, remaining_ms)
                game = None
                anytime_settled = False
                if remaining_ms >= 5.0:
                    win_certificate_reserve_ms = (
                        float(anytime_win_certificate_requested_ms)
                        if anytime_win_certificate_requested_ms > 0
                        else 0.0
                    )
                    spread_budget_ms = (
                        remaining_ms - win_certificate_reserve_ms
                        if win_certificate_reserve_ms > 0
                        else remaining_ms
                    )
                    if spread_budget_ms >= 5.0:
                        anytime_exact_attempted = True
                        exact_started = time.perf_counter()
                        try:
                            game = game_from_public_view(view)
                            result, completed, elapsed_native_ms = native_solve_exact_fast_bounded(
                                game,
                                time_budget_ms=int(spread_budget_ms),
                                root_player=view.player,
                                max_rack_tiles=anytime_tiles,
                                preserve_completed_root_action=False,
                                root_order=0,
                            )
                            anytime_exact_ms = (time.perf_counter() - exact_started) * 1000.0
                            anytime_exact_nodes = int(result.nodes)
                            stats.exact_seconds += anytime_exact_ms / 1000.0
                            stats.exact_nodes += int(result.nodes)
                            stats.exact_solves += int(bool(completed))
                            if completed and result.move is not None:
                                move = result.move
                                anytime_exact_completed = True
                                anytime_settled = True
                        except Exception:
                            anytime_exact_ms = (time.perf_counter() - exact_started) * 1000.0
                    if (
                        anytime_win_certificate_requested_ms > 0
                        and not anytime_settled
                    ):
                        if (
                            self._active_decision_started is not None
                            and self.total_decision_deadline_ms is not None
                        ):
                            elapsed_total_ms = (
                                time.perf_counter() - self._active_decision_started
                            ) * 1000.0
                            cert_remaining_ms = (
                                self.total_decision_deadline_ms
                                - elapsed_total_ms
                                - self.search_decision_deadline_reserve_ms
                                - 15.0
                            )
                        else:
                            elapsed_total_ms = (time.perf_counter() - started) * 1000.0
                            cert_remaining_ms = (
                                self.rollout_depth_ms_cap - elapsed_total_ms - 15.0
                            )
                        cert_budget_ms = min(
                            float(anytime_win_certificate_requested_ms),
                            max(0.0, cert_remaining_ms),
                        )
                        if cert_budget_ms >= 5.0:
                            anytime_win_certificate_attempted = True
                            cert_started = time.perf_counter()
                            try:
                                if game is None:
                                    game = game_from_public_view(view)
                                (
                                    cert_category,
                                    cert_move,
                                    cert_completed,
                                    cert_nodes,
                                    cert_elapsed_native_ms,
                                ) = native_solve_endgame_outcome_bounded(
                                    game,
                                    time_budget_ms=int(cert_budget_ms),
                                    root_player=view.player,
                                    max_rack_tiles=anytime_tiles,
                                )
                                anytime_win_certificate_ms = (
                                    time.perf_counter() - cert_started
                                ) * 1000.0
                                anytime_win_certificate_nodes = int(cert_nodes)
                                stats.exact_win_certificate_nodes += int(cert_nodes)
                                stats.exact_win_certificate_seconds += (
                                    anytime_win_certificate_ms / 1000.0
                                )
                                if (
                                    cert_completed
                                    and cert_category == 1
                                    and cert_move is not None
                                ):
                                    move = cert_move
                                    anytime_win_certificate_completed = True
                                    anytime_settled = True
                            except Exception:
                                anytime_win_certificate_ms = (
                                    time.perf_counter() - cert_started
                                ) * 1000.0
                    stats.exact_win_certificate_attempted = bool(
                        anytime_win_certificate_attempted
                    )
                    stats.exact_win_certificate_completed = bool(
                        anytime_win_certificate_completed
                    )
                    if (
                        anytime_exact_attempted or anytime_win_certificate_attempted
                    ) and not anytime_settled:
                        stats.exact_endgame_fallback = True
            if self.decision_trace:
                root_ids = list(stats.depth2_candidate_root_ids)
                visits = list(stats.depth2_candidate_visits)
                elapsed = list(stats.depth2_candidate_trial_elapsed_ms)
                mean_values = list(stats.depth2_candidate_mean_values)
                selected_root_id = _native_root_identity(move)
                self.last_decision_diagnostics = {
                    "schema": "native-depth2-root-work-v1",
                    "decision_index": int(self.decision_index),
                    "tiles_unseen": int(view.bag_count + view.opponent_rack_size),
                    "rollout_depth_used": int(stats.rollout_depth_used),
                    "selected_notation": notation(view.board, move) if move is not None else None,
                    "selected_root_id": selected_root_id,
                    "selected_index": stats.depth2_selected_candidate_index,
                    "cap_hit": bool(stats.depth2_cap_hit),
                    "exact_anytime_attempted": bool(anytime_exact_attempted),
                    "exact_anytime_completed": bool(anytime_exact_completed),
                    "exact_anytime_nodes": int(anytime_exact_nodes),
                    "exact_anytime_ms": float(anytime_exact_ms),
                    "exact_anytime_win_certificate_requested_ms": int(
                        anytime_win_certificate_requested_ms
                    ),
                    "exact_anytime_win_certificate_attempted": bool(
                        anytime_win_certificate_attempted
                    ),
                    "exact_anytime_win_certificate_completed": bool(
                        anytime_win_certificate_completed
                    ),
                    "exact_anytime_win_certificate_nodes": int(
                        anytime_win_certificate_nodes
                    ),
                    "exact_anytime_win_certificate_ms": float(
                        anytime_win_certificate_ms
                    ),
                    "candidate_count": len(root_ids),
                    "candidates": [
                        {
                            "candidate_index": index,
                            "root_id": root_id,
                            "observed_trials": visits[index] if index < len(visits) else None,
                            "mean_utility": mean_values[index] if index < len(mean_values) else None,
                            "trial_elapsed_ms": elapsed[index] if index < len(elapsed) else [],
                        }
                        for index, root_id in enumerate(root_ids)
                    ],
                }
            stats.wall_seconds = time.perf_counter() - started
            stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
            if self.total_decision_deadline_ms is not None:
                stats.decision_deadline_overrun_ms = max(
                    0.0, stats.rollout_elapsed_ms - self.total_decision_deadline_ms
                )
            self._accumulate_decision_stats(stats)
            self.last_stats = stats
            self.decision_index += 1
            if move is not None:
                if self.consider_exchanges and move.kind == "play":
                    exchanged = _exchange_if_strictly_better(view, move)
                    if exchanged is not None:
                        move = exchanged
                if self.decision_trace and self.last_decision_diagnostics is not None:
                    trace = self.last_decision_diagnostics
                    trace["native_selected_notation"] = trace.get("selected_notation")
                    final_root_id = _native_root_identity(move)
                    trace["selected_notation"] = notation(view.board, move)
                    trace["selected_root_id"] = final_root_id
                    root_ids = [candidate["root_id"] for candidate in trace["candidates"]]
                    trace["selected_index"] = (
                        root_ids.index(final_root_id) if final_root_id in root_ids else None
                    )
                _remember_placement_key(self, move)
                return move
            return _fallback_exchange(view)
        root_started = time.perf_counter()
        plays = generate_plays(view.board, view.rack, view.lexicon)
        stats.root_generations += 1
        stats.root_gen_seconds = time.perf_counter() - root_started
        stats.root_legal_moves = len(plays)
        if not plays:
            stats.wall_seconds = time.perf_counter() - started
            stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
            self._accumulate_decision_stats(stats)
            self.last_stats = stats
            self.decision_index += 1
            return _fallback_exchange(view)
        if self.immediate_rackout_override:
            immediate_rackout = _immediate_winning_rackout(view, plays)
            if immediate_rackout is not None:
                stats.immediate_rackout_override = True
                stats.wall_seconds = time.perf_counter() - started
                stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
                if self.total_decision_deadline_ms is not None:
                    stats.decision_deadline_overrun_ms = max(
                        0.0, stats.rollout_elapsed_ms - self.total_decision_deadline_ms
                    )
                self._accumulate_decision_stats(stats)
                self.last_stats = stats
                self.decision_index += 1
                _remember_placement_key(self, immediate_rackout)
                return immediate_rackout
        ranked = _rank_search_candidates(
            plays,
            view,
            candidates=self.candidates,
            candidate_pool=self.candidate_pool,
        )
        if self.rollout_depth == 2 and self.depth2_pv_candidate_first:
            ranked = _reorder_pv_candidate_first(ranked, self._last_chosen_placement_key)
        if self.search_depth2_allocator in ("uniform_fixed12", "paired_sequential_halving"):
            stats.depth2_candidate_root_ids = [stable_candidate_id(move) for move in ranked]
        rollout_depth = self.rollout_depth
        if (
            rollout_depth == 2
            and self.depth2_equity_gap_max is not None
            and _equity_gap_top2(view, ranked) > self.depth2_equity_gap_max
        ):
            rollout_depth = 1
            stats.depth2_equity_gated = True
        depth2_trials_per_root = (
            _candidate_adaptive_trials(
                self.candidate_pool, self.candidates, self.trials, len(ranked)
            )
            if rollout_depth == 2
            else self.trials
        )
        best = ranked[0]
        best_value = -10**18
        trial_samples: list[list[Tile]] | None = None
        decision_seed = 0
        if self.isolated_trial_sampling:
            decision_seed = decision_sampling_seed(self._search_seed, self.decision_index)
            if self.pair_trial_samples:
                sampling_started = time.perf_counter()
                trial_samples = paired_trial_racks(
                    view.unseen,
                    view.opponent_rack_size,
                    depth2_trials_per_root,
                    decision_seed,
                )
                stats.sampling_seconds += time.perf_counter() - sampling_started
                stats.sample_draws = depth2_trials_per_root
        elif self.pair_trial_samples and self._current_rack_posterior is None:
            trial_samples = [
                _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)
                for _ in range(depth2_trials_per_root)
            ]
        if rollout_depth == 2 and self.reply_eval == "minimax_regret":
            from .robust_reply_online import choose_minimax_regret_reply

            remaining_ms = max(
                1.0,
                self.rollout_depth_ms_cap - (time.perf_counter() - started) * 1000.0,
            )
            best, self.last_m695_stats = choose_minimax_regret_reply(
                view,
                ranked,
                seed=self._search_seed,
                decision_index=self.decision_index,
                budget_ms=remaining_ms,
                sampler=_sample_tiles,
            )
        elif rollout_depth == 1 and self.equity_reply_flip:
            best = self._evaluate_equity_reply_flip(view, ranked, trial_samples, decision_seed, stats)
        elif rollout_depth == 1:
            equity_value: float | None = None
            trace_candidates: list[CandidateRecord] | None = [] if self.decision_trace else None
            for move in ranked:
                after = view.board.copy()
                for placement in move.placements:
                    after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
                total = 0.0
                candidate_id = stable_candidate_id(move) if self.isolated_trial_sampling else 0
                trial_records: list[TrialRecord] | None = [] if trace_candidates is not None else None
                traced_leave = 0.0
                if trial_records is not None:
                    traced_leave = leave_value(
                        remaining_letters(view.rack, move.placements),
                        lexicon_name=view.lexicon.name,
                    )
                for trial_index in range(self.trials):
                    stats.simulations += 1
                    if trial_samples is not None:
                        sampled = trial_samples[trial_index]
                    elif self.isolated_trial_sampling:
                        sample_started = time.perf_counter()
                        sampled = independent_candidate_trial_rack(
                            view.unseen,
                            view.opponent_rack_size,
                            decision_seed,
                            candidate_id,
                            trial_index,
                        )
                        stats.sampling_seconds += time.perf_counter() - sample_started
                        stats.sample_draws += 1
                    else:
                        sampled = _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)
                    value = _rollout_trial_value(
                        view,
                        move,
                        after,
                        sampled,
                        reply_eval=self.reply_eval,
                        rollout_utility=self.rollout_utility,
                        stats=stats,
                    )
                    total += value
                    if trial_records is not None:
                        trial_records.append(
                            _trial_record(
                                view,
                                move,
                                sampled,
                                trial_index,
                                value,
                                traced_leave,
                                reply_eval=self.reply_eval,
                                rollout_utility=self.rollout_utility,
                            )
                        )
                mean = total / self.trials
                if move is ranked[0]:
                    equity_value = mean
                if mean > best_value:
                    best_value = mean
                    best = move
                if trace_candidates is not None and trial_records is not None:
                    trace_candidates.append(
                        _candidate_record(view, move, len(trace_candidates), trial_records, mean)
                    )
            self.last_rollout_lead = None if equity_value is None else best_value - equity_value
            if not _keep_rollout_override(
                self.last_rollout_lead,
                self.equity_lead_floor,
                best is ranked[0],
            ):
                best = ranked[0]
            best = _apply_score_sacrifice_guard(best, ranked[0], self.reject_score_sacrifice_override)
            if trace_candidates:
                selected_index = next(index for index, move in enumerate(ranked) if move is best)
                self.last_decision_trace = _finish_decision_trace(
                    view,
                    trace_candidates,
                    selected_index,
                    formula=_utility_formula(self.reply_eval, self.rollout_utility),
                    trial_count=self.trials,
                )
                native_available_without_trace = self._rust_rollout_eligible(
                    ignore_decision_trace=True
                )
                self.last_decision_trace.extras.update(
                    {
                        "execution_backend": "python",
                        "native_backend_eligible_without_trace": native_available_without_trace,
                        "trace_changes_backend": native_available_without_trace
                        and self.rollout_depth == 1,
                    }
                )
        elif self.reply_eval != "minimax_regret":
            best = self._evaluate_depth2(
                view,
                ranked,
                trial_samples,
                decision_seed,
                stats,
                started,
                depth2_trials_per_root,
            )
            best = _apply_score_sacrifice_guard(best, ranked[0], self.reject_score_sacrifice_override)
        if self.decision_trace and self.last_decision_diagnostics is not None:
            trace = self.last_decision_diagnostics
            evaluator_choice = trace.get("selected_notation")
            final_choice = notation(view.board, best)
            trace["evaluator_selected_notation"] = evaluator_choice
            trace["selected_notation"] = final_choice
            trace["score_sacrifice_guard_overrode_choice"] = evaluator_choice != final_choice
            for candidate in trace.get("candidates", []):
                if candidate.get("notation") == final_choice:
                    trace["selected_index"] = candidate["candidate_index"]
                    break
        stats.board_gen_context_lookups = move_gen_context.context_lookups
        stats.board_gen_context_hits = move_gen_context.context_hits
        stats.wall_seconds = time.perf_counter() - started
        stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
        self._accumulate_decision_stats(stats)
        self.last_stats = stats
        self.decision_index += 1
        _remember_placement_key(self, best)
        return best

    def _evaluate_equity_reply_flip(self, view, ranked, trial_samples, decision_seed, stats) -> Move:
        samples: list[list[list[Tile]]] = []
        for move in ranked:
            candidate_id = stable_candidate_id(move) if self.isolated_trial_sampling else 0
            drawn = [
                self._sample_trial(view, stats, trial_samples, decision_seed, candidate_id, trial)
                for trial in range(self.trials)
            ]
            samples.append(drawn)
        score_means = [self._mean_reply_value(view, move, drawn, stats, equity_reply=False) for move, drawn in zip(ranked, samples)]
        if self.equity_reply_scope == "all":
            means = [self._mean_reply_value(view, move, drawn, stats, equity_reply=True) for move, drawn in zip(ranked, samples)]
        else:
            winner = max(range(len(score_means)), key=lambda index: (score_means[index], -index))
            means = list(score_means)
            for index in {0, winner}:
                means[index] = self._mean_reply_value(view, ranked[index], samples[index], stats, equity_reply=True)
        chosen = flip_index(means, 0)
        self.last_rollout_lead = means[chosen] - means[0]
        best = ranked[chosen]
        if not _keep_rollout_override(self.last_rollout_lead, self.equity_lead_floor, best is ranked[0]):
            best = ranked[0]
        return _apply_score_sacrifice_guard(best, ranked[0], self.reject_score_sacrifice_override)

    def _mean_reply_value(self, view, move, drawn, stats, *, equity_reply: bool) -> float:
        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        total = 0.0
        leave = leave_value(
            remaining_letters(view.rack, move.placements),
            lexicon_name=view.lexicon.name,
        )
        for sampled in drawn:
            stats.simulations += 1
            if equity_reply:
                reply_score = _equity_reply_score(after, sampled, view.lexicon, stats)
            else:
                reply_started = time.perf_counter()
                reply_summary = generate_plays_max_score(after, sampled, view.lexicon)
                stats.reply_seconds += time.perf_counter() - reply_started
                stats.opponent_reply_generations += 1
                stats.opponent_reply_max_score_calls += 1
                stats.opponent_legal_moves_total += reply_summary.count
                if reply_summary.count > stats.opponent_legal_moves_max:
                    stats.opponent_legal_moves_max = reply_summary.count
                reply_score = reply_summary.max_score
            total += move.score - reply_score + leave
        return total / self.trials

    def _sample_trial(
        self,
        view: PublicView,
        stats: SearchStats,
        trial_samples: list[list[Tile]] | None,
        decision_seed: int,
        candidate_id: int,
        trial_index: int,
    ) -> list[Tile]:
        if trial_samples is not None:
            return trial_samples[trial_index]
        if self.isolated_trial_sampling:
            sample_started = time.perf_counter()
            sampled = independent_candidate_trial_rack(
                view.unseen,
                view.opponent_rack_size,
                decision_seed,
                candidate_id,
                trial_index,
            )
            stats.sampling_seconds += time.perf_counter() - sample_started
            stats.sample_draws += 1
            return sampled
        weight = self.leave_weighted_rack_sample
        if weight > 0:
            from .klv2_reader import lexicon_uses_klv2

            if lexicon_uses_klv2(view.lexicon.name):
                return _sample_tiles_leave_weighted(
                    view.unseen,
                    view.opponent_rack_size,
                    self.rng,
                    weight,
                    lexicon_name=view.lexicon.name,
                )
        return _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)

    def _evaluate_depth2(
        self,
        view: PublicView,
        ranked: list[Move],
        trial_samples: list[list[Tile]] | None,
        decision_seed: int,
        stats: SearchStats,
        started: float,
        trials_per_root: int,
    ) -> Move:
        """Trial-major legacy depth-2. Partial depth-2 utilities are discarded."""
        if self.search_depth2_allocator in ("uniform_fixed12", "paired_sequential_halving"):
            stats.depth2_candidate_root_ids = [stable_candidate_id(move) for move in ranked]
        afters = []
        candidate_ids: list[int] = []
        for move in ranked:
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            afters.append(after)
            candidate_ids.append(stable_candidate_id(move) if self.isolated_trial_sampling else 0)
        totals = [0.0] * len(ranked)
        full_trials_by_root = [0] * len(ranked) if self.decision_trace else None
        fallback_trials_by_root = [0] * len(ranked) if self.decision_trace else None
        margin_bias = _match_margin_bias(view, self.match_margin_weight)
        trial_alloc = _depth2_trial_allocation(
            view, ranked, trials_per_root, self.depth2_trial_rebalance_top_k
        )
        if self.candidate_pool in (
            "equity4_score8", "equity4_score8_budget96", "equity4_score8_capfill",
            "equity_score_union_capfill",
        ):
            stats.depth2_candidate_visits = list(trial_alloc)
        cap_hit = False
        logged_failure = False

        def _run_one_trial(cand_index: int, move: Move, trial_index: int) -> None:
            nonlocal cap_hit, logged_failure
            stats.simulations += 1
            sampled = self._sample_trial(
                view,
                stats,
                trial_samples,
                decision_seed,
                candidate_ids[cand_index],
                trial_index,
            )
            legal = len(sampled) == view.opponent_rack_size and multiset_legal_sample(view.unseen, sampled)
            use_depth1 = cap_hit or not legal or _cap_reached(started, self.rollout_depth_ms_cap)
            if not use_depth1:
                rng_after_sample = self.rng.getstate()
                try:
                    value, completed = _depth2_trial_value(
                        view,
                        move,
                        afters[cand_index],
                        sampled,
                        self.rng,
                        stats,
                        started=started,
                        cap_ms=self.rollout_depth_ms_cap,
                        reply_eval=self.reply_eval,
                        depth2_reply_tau=self.depth2_reply_tau,
                        margin_bias=margin_bias,
                    )
                except (Exception, IllegalMove) as exc:
                    self.rng.setstate(rng_after_sample)
                    completed = False
                    value = 0.0
                    if not logged_failure:
                        logger.warning("depth-2 rollout failed; falling back to depth-1: %s", exc)
                        logged_failure = True
                if completed:
                    stats.depth2_trials_full += 1
                    if full_trials_by_root is not None:
                        full_trials_by_root[cand_index] += 1
                    totals[cand_index] += value
                    return
                self.rng.setstate(rng_after_sample)
                cap_hit = True
                stats.depth2_cap_hit = True
            elif _cap_reached(started, self.rollout_depth_ms_cap) or cap_hit:
                cap_hit = True
                stats.depth2_cap_hit = True
            stats.depth2_trials_fallback_depth1 += 1
            if fallback_trials_by_root is not None:
                fallback_trials_by_root[cand_index] += 1
            totals[cand_index] += _rollout_trial_value(
                view,
                move,
                afters[cand_index],
                sampled,
                reply_eval=self.reply_eval,
                rollout_utility=self.rollout_utility,
                stats=stats,
                margin_bias=margin_bias,
            )

        if self.candidate_pool in ("equity4_score8_capfill", "equity_score_union_capfill"):
            actual_counts = [0] * len(ranked)
            stats.depth2_candidate_visits = actual_counts
            while not cap_hit:
                for cand_index, move in enumerate(ranked):
                    if _cap_reached(started, self.rollout_depth_ms_cap):
                        cap_hit = True
                        stats.depth2_cap_hit = True
                        break
                    _run_one_trial(cand_index, move, actual_counts[cand_index])
                    actual_counts[cand_index] += 1
                    if cap_hit:
                        break
            stats.depth2_candidate_visits = list(actual_counts)
        elif self.depth2_trial_rebalance_top_k <= 0:
            for trial_index in range(trials_per_root):
                for cand_index, move in enumerate(ranked):
                    _run_one_trial(cand_index, move, trial_index)
        else:
            for cand_index, move in enumerate(ranked):
                for trial_index in range(trial_alloc[cand_index]):
                    _run_one_trial(cand_index, move, trial_index)
        best = ranked[0]
        best_value = -10**18
        for cand_index, move in enumerate(ranked):
            denominator = (
                stats.depth2_candidate_visits[cand_index]
                if self.candidate_pool in ("equity4_score8_capfill", "equity_score_union_capfill")
                else trial_alloc[cand_index]
            )
            if denominator <= 0:
                continue
            mean = totals[cand_index] / denominator
            if mean > best_value:
                best_value = mean
                best = move
        if self.decision_trace:
            assert full_trials_by_root is not None and fallback_trials_by_root is not None
            selected_index = next(index for index, move in enumerate(ranked) if move is best)
            candidate_rows = []
            for index, move in enumerate(ranked):
                denominator = (
                    stats.depth2_candidate_visits[index]
                    if self.candidate_pool in ("equity4_score8_capfill", "equity_score_union_capfill")
                    else trial_alloc[index]
                )
                candidate_rows.append({
                    "candidate_index": index,
                    "stable_id": stable_candidate_id(move),
                    "notation": notation(view.board, move),
                    "equity_rank": index + 1,
                    "score": int(move.score),
                    "planned_trials": int(trial_alloc[index]),
                    "observed_trials": int(full_trials_by_root[index] + fallback_trials_by_root[index]),
                    "completed_depth2_trials": int(full_trials_by_root[index]),
                    "fallback_depth1_trials": int(fallback_trials_by_root[index]),
                    "mean_utility": None if denominator <= 0 else float(totals[index] / denominator),
                })
            self.last_decision_diagnostics = {
                "schema": "depth2-root-decision-v1",
                "decision_index": int(self.decision_index),
                "selected_index": selected_index,
                "selected_notation": notation(view.board, best),
                "equity_top_notation": notation(view.board, ranked[0]),
                "cap_hit": bool(cap_hit),
                "rollout_depth_ms_cap": float(self.rollout_depth_ms_cap),
                "candidates": candidate_rows,
            }
        return best


def make_agent(name: str, seed: int = 0, candidates: int = 6, trials: int = 4):
    if name == "random":
        return RandomAgent(seed, mode="plays")
    if name == "uniform":
        return RandomAgent(seed, mode="uniform")
    if name == "greedy":
        return GreedyAgent()
    if name == "heuristic":
        return HeuristicAgent()
    if name == "search":
        return SearchAgent(
            seed=seed,
            candidates=candidates,
            trials=trials,
            exact_endgame=True,
            reply_eval="max_score",
        )
    raise ValueError(f"unknown agent {name}")


def _utility_formula(reply_eval: str, rollout_utility: str) -> str:
    if reply_eval == "level5_mix":
        return "score - mixed_top3_equity_reply_score + leave"
    if reply_eval == "max_equity":
        return "equity(our_move) - equity(reply)"
    if rollout_utility == "equity_minus_reply_score":
        return "equity(our_move) - reply_score"
    if rollout_utility == "root_playout_spread":
        return "root_playout_spread or score - reply_score + leave"
    if rollout_utility == "legacy_minus_opponent_leave":
        return "score - reply_score + our_leave - opponent_leave"
    if rollout_utility == "max_equity_reply_legacy":
        return "score - max_equity_reply_score + leave"
    return "score - reply_score + leave"


def _trial_record(
    view: PublicView,
    move: Move,
    sampled: list[Tile],
    trial_index: int,
    value: float,
    leave: float,
    *,
    reply_eval: str,
    rollout_utility: str,
) -> TrialRecord:
    letters = ["?" if tile.is_blank else tile.letter for tile in sampled]
    kind = rollout_utility
    reply: float | None = None
    if reply_eval == "max_score" and rollout_utility in ("legacy", "root_playout_spread"):
        if rollout_utility == "root_playout_spread" and _is_root_playout(view, move, sampled):
            kind = "root_playout_spread"
        else:
            kind = "legacy"
            reply = move.score + leave - value
    elif reply_eval == "max_equity":
        kind = "max_equity"
    return TrialRecord(
        trial_index=trial_index,
        sample_id=sample_identifier(letters),
        sampled_unseen_multiset=canonical_multiset(letters),
        reply_score=reply,
        utility=value,
        utility_kind=kind,
    )


def _native_root_identity(move: Move | None) -> str | None:
    """Mirror Rust's Debug rendering of ``placement_identity`` for trace joins."""
    if move is None:
        return None
    placements = sorted(
        (int(p.row), int(p.col), ord(p.letter) - ord("A"), bool(p.is_blank))
        for p in move.placements
    )
    parts = [
        f"({row}, {col}, {letter}, {'true' if is_blank else 'false'})"
        for row, col, letter, is_blank in placements
    ]
    return "[" + ", ".join(parts) + "]"


def _candidate_record(
    view: PublicView,
    move: Move,
    candidate_index: int,
    trials: list[TrialRecord],
    mean: float,
) -> CandidateRecord:
    leave = leave_value(
        remaining_letters(view.rack, move.placements),
        lexicon_name=view.lexicon.name,
    )
    replies = [trial.reply_score for trial in trials]
    mean_reply = None if any(reply is None for reply in replies) else sum(replies) / len(replies)
    return CandidateRecord(
        candidate_index=candidate_index,
        stable_id=stable_candidate_id(move),
        notation=notation(view.board, move),
        equity_rank=candidate_index + 1,
        equity=equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
        score=move.score,
        leave=leave,
        exposure=exposure_penalty(view.board, move.placements),
        trials=trials,
        mean_utility=mean,
        mean_reply=mean_reply,
        final_rank=0,
    )


def _finish_decision_trace(
    view: PublicView,
    records: list[CandidateRecord],
    selected_index: int,
    *,
    formula: str,
    trial_count: int,
) -> DecisionTrace:
    means = [record.mean_utility for record in records]
    for record, rank in zip(records, ranks_from_means(means), strict=True):
        record.final_rank = rank
    rollout_index = champion_selected_index(means)
    selected = records[selected_index]
    equity_best = records[0]
    delta = None if selected_index == 0 else component_delta(selected, equity_best)
    return DecisionTrace(
        research_artifact=True,
        label="EX-026 decision trace",
        formula=formula,
        trial_count=trial_count,
        selected_index=selected_index,
        selected_notation=selected.notation,
        equity_best_notation=equity_best.notation,
        equity_best_selected=selected_index == 0,
        candidates=records,
        component_delta=delta,
        bag_count=view.bag_count,
        extras={"rollout_index": rollout_index},
    )


def diagnostic_shared_trial_racks(
    unseen: dict,
    size: int,
    trials: int,
    diagnostic_seed: int,
) -> list[list[Tile]]:
    """Shared racks for a diagnostic rescore.

    The generator is a fresh ``random.Random`` per trial. It does not read or
    advance a ``SearchAgent`` RNG or a game bag.
    """
    racks: list[list[Tile]] = []
    for trial_index in range(trials):
        rng = random.Random(mix_seed(diagnostic_seed, trial_index, 0xE026))
        racks.append(_sample_tiles(unseen, size, rng))
    return racks


def evaluate_candidates_on_racks(
    view: PublicView,
    moves: list[Move],
    racks: list[list[Tile]],
    *,
    reply_eval: str = "max_score",
    rollout_utility: str = "legacy",
) -> list[float]:
    """Mean champion utility of each move on one shared rack list. No RNG draws."""
    if not racks:
        raise ValueError("racks")
    if reply_eval == "max_score" and rollout_utility == "legacy" and rust_engine_enabled():
        from .native_bridge import native_max_play_score_batch

        values = []
        for move in moves:
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            replies = native_max_play_score_batch(after, racks, view.lexicon)
            leave = leave_value(
                remaining_letters(view.rack, move.placements),
                lexicon_name=view.lexicon.name,
            )
            values.append(
                move.score + leave - sum(reply.max_score for reply in replies) / len(replies)
            )
        return values
    stats = SearchStats(candidates=len(moves), trials=len(racks))
    means: list[float] = []
    for move in moves:
        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        total = 0.0
        for sampled in racks:
            total += _rollout_trial_value(
                view,
                move,
                after,
                sampled,
                reply_eval=reply_eval,
                rollout_utility=rollout_utility,
                stats=stats,
            )
        means.append(total / len(racks))
    return means


def _is_root_playout(view: PublicView, move: Move, sampled: list[Tile]) -> bool:
    """True only for the EX-014 terminal branch.

    The mover played every tile, the bag cannot refill, and the sample is the
    whole opponent rack. Pass and exchange fail the kind check. A partial
    unseen multiset is not settled here.
    """
    if move.kind != "play" or view.bag_count != 0:
        return False
    if remaining_letters(view.rack, move.placements):
        return False
    if sum(view.unseen.values()) != view.opponent_rack_size:
        return False
    return len(sampled) == view.opponent_rack_size


def _equity_gap_top2(view: PublicView, ranked: list[Move]) -> float:
    if len(ranked) < 2:
        return 0.0
    lex = view.lexicon.name
    top = equity(view.board, view.rack, ranked[0], lexicon_name=lex)
    second = equity(view.board, view.rack, ranked[1], lexicon_name=lex)
    return top - second


def _level5_mix_pick(rack_key: tuple[tuple[str, bool], ...], n_choices: int, weights: tuple[float, ...]) -> int:
    """Deterministic mixed reply among top equity lines (approximates LEVEL5 mixing)."""
    material = "\x1f".join(f"{letter}:{int(is_blank)}" for letter, is_blank in rack_key).encode("utf-8")
    seed = int.from_bytes(hashlib.sha256(material).digest()[:4], "big")
    rng = random.Random(seed)
    return rng.choices(range(n_choices), weights=list(weights), k=1)[0]


def _level5_top_replies(after, sampled: list[Tile], lexicon, stats: SearchStats) -> tuple[list[Move], int]:
    """Return the exact LEVEL5 top-three order using native shortlisting when available."""
    if not rust_engine_enabled():
        plays = generate_plays(after, sampled, lexicon)
        return sorted(
            plays,
            key=lambda reply: (equity(after, sampled, reply, lexicon_name=lexicon.name),
                               reply.score, tie_key(reply)),
            reverse=True,
        )[:3], len(plays)

    from .native_bridge import native_topk_static_equity

    shortlist_size = 32
    shortlist = native_topk_static_equity(after, sampled, lexicon, k=shortlist_size)
    summary = generate_plays_max_score(after, sampled, lexicon)
    plays = [move for _, move in shortlist]
    ranked = sorted(
        plays,
        key=lambda reply: (equity(after, sampled, reply, lexicon_name=lexicon.name),
                           reply.score, tie_key(reply)),
        reverse=True,
    )
    top = ranked[:3]
    # If the top-three equity reaches the shortlist cutoff, unseen tied plays
    # could precede it under Python's full tie key. Preserve exact semantics.
    cutoff = min((float(value) for value, _ in shortlist), default=float("-inf"))
    if len(shortlist) == shortlist_size and len(top) == 3:
        third = equity(after, sampled, top[2], lexicon_name=lexicon.name)
        if third <= cutoff + 1e-9:
            full = generate_plays(after, sampled, lexicon)
            ranked = sorted(
                full,
                key=lambda reply: (equity(after, sampled, reply, lexicon_name=lexicon.name),
                                   reply.score, tie_key(reply)),
                reverse=True,
            )
            top = ranked[:3]
    return top, summary.count


def _rollout_trial_value(
    view: PublicView,
    move: Move,
    after,
    sampled: list[Tile],
    *,
    reply_eval: str,
    rollout_utility: str = "legacy",
    stats: SearchStats,
    margin_bias: float = 0.0,
) -> float:
    if reply_eval == "level5_mix":
        reply_started = time.perf_counter()
        reply_plays, count = _level5_top_replies(after, sampled, view.lexicon, stats)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        stats.opponent_legal_moves_total += count
        if count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = count
        lex = view.lexicon.name
        if not reply_plays:
            reply_score = 0
        else:
            top = reply_plays
            weights = (0.5, 0.3, 0.2)[: len(top)]
            rack_key = tuple((tile.letter, tile.is_blank) for tile in sampled)
            pick = _level5_mix_pick(rack_key, len(top), weights)
            reply = top[pick]
            reply_score = reply.score if reply.kind == "play" else 0
        leave = leave_value(
            remaining_letters(view.rack, move.placements),
            lexicon_name=view.lexicon.name,
        )
        return move.score - reply_score + leave + margin_bias
    if reply_eval == "max_equity":
        reply_started = time.perf_counter()
        reply_plays = generate_plays(after, sampled, view.lexicon)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        count = len(reply_plays)
        stats.opponent_legal_moves_total += count
        if count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = count
        lex = view.lexicon.name
        if reply_plays:
            reply_value = max(
                equity(after, sampled, reply, lexicon_name=lex) for reply in reply_plays
            )
        else:
            reply_value = 0.0
        return equity(view.board, view.rack, move, lexicon_name=lex) - reply_value
    if rollout_utility == "root_playout_spread" and _is_root_playout(view, move, sampled):
        stats.root_playout_trials += 1
        return move.score + 2 * sum(tile.value for tile in sampled)
    if rollout_utility == "legacy_minus_opponent_leave":
        reply_started = time.perf_counter()
        reply_result = generate_plays_best(after, sampled, view.lexicon)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        stats.opponent_reply_max_score_calls += 1
        stats.opponent_legal_moves_total += reply_result.count
        if reply_result.count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = reply_result.count
        lex = view.lexicon.name
        if reply_result.best is not None:
            reply_score = reply_result.best.score
            opp_leave = leave_value(
                remaining_letters(sampled, reply_result.best.placements),
                lexicon_name=lex,
            )
        else:
            reply_score = 0
            opp_leave = leave_value(
                ["?" if tile.is_blank else tile.letter for tile in sampled],
                lexicon_name=lex,
            )
        our_leave = leave_value(
            remaining_letters(view.rack, move.placements),
            lexicon_name=lex,
        )
        return move.score - reply_score + our_leave - opp_leave + margin_bias
    reply_started = time.perf_counter()
    reply_summary = generate_plays_max_score(after, sampled, view.lexicon)
    stats.reply_seconds += time.perf_counter() - reply_started
    stats.opponent_reply_generations += 1
    stats.opponent_reply_max_score_calls += 1
    stats.opponent_legal_moves_total += reply_summary.count
    if reply_summary.count > stats.opponent_legal_moves_max:
        stats.opponent_legal_moves_max = reply_summary.count
    reply_score = reply_summary.max_score
    if rollout_utility == "equity_minus_reply_score":
        return equity(view.board, view.rack, move, lexicon_name=view.lexicon.name) - reply_score
    leave = leave_value(
        remaining_letters(view.rack, move.placements),
        lexicon_name=view.lexicon.name,
    )
    return move.score - reply_score + leave + margin_bias


def _cap_reached(started: float, cap_ms: float) -> bool:
    return (time.perf_counter() - started) * 1000.0 >= cap_ms


def _match_margin_bias(view: PublicView, weight: float | None) -> float:
    if weight is None or weight == 0.0:
        return 0.0
    spread = view.scores[view.player] - view.scores[1 - view.player]
    return weight * spread


def _depth2_trial_allocation(
    view: PublicView,
    ranked: list[Move],
    trials: int,
    rebalance_top_k: int,
) -> list[int]:
    n = len(ranked)
    total = trials * n
    if rebalance_top_k <= 0 or n == 0:
        return [trials] * n
    lex = view.lexicon.name
    k = min(rebalance_top_k, n)
    leader_eq = equity(view.board, view.rack, ranked[0], lexicon_name=lex)
    weights: list[float] = []
    for i in range(k):
        eq = equity(view.board, view.rack, ranked[i], lexicon_name=lex)
        gap = max(0.0, leader_eq - eq)
        weights.append(1.0 / (gap + 1.0))
    weights.extend(1.0 for _ in range(k, n))
    wsum = sum(weights)
    alloc = [max(1, int(round(total * w / wsum))) for w in weights]
    while sum(alloc) > total:
        idx = max(range(n), key=lambda i: (alloc[i], -i))
        if alloc[idx] <= 1:
            break
        alloc[idx] -= 1
    while sum(alloc) < total:
        idx = max(range(n), key=lambda i: weights[i])
        alloc[idx] += 1
    return alloc


def _tile_key(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def _tiles_after_play(rack: list[Tile], placements) -> list[Tile]:
    pool = list(rack)
    for placement in placements:
        found = None
        for index, tile in enumerate(pool):
            if placement.is_blank and tile.is_blank:
                found = index
                break
            if not placement.is_blank and not tile.is_blank and tile.letter == placement.letter:
                found = index
                break
        if found is None:
            raise IllegalMove("rack cannot cover the placed tiles")
        pool.pop(found)
    return pool


def _subtract_keys(bag: Counter, keys: list[str]) -> None:
    for key in keys:
        if bag[key] <= 0:
            raise IllegalMove(f"sample key {key} is not in the simulated bag")
        bag[key] -= 1
        if bag[key] == 0:
            del bag[key]


def _draw_tiles(bag: Counter, count: int, rng: random.Random) -> list[Tile]:
    if count <= 0 or not bag:
        return []
    pool: list[str] = []
    for letter, copies in bag.items():
        pool.extend([letter] * copies)
    rng.shuffle(pool)
    chosen = pool[: min(count, len(pool))]
    _subtract_keys(bag, chosen)
    return [Tile("?", True) if letter == "?" else Tile(letter, False) for letter in chosen]


def _board_after(board, move: Move):
    after = board.copy()
    for placement in move.placements:
        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return after


def _max_score_play(plays: list[Move]) -> Move | None:
    if not plays:
        return None
    return max(plays, key=lambda item: (item.score, tie_key(item)))


def _depth2_reply_temperature(reply_eval: str, projected_reply_bag: int, configured_tau: float) -> float:
    if reply_eval == "equity_softmax_hasty_stream":
        return 2.0
    if reply_eval == "equity_softmax_simming_stream":
        return 6.0
    if reply_eval == "equity_softmax_phase_stream":
        return 6.0 if projected_reply_bag >= 10 else 4.0
    if reply_eval == "equity_softmax_all":
        return 4.0
    return float(configured_tau)


def _opponent_reply_after_our_move(
    after,
    sampled: list[Tile],
    lexicon,
    *,
    reply_eval: str,
    reply_temperature: float = 4.0,
    rng: random.Random,
    stats: SearchStats,
) -> tuple[Move | None, int]:
    """Choose the opponent's ply-1 reply under the configured policy."""
    reply_started = time.perf_counter()
    if reply_eval in ("level5_mix", "equity_softmax_all", "equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream"):
        reply_plays = generate_plays(after, sampled, lexicon)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        count = len(reply_plays)
        stats.opponent_legal_moves_total += count
        if count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = count
        if not reply_plays:
            return None, 0
        if reply_eval == "level5_mix":
            ranked = sorted(
                reply_plays,
                key=lambda reply: (
                    equity(after, sampled, reply, lexicon_name=lexicon.name),
                    reply.score,
                    tie_key(reply),
                ),
                reverse=True,
            )
            top = ranked[:3]
            weights = (0.5, 0.3, 0.2)[: len(top)]
            rack_key = tuple((tile.letter, tile.is_blank) for tile in sampled)
            pick = _level5_mix_pick(rack_key, len(top), weights)
            reply = top[pick]
        else:
            utilities = [equity(after, sampled, play, lexicon_name=lexicon.name) for play in reply_plays]
            maximum = max(utilities)
            weights = [math.exp((value - maximum) / reply_temperature) for value in utilities]
            threshold = rng.random() * sum(weights)
            pick = len(reply_plays) - 1
            for index, weight in enumerate(weights):
                threshold -= weight
                if threshold <= 0.0:
                    pick = index
                    break
            reply = reply_plays[pick]
        reply_score = reply.score if reply.kind == "play" else 0
        return reply, reply_score
    reply_search = generate_plays_best(after, sampled, lexicon)
    stats.reply_seconds += time.perf_counter() - reply_started
    stats.opponent_reply_generations += 1
    stats.opponent_reply_play_generations += 1
    count = reply_search.count
    stats.opponent_legal_moves_total += count
    if count > stats.opponent_legal_moves_max:
        stats.opponent_legal_moves_max = count
    reply = reply_search.best
    if reply is None:
        return None, 0
    return reply, reply.score


def _depth2_trial_value(
    view: PublicView,
    move: Move,
    after,
    sampled: list[Tile],
    rng: random.Random,
    stats: SearchStats,
    *,
    started: float,
    cap_ms: float,
    reply_eval: str = "max_score",
    depth2_reply_tau: float = 10.0,
    margin_bias: float = 0.0,
) -> tuple[float, bool]:
    """One full depth-2 trial. ``(value, False)`` means the cap discarded it.

    Tile draws use an ephemeral copy of ``view.unseen``. Opponent refill runs
    before our ply-2 refill, matching EX-017 §C.5. A no-play reply scores 0
    and leaves the board unchanged.
    """
    if _cap_reached(started, cap_ms):
        return 0.0, False
    bag: Counter = Counter({key: value for key, value in sorted(view.unseen.items()) if value > 0})
    _subtract_keys(bag, [_tile_key(tile) for tile in sampled])
    rack1 = _tiles_after_play(list(view.rack), move.placements)
    if _cap_reached(started, cap_ms):
        return 0.0, False
    reply, reply_score = _opponent_reply_after_our_move(
        after,
        sampled,
        view.lexicon,
        reply_eval=reply_eval,
        reply_temperature=_depth2_reply_temperature(
            reply_eval,
            view.bag_count - min(len(move.placements), view.bag_count),
            depth2_reply_tau,
        ),
        rng=rng,
        stats=stats,
    )
    if _cap_reached(started, cap_ms):
        return 0.0, False
    board = after
    sim_rack = list(sampled)
    if reply is not None:
        board = _board_after(after, reply)
        sim_rack = _tiles_after_play(sim_rack, reply.placements)
    if len(sim_rack) < RACK_SIZE and sum(bag.values()) > 0:
        sim_rack.extend(_draw_tiles(bag, min(RACK_SIZE - len(sim_rack), sum(bag.values())), rng))
    if _cap_reached(started, cap_ms):
        return 0.0, False
    rack2 = list(rack1)
    if view.bag_count > 0 and len(rack2) < RACK_SIZE and sum(bag.values()) > 0:
        rack2.extend(_draw_tiles(bag, min(RACK_SIZE - len(rack2), sum(bag.values())), rng))
    counter_started = time.perf_counter()
    counter_search = generate_plays_best(board, rack2, view.lexicon)
    stats.reply_seconds += time.perf_counter() - counter_started
    stats.our_counter_generations += 1
    if _cap_reached(started, cap_ms):
        return 0.0, False
    counter = counter_search.best
    if counter is None:
        leave2 = leave_value([_tile_key(tile) for tile in rack2], lexicon_name=view.lexicon.name)
        counter_score = 0
    else:
        leave2 = leave_value(
            remaining_letters(rack2, counter.placements),
            lexicon_name=view.lexicon.name,
        )
        counter_score = counter.score
    return move.score - reply_score + counter_score + leave2 + margin_bias, True


def _keep_rollout_override(lead: float | None, floor: float | None, chosen_is_equity: bool) -> bool:
    """Keep a non-equity rollout pick only when its lead clears the floor."""
    if floor is None or chosen_is_equity or lead is None:
        return True
    return lead >= floor


def _apply_score_sacrifice_guard(chosen: Move, equity_top: Move, enabled: bool) -> Move:
    """EX-041: keep equity rank-1 when rollout would override to a lower immediate score.

    Mirrors the frozen EX-035 rule at decision time (Quackle/Macondo static layer first).
    """
    if not enabled or chosen is equity_top:
        return chosen
    if chosen.score < equity_top.score:
        return equity_top
    return chosen


def _constrained_rollout_choice_index(
    scores: list[int] | tuple[int, ...],
    means: list[float] | tuple[float, ...],
    lead_floor: float | None = None,
) -> int | None:
    """Best ranked rollout estimate satisfying static rank one's score floor."""
    if not scores or len(scores) != len(means) or not math.isfinite(float(means[0])):
        return None
    best = 0
    for index in range(1, len(scores)):
        if scores[index] >= scores[0] and math.isfinite(float(means[index])):
            if means[index] > means[best]:
                best = index
    if lead_floor is not None and means[best] - means[0] < lead_floor:
        return 0
    return best


def flip_index(means: list[float], equity_index: int = 0) -> int:
    """Rollout winner only when its mean strictly beats equity rank 1."""
    best = max(range(len(means)), key=lambda index: (means[index], -index))
    if means[best] > means[equity_index]:
        return best
    return equity_index


def _equity_reply_score(board, rack, lexicon, stats: SearchStats) -> int:
    reply_started = time.perf_counter()
    reply_plays = generate_plays(board, rack, lexicon)
    stats.reply_seconds += time.perf_counter() - reply_started
    stats.opponent_reply_generations += 1
    count = len(reply_plays)
    stats.opponent_legal_moves_total += count
    if count > stats.opponent_legal_moves_max:
        stats.opponent_legal_moves_max = count
    if not reply_plays:
        return 0
    reply = max(reply_plays, key=lambda move: (equity(board, rack, move), move.score, tie_key(move)))
    return reply.score


def _exchange_keep_letters(rack: list[Tile] | tuple[Tile, ...], exchanged: tuple[str, ...]) -> list[str]:
    counts = Counter("?" if tile.is_blank else tile.letter for tile in rack)
    for letter in exchanged:
        counts[letter] -= 1
        if counts[letter] < 0:
            raise ValueError(letter)
    kept: list[str] = []
    for letter, count in sorted(counts.items()):
        kept.extend([letter] * count)
    return kept


def _exchange_if_strictly_better(view: PublicView, play: Move) -> Move | None:
    """Exchange when the kept-tile leave beats the chosen play's equity.

    Exchange equity is ``leave(kept tiles)`` (score 0, replacement tiles at the
    leave table's mean). Same scale as ``equity`` for a play.
    """
    if play.kind != "play" or view.bag_count < EXCHANGE_MIN_BAG:
        return None
    play_equity = equity(view.board, view.rack, play, lexicon_name=view.lexicon.name)
    best: Move | None = None
    best_value = play_equity
    for candidate in generate_exchanges(view.rack, view.bag_count):
        kept = _exchange_keep_letters(view.rack, candidate.exchange)
        value = leave_value(kept, lexicon_name=view.lexicon.name)
        if value > best_value:
            best_value = value
            best = candidate
    return best


def _fallback_exchange(view: PublicView) -> Move:
    if view.bag_count < EXCHANGE_MIN_BAG or not view.rack:
        return pass_move()
    ranked = sorted(view.rack, key=lambda tile: (tile_leave(tile), tile.token()))
    chosen = [tile for tile in ranked if tile_leave(tile) < 0.5]
    if not chosen:
        chosen = [ranked[0]]
    letters = tuple(sorted("?" if tile.is_blank else tile.letter for tile in chosen))
    legal = {move.exchange for move in generate_exchanges(view.rack, view.bag_count)}
    if letters not in legal:
        return pass_move()
    return Move(kind="exchange", exchange=letters)


def _reorder_pv_candidate_first(ranked: list[Move], key: tuple | None) -> list[Move]:
    if not key or len(ranked) < 2:
        return ranked
    for index, move in enumerate(ranked):
        if move.placement_key() == key:
            if index == 0:
                return ranked
            return [move] + ranked[:index] + ranked[index + 1 :]
    return ranked


def _remember_placement_key(agent: SearchAgent, move: Move) -> None:
    if move.kind == "play" and move.placements:
        agent._last_chosen_placement_key = move.placement_key()


def _sample_tiles_leave_weighted(
    unseen: dict,
    size: int,
    rng: random.Random,
    weight: float,
    *,
    lexicon_name: str | None,
) -> list[Tile]:
    from .klv2_reader import klv2_leave

    pool: list[str] = []
    for letter, count in sorted(unseen.items()):
        if count > 0:
            pool.extend([letter] * count)
    remaining = list(pool)
    partial: list[str] = []
    out_tokens: list[str] = []
    for _ in range(size):
        if not remaining:
            break
        weights: list[float] = []
        for letter in remaining:
            trial = partial + [letter]
            lv = klv2_leave(trial, lexicon_name=lexicon_name)
            if lv is None:
                lv = leave_value(trial, lexicon_name=lexicon_name)
            weights.append(math.exp(weight * lv))
        pick = rng.choices(range(len(remaining)), weights=weights, k=1)[0]
        token = remaining.pop(pick)
        partial.append(token)
        out_tokens.append(token)
    tiles: list[Tile] = []
    for letter in out_tokens:
        if letter == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(letter, False))
    return tiles


def _sample_tiles(unseen: dict, size: int, rng: random.Random) -> list[Tile]:
    pool: list[str] = []
    for letter, count in sorted(unseen.items()):
        if count > 0:
            pool.extend([letter] * count)
    rng.shuffle(pool)
    chosen = pool[:size]
    tiles: list[Tile] = []
    for letter in chosen:
        if letter == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(letter, False))
    return tiles

