"""Diagnostic agents. None of them reads the opponent's exact rack."""

from __future__ import annotations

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
from .opponent_belief import RackPosterior, update_rack_posterior
from .endgame import (
    EXACT_ENDGAME_TILE_THRESHOLD,
    game_from_public_view,
    public_view_exact_eligible,
    solve_exact,
)

# NWL23 formal ladder vs static Macondo bots (EX-122): keep equity rank-1 among root candidates.
NWL23_EQUITY_STATIC_LEAD_FLOOR = 1e9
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
from .tiles import EXCHANGE_MIN_BAG, RACK_SIZE, Tile

logger = logging.getLogger(__name__)


def rust_engine_enabled() -> bool:
    return os.environ.get("SCRABBLE_ENGINE", "rust").strip().lower() == "rust"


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
    if candidate_pool == "equity_score_union":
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
    raise ValueError(candidate_pool)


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
        opponent_rack_model: str = "uniform",
        reply_eval: str = "max_score",
        rollout_utility: str = "legacy",
        pair_trial_samples: bool = False,
        isolated_trial_sampling: bool = False,
        rollout_depth: int = 1,
        rollout_depth_ms_cap: float = 2500.0,
        equity_lead_floor: float | None = None,
        equity_reply_flip: bool = False,
        equity_reply_scope: str = "all",
        decision_trace: bool = False,
        reject_score_sacrifice_override: bool = True,
        candidate_pool: str = "equity",
        depth2_equity_gap_max: float | None = None,
        match_margin_weight: float | None = None,
        depth2_trial_rebalance_top_k: int = 0,
        leave_weighted_rack_sample: float = 0.0,
        depth2_pv_candidate_first: bool = False,
        depth2_inner_eval: str = "score",
        depth2_sequential_halving: bool = False,
        depth2_peg1_worlds: bool = False,
        depth2_stop99: bool = False,
        depth2_reply_topk: int = 0,
        depth2_reply_tau: float = 10.0,
        depth2_reply_score_uniform: bool = False,
        consider_exchanges: bool = False,
        depth2_pure_trials: bool = False,
        depth2_objective: str = "spread",
    ) -> None:
        if reply_eval not in ("max_score", "max_equity", "level5_mix"):
            raise ValueError(reply_eval)
        if not 0 <= exact_endgame_tile_threshold <= 14:
            raise ValueError(exact_endgame_tile_threshold)
        if candidate_pool not in ("equity", "equity_score_union"):
            raise ValueError(candidate_pool)
        if rollout_utility not in ("legacy", "equity_minus_reply_score", "root_playout_spread"):
            raise ValueError(rollout_utility)
        if rollout_depth not in (1, 2, 4):
            raise ValueError(rollout_depth)
        if opponent_rack_model not in ("uniform", "observed_play_posterior"):
            raise ValueError(opponent_rack_model)
        if opponent_rack_model != "uniform" and rollout_depth != 2:
            raise ValueError("observed_play_posterior requires rollout_depth=2")
        if rollout_depth == 2 and (
            reply_eval not in ("max_score", "level5_mix") or rollout_utility != "legacy"
        ):
            raise ValueError(
                "depth-2 rollout requires rollout_utility=legacy and reply_eval=max_score or level5_mix"
            )
        if equity_lead_floor is not None and rollout_depth != 1:
            raise ValueError("equity_lead_floor requires rollout_depth=1")
        if equity_reply_scope not in ("all", "narrow"):
            raise ValueError(equity_reply_scope)
        if equity_reply_flip and (rollout_depth != 1 or rollout_utility != "legacy"):
            raise ValueError("equity_reply_flip requires rollout_depth=1 and legacy utility")
        if rollout_depth_ms_cap < 0:
            raise ValueError(rollout_depth_ms_cap)
        if depth2_equity_gap_max is not None and rollout_depth != 2:
            raise ValueError("depth2_equity_gap_max requires rollout_depth=2")
        if depth2_equity_gap_max is not None and depth2_equity_gap_max < 0:
            raise ValueError(depth2_equity_gap_max)
        if depth2_trial_rebalance_top_k < 0:
            raise ValueError(depth2_trial_rebalance_top_k)
        if depth2_trial_rebalance_top_k > 0 and rollout_depth != 2:
            raise ValueError("depth2_trial_rebalance_top_k requires rollout_depth=2")
        if pair_trial_samples and depth2_trial_rebalance_top_k > 0:
            raise ValueError("depth2_trial_rebalance_top_k incompatible with pair_trial_samples")
        if leave_weighted_rack_sample < 0:
            raise ValueError(leave_weighted_rack_sample)
        if depth2_inner_eval not in ("score", "static_equity", "equity_select", "equity_charge"):
            raise ValueError(depth2_inner_eval)
        if depth2_inner_eval != "score" and rollout_depth not in (2, 4):
            raise ValueError("depth2_inner_eval requires rollout_depth=2 or 4")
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
        if depth2_pure_trials and rollout_depth != 2:
            raise ValueError("depth2_pure_trials requires rollout_depth=2")
        if depth2_pure_trials and (
            depth2_sequential_halving or depth2_stop99 or depth2_peg1_worlds or pair_trial_samples
        ):
            raise ValueError("depth2_pure_trials is incompatible with other depth-2 allocators")
        if depth2_objective not in ("spread", "win_prob"):
            raise ValueError(depth2_objective)
        if depth2_objective == "win_prob" and rollout_depth != 2:
            raise ValueError("depth2_objective=win_prob requires rollout_depth=2")
        if depth2_objective == "win_prob" and (
            depth2_sequential_halving or depth2_stop99 or depth2_pure_trials
        ):
            raise ValueError(
                "depth2_objective=win_prob is incompatible with sequential_halving, stop99, and pure_depth2"
            )
        self.rng = random.Random(seed)
        self._search_seed = seed
        self.candidates = candidates
        self.trials = trials
        self.exact_endgame = exact_endgame
        self.exact_endgame_tile_threshold = int(exact_endgame_tile_threshold)
        self.opponent_rack_model = opponent_rack_model
        self.reply_eval = reply_eval
        self.rollout_utility = rollout_utility
        self.pair_trial_samples = pair_trial_samples
        self.isolated_trial_sampling = isolated_trial_sampling
        self.rollout_depth = rollout_depth
        self.rollout_depth_ms_cap = float(rollout_depth_ms_cap)
        self.equity_lead_floor = equity_lead_floor
        self.equity_reply_flip = equity_reply_flip
        self.equity_reply_scope = equity_reply_scope
        self.decision_trace = decision_trace
        self.reject_score_sacrifice_override = reject_score_sacrifice_override
        self.candidate_pool = candidate_pool
        self.depth2_equity_gap_max = depth2_equity_gap_max
        self.match_margin_weight = match_margin_weight
        self.depth2_trial_rebalance_top_k = depth2_trial_rebalance_top_k
        self.leave_weighted_rack_sample = float(leave_weighted_rack_sample)
        self.depth2_pv_candidate_first = depth2_pv_candidate_first
        self.depth2_inner_eval = depth2_inner_eval
        self.depth2_sequential_halving = depth2_sequential_halving
        self.depth2_peg1_worlds = depth2_peg1_worlds
        self.depth2_stop99 = depth2_stop99
        self.depth2_reply_topk = int(depth2_reply_topk)
        self.depth2_reply_tau = float(depth2_reply_tau)
        self.depth2_reply_score_uniform = bool(depth2_reply_score_uniform)
        self.consider_exchanges = bool(consider_exchanges)
        self.depth2_pure_trials = bool(depth2_pure_trials)
        self.depth2_objective = depth2_objective
        self._last_chosen_placement_key: tuple | None = None
        self.last_decision_trace: DecisionTrace | None = None
        self.last_rollout_lead: float | None = None
        self.decision_index = 0
        self.root_playout_trials = 0
        self.cumulative_depth2_trials_full = 0
        self.cumulative_depth2_trials_fallback_depth1 = 0
        self.cumulative_depth2_cap_hits = 0
        self.cumulative_rollout_elapsed_ms = 0.0
        self.cumulative_exact_endgame_solves = 0
        self.cumulative_exact_endgame_nodes = 0
        self.cumulative_exact_endgame_seconds = 0.0
        self.cumulative_posterior_updates = 0
        self.cumulative_posterior_fallbacks = 0
        self.cumulative_posterior_particles = 0
        self.cumulative_posterior_ess_sum = 0.0
        self.cumulative_posterior_sampling_seconds = 0.0
        self._belief_previous_view: PublicView | None = None
        self._belief_previous_move: Move | None = None
        self._current_rack_posterior: RackPosterior | None = None
        self.last_stats: SearchStats | None = None

    def _accumulate_decision_stats(self, stats: SearchStats) -> None:
        self.root_playout_trials += stats.root_playout_trials
        self.cumulative_depth2_trials_full += stats.depth2_trials_full
        self.cumulative_depth2_trials_fallback_depth1 += stats.depth2_trials_fallback_depth1
        if stats.depth2_cap_hit:
            self.cumulative_depth2_cap_hits += 1
        self.cumulative_rollout_elapsed_ms += stats.rollout_elapsed_ms
        self.cumulative_exact_endgame_solves += stats.exact_solves
        self.cumulative_exact_endgame_nodes += stats.exact_nodes
        self.cumulative_exact_endgame_seconds += stats.exact_seconds
        self.cumulative_posterior_particles += stats.posterior_particles
        self.cumulative_posterior_ess_sum += stats.posterior_effective_sample_size
        self.cumulative_posterior_sampling_seconds += stats.posterior_sampling_seconds

    def _rust_rollout_eligible(self) -> bool:
        pair_ok = not self.pair_trial_samples or self.rollout_depth in (2, 4)
        return (
            rust_engine_enabled()
            and self.rollout_depth in (1, 2, 4)
            and pair_ok
            and not self.isolated_trial_sampling
            and not self.equity_reply_flip
            and self.reply_eval == "max_score"
            and self.rollout_utility == "legacy"
            and not self.decision_trace
            and self.equity_lead_floor is None
            and self.candidate_pool in ("equity", "equity_score_union")
        )

    def choose(self, view: PublicView) -> Move:
        if self.opponent_rack_model == "observed_play_posterior":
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
            )
        else:
            self._current_rack_posterior = None
        move = self._choose_impl(view)
        if self.opponent_rack_model == "observed_play_posterior":
            self._belief_previous_view = view
            self._belief_previous_move = move
        return move

    def _choose_impl(self, view: PublicView) -> Move:
        started = time.perf_counter()
        self.last_rollout_lead = None
        self.last_decision_trace = None
        move_gen_context.clear_board_gen_context_cache()
        stats = SearchStats(candidates=self.candidates, trials=self.trials)
        posterior = self._current_rack_posterior
        if posterior is not None:
            started -= posterior.sampling_seconds
            stats.posterior_updates = int(posterior.updated)
            stats.posterior_particles = posterior.particle_count
            stats.posterior_effective_sample_size = posterior.effective_sample_size
            stats.posterior_sampling_seconds = posterior.sampling_seconds
            stats.posterior_fallbacks = int(not posterior.updated)
            self.cumulative_posterior_updates += int(posterior.updated)
            self.cumulative_posterior_fallbacks += int(not posterior.updated)
        if self.opponent_rack_model != "uniform" and not self._rust_rollout_eligible():
            raise ValueError("observed_play_posterior requires the Rust depth-2 court")
        if self.exact_endgame and public_view_exact_eligible(
            view, self.exact_endgame_tile_threshold
        ):
            exact_started = time.perf_counter()
            try:
                game = game_from_public_view(view)
                if rust_engine_enabled():
                    from .native_bridge import native_solve_exact

                    result = native_solve_exact(
                        game,
                        root_player=view.player,
                        max_rack_tiles=self.exact_endgame_tile_threshold,
                    )
                else:
                    result = solve_exact(
                        game,
                        root_player=view.player,
                        tile_threshold=self.exact_endgame_tile_threshold,
                    )
                stats.exact_seconds = time.perf_counter() - exact_started
                stats.exact_solves = 1
                stats.exact_nodes = result.nodes
                root_started = time.perf_counter()
                root_plays = generate_plays(view.board, view.rack, view.lexicon)
                stats.root_generations += 1
                stats.root_legal_moves = len(root_plays)
                stats.root_gen_seconds = time.perf_counter() - root_started
                stats.wall_seconds = time.perf_counter() - started
                stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
                self._accumulate_decision_stats(stats)
                self.last_stats = stats
                if result.move is not None:
                    self.last_rollout_lead = None
                    self.decision_index += 1
                    _remember_placement_key(self, result.move)
                    return result.move
            except (ValueError, FuturesTimeoutError):
                stats.exact_seconds = time.perf_counter() - exact_started
        if self.depth2_inner_eval != "score" and not self._rust_rollout_eligible():
            raise ValueError(
                "depth2_inner_eval=static_equity requires the rust depth-2 court "
                "(SCRABBLE_ENGINE=rust, reply_eval=max_score, rollout_utility=legacy)"
            )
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
        if self._rust_rollout_eligible():
            from .native_bridge import _ensure_trie, native_search_choose, native_search_choose_depth2

            _ensure_trie(view.lexicon)
            if self.rollout_depth == 2:
                move = native_search_choose_depth2(view, self, stats=stats)
            else:
                move = native_search_choose(view, self, stats=stats)
            stats.wall_seconds = time.perf_counter() - started
            stats.rollout_elapsed_ms = stats.wall_seconds * 1000.0
            self._accumulate_decision_stats(stats)
            self.last_stats = stats
            self.decision_index += 1
            if move is not None:
                if self.consider_exchanges and move.kind == "play":
                    exchanged = _exchange_if_strictly_better(view, move)
                    if exchanged is not None:
                        move = exchanged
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
        ranked = _rank_search_candidates(
            plays,
            view,
            candidates=self.candidates,
            candidate_pool=self.candidate_pool,
        )
        if self.rollout_depth == 2 and self.depth2_pv_candidate_first:
            ranked = _reorder_pv_candidate_first(ranked, self._last_chosen_placement_key)
        rollout_depth = self.rollout_depth
        if (
            rollout_depth == 2
            and self.depth2_equity_gap_max is not None
            and _equity_gap_top2(view, ranked) > self.depth2_equity_gap_max
        ):
            rollout_depth = 1
            stats.depth2_equity_gated = True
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
                    self.trials,
                    decision_seed,
                )
                stats.sampling_seconds += time.perf_counter() - sampling_started
                stats.sample_draws = self.trials
        elif self.pair_trial_samples:
            trial_samples = [
                _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)
                for _ in range(self.trials)
            ]
        if rollout_depth == 1 and self.equity_reply_flip:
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
        else:
            best = self._evaluate_depth2(
                view,
                ranked,
                trial_samples,
                decision_seed,
                stats,
                started,
            )
            best = _apply_score_sacrifice_guard(best, ranked[0], self.reject_score_sacrifice_override)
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
    ) -> Move:
        """Trial-major legacy depth-2. Partial depth-2 utilities are discarded."""
        afters = []
        candidate_ids: list[int] = []
        for move in ranked:
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            afters.append(after)
            candidate_ids.append(stable_candidate_id(move) if self.isolated_trial_sampling else 0)
        totals = [0.0] * len(ranked)
        margin_bias = _match_margin_bias(view, self.match_margin_weight)
        trial_alloc = _depth2_trial_allocation(
            view, ranked, self.trials, self.depth2_trial_rebalance_top_k
        )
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
                    totals[cand_index] += value
                    return
                self.rng.setstate(rng_after_sample)
                cap_hit = True
                stats.depth2_cap_hit = True
            elif _cap_reached(started, self.rollout_depth_ms_cap) or cap_hit:
                cap_hit = True
                stats.depth2_cap_hit = True
            stats.depth2_trials_fallback_depth1 += 1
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

        if self.depth2_trial_rebalance_top_k <= 0:
            for trial_index in range(self.trials):
                for cand_index, move in enumerate(ranked):
                    _run_one_trial(cand_index, move, trial_index)
        else:
            for cand_index, move in enumerate(ranked):
                for trial_index in range(trial_alloc[cand_index]):
                    _run_one_trial(cand_index, move, trial_index)
        best = ranked[0]
        best_value = -10**18
        for cand_index, move in enumerate(ranked):
            mean = totals[cand_index] / trial_alloc[cand_index]
            if mean > best_value:
                best_value = mean
                best = move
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
    rng = random.Random(hash(rack_key) & 0xFFFFFFFF)
    return rng.choices(range(n_choices), weights=list(weights), k=1)[0]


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
        reply_plays = generate_plays(after, sampled, view.lexicon)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        count = len(reply_plays)
        stats.opponent_legal_moves_total += count
        if count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = count
        lex = view.lexicon.name
        if not reply_plays:
            reply_score = 0
        else:
            ranked = sorted(
                reply_plays,
                key=lambda reply: (
                    equity(after, sampled, reply, lexicon_name=lex),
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


def _opponent_reply_after_our_move(
    after,
    sampled: list[Tile],
    lexicon,
    *,
    reply_eval: str,
    stats: SearchStats,
) -> tuple[Move | None, int]:
    """Opponent reply at ply 1 of a depth-2 trial (max_score or level5_mix)."""
    reply_started = time.perf_counter()
    if reply_eval == "level5_mix":
        reply_plays = generate_plays(after, sampled, lexicon)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        count = len(reply_plays)
        stats.opponent_legal_moves_total += count
        if count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = count
        if not reply_plays:
            return None, 0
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
    margin_bias: float = 0.0,
) -> tuple[float, bool]:
    """One full depth-2 trial. ``(value, False)`` means the cap discarded it.

    Tile draws use an ephemeral copy of ``view.unseen``. Opponent refill runs
    before our ply-2 refill, matching EX-017 §C.5. A no-play reply scores 0
    and leaves the board unchanged.
    """
    if _cap_reached(started, cap_ms):
        return 0.0, False
    bag: Counter = Counter(view.unseen)
    _subtract_keys(bag, [_tile_key(tile) for tile in sampled])
    rack1 = _tiles_after_play(list(view.rack), move.placements)
    if _cap_reached(started, cap_ms):
        return 0.0, False
    reply, reply_score = _opponent_reply_after_our_move(
        after,
        sampled,
        view.lexicon,
        reply_eval=reply_eval,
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
    for letter, count in unseen.items():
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
            lv = klv2_leave(trial, lexicon_name=lexicon_name) or 0.0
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
    for letter, count in unseen.items():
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

