"""Play full games: champion SearchAgent vs Macondo on our RNG contract."""

from __future__ import annotations

import hashlib
import time
from collections.abc import Callable
from pathlib import Path

from .agents import SearchAgent
from .game import Game, play_match
from .lexicon import Lexicon
from .macondo_cgp import game_to_cgp
from .macondo_client import MacondoBestPlayMetrics, macondo_bot_play, macondo_hasty_play
from .macondo_move import parse_macondo_play_line
from .macondo_opponents import (
    CGP_BOT_ORACLE,
    MacondoOpponentSpec,
    cgp_bot_helper_path,
    cgp_bot_timeout_seconds,
    cgp_lexicon_from_game_lexicon,
    effective_cgp_bot_code,
    get_macondo_opponent,
)
from .moves import pass_move
from .rules import IllegalMove
from .search_diagnostics import search_agent_game_diagnostics
from .tiles import rack_token


def _search_agent(
    game_seed: int,
    *,
    candidates: int = 6,
    trials: int = 4,
    rollout_depth: int = 1,
    rollout_depth_ms_cap: float = 2500.0,
    total_decision_deadline_ms: float | None = None,
    cooperative_movegen_deadline: bool = False,
    decision_deadline_reserve_ms: float = 0.0,
    exact_endgame_tile_threshold: int = 6,
    exact_endgame_keep_completed_action: bool = False,
    exact_endgame_root_order: int = 0,
    opponent_rack_model: str = "uniform",
    reply_eval: str = "max_score",
    rollout_utility: str = "legacy",
    candidate_pool: str = "equity",
    equity_lead_floor: float | None = None,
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
    depth2_peg1_lmr: bool = False,
    depth2_peg1_aspiration: bool = False,
    depth2_peg1_pvs: bool = False,
    depth2_stop99: bool = False,
    depth2_reply_topk: int = 0,
    depth2_reply_tau: float = 10.0,
    depth2_reply_score_uniform: bool = False,
    pair_trial_samples: bool = False,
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
    search_adaptive_late_game_depth: bool = False,
    search_adaptive_late_game_depth_plies: int = 4,
    bagless_horizon_endgame: bool = False,
    bagless_horizon_workers: int = 1,
    search_parallel_root_policy: str = "legacy_fixed",
    search_parallel_root_movegen: bool = False,
    search_rack_point_control_variate: bool = False,
    search_antithetic_rack_pairs: bool = False,
    search_complete_game_rollouts: bool = False,
    search_depth2_mccfr_rack_response: bool = False,
    search_depth2_ismcts_rack_response: bool = False,
    search_depth2_movegen_context_cache: bool = False,
    search_depth2_symmetric_root_support: bool = False,
    search_gumbel_root_policy_improvement: bool = False,
    search_cached_equity_rank_keys: bool = True,
    decision_trace: bool = False,
) -> SearchAgent:
    return SearchAgent(
        seed=game_seed,
        candidates=candidates,
        trials=trials,
        reply_eval=reply_eval,
        rollout_utility=rollout_utility,
        rollout_depth=rollout_depth,
        rollout_depth_ms_cap=rollout_depth_ms_cap,
        exact_endgame_tile_threshold=exact_endgame_tile_threshold,
        exact_endgame_keep_completed_action=exact_endgame_keep_completed_action,
        exact_endgame_root_order=exact_endgame_root_order,
        opponent_rack_model=opponent_rack_model,
        reject_score_sacrifice_override=True,
        candidate_pool=candidate_pool,
        equity_lead_floor=equity_lead_floor,
        depth2_equity_gap_max=depth2_equity_gap_max,
        match_margin_weight=match_margin_weight,
        depth2_trial_rebalance_top_k=depth2_trial_rebalance_top_k,
        leave_weighted_rack_sample=leave_weighted_rack_sample,
        depth2_pv_candidate_first=depth2_pv_candidate_first,
        depth2_inner_eval=depth2_inner_eval,
        depth2_sequential_halving=depth2_sequential_halving,
        depth2_peg1_worlds=depth2_peg1_worlds,
        depth2_peg1_preendgame=depth2_peg1_preendgame,
        depth2_peg1_iterative_tt=depth2_peg1_iterative_tt,
        depth2_peg1_shared_tt=depth2_peg1_shared_tt,
        depth2_peg1_lmr=depth2_peg1_lmr,
        depth2_peg1_aspiration=depth2_peg1_aspiration,
        depth2_peg1_pvs=depth2_peg1_pvs,
        depth2_stop99=depth2_stop99,
        depth2_reply_topk=depth2_reply_topk,
        depth2_reply_tau=depth2_reply_tau,
        depth2_reply_score_uniform=depth2_reply_score_uniform,
        pair_trial_samples=pair_trial_samples,
        consider_exchanges=consider_exchanges,
        depth2_pure_trials=depth2_pure_trials,
        depth2_objective=depth2_objective,
        depth2_transition=depth2_transition,
        depth2_rack_sampling=depth2_rack_sampling,
        search_clock_policy=search_clock_policy,
        search_depth2_allocator=search_depth2_allocator,
        bingo_quiescence_extension=bingo_quiescence_extension,
        bingo_threat_extension=bingo_threat_extension,
        lead_flip_extension=lead_flip_extension,
        incremental_cross_masks=incremental_cross_masks,
        search_depth2_rave_rack_leave=search_depth2_rave_rack_leave,
        search_parallel_rollouts=search_parallel_rollouts,
        adaptive_late_game_depth=search_adaptive_late_game_depth,
        adaptive_late_game_depth_plies=search_adaptive_late_game_depth_plies,
        bagless_horizon_endgame=bagless_horizon_endgame,
        bagless_horizon_workers=bagless_horizon_workers,
        search_parallel_root_policy=search_parallel_root_policy,
        search_parallel_root_movegen=search_parallel_root_movegen,
        search_rack_point_control_variate=search_rack_point_control_variate,
        search_antithetic_rack_pairs=search_antithetic_rack_pairs,
        search_complete_game_rollouts=search_complete_game_rollouts,
        search_depth2_mccfr_rack_response=search_depth2_mccfr_rack_response,
        search_depth2_ismcts_rack_response=search_depth2_ismcts_rack_response,
        search_depth2_movegen_context_cache=search_depth2_movegen_context_cache,
        search_depth2_symmetric_root_support=search_depth2_symmetric_root_support,
        search_gumbel_root_policy_improvement=search_gumbel_root_policy_improvement,
        search_cached_equity_rank_keys=search_cached_equity_rank_keys,
        decision_trace=decision_trace,
        total_decision_deadline_ms=total_decision_deadline_ms,
        search_cooperative_movegen_deadline=cooperative_movegen_deadline,
        search_decision_deadline_reserve_ms=decision_deadline_reserve_ms,
    )


def play_search_vs_macondo(
    lexicon: Lexicon,
    game_seed: int,
    *,
    game_index: int,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    opponent_id: str = "macondo-hasty",
    opponent_spec: MacondoOpponentSpec | None = None,
    cgp_bot_exe: Path | None = None,
    max_turns: int = 120,
    search_candidates: int = 6,
    search_trials: int = 4,
    search_rollout_depth: int = 1,
    search_rollout_depth_ms_cap: float = 2500.0,
    total_decision_deadline_ms: float | None = None,
    search_cooperative_movegen_deadline: bool = False,
    search_decision_deadline_reserve_ms: float = 0.0,
    search_exact_endgame_tile_threshold: int = 6,
    search_exact_endgame_keep_completed_action: bool = False,
    search_exact_endgame_root_order: int = 0,
    search_opponent_rack_model: str = "uniform",
    search_reply_eval: str = "max_score",
    search_rollout_utility: str = "legacy",
    search_candidate_pool: str = "equity",
    search_equity_lead_floor: float | None = None,
    search_depth2_equity_gap_max: float | None = None,
    search_match_margin_weight: float | None = None,
    search_depth2_trial_rebalance_top_k: int = 0,
    search_leave_weighted_rack_sample: float = 0.0,
    search_depth2_pv_candidate_first: bool = False,
    search_depth2_inner_eval: str = "score",
    search_depth2_sequential_halving: bool = False,
    search_depth2_peg1_worlds: bool = False,
    search_depth2_peg1_preendgame: bool = False,
    search_depth2_peg1_iterative_tt: bool = False,
    search_depth2_peg1_shared_tt: bool = False,
    search_depth2_peg1_lmr: bool = False,
    search_depth2_peg1_aspiration: bool = False,
    search_depth2_peg1_pvs: bool = False,
    search_depth2_stop99: bool = False,
    search_depth2_reply_topk: int = 0,
    search_depth2_reply_tau: float = 10.0,
    search_depth2_reply_score_uniform: bool = False,
    search_pair_trial_samples: bool = False,
    search_consider_exchanges: bool = False,
    search_depth2_pure_trials: bool = False,
    search_depth2_objective: str = "spread",
    search_depth2_transition: str = "legacy",
    search_depth2_rack_sampling: str = "uniform",
    search_clock_policy: str = "flat",
    search_depth2_allocator: str = "uniform",
    search_bingo_quiescence_extension: bool = False,
    search_bingo_threat_extension: bool = False,
    search_lead_flip_extension: bool = False,
    search_incremental_cross_masks: bool = False,
    search_depth2_rave_rack_leave: bool = False,
    search_parallel_rollouts: bool = False,
    search_adaptive_late_game_depth: bool = False,
    search_adaptive_late_game_depth_plies: int = 4,
    search_bagless_horizon_endgame: bool = False,
    search_bagless_horizon_workers: int = 1,
    search_parallel_root_policy: str = "legacy_fixed",
    search_parallel_root_movegen: bool = False,
    search_rack_point_control_variate: bool = False,
    search_antithetic_rack_pairs: bool = False,
    search_complete_game_rollouts: bool = False,
    search_depth2_mccfr_rack_response: bool = False,
    search_depth2_ismcts_rack_response: bool = False,
    search_depth2_movegen_context_cache: bool = False,
    search_depth2_symmetric_root_support: bool = False,
    search_gumbel_root_policy_improvement: bool = False,
    search_cached_equity_rank_keys: bool = True,
    search_decision_diagnostics: bool = False,
    collect_decision_wall: bool = False,
    collect_macondo_bestplay_wall: bool = False,
    turn_observer: Callable[[dict], None] | None = None,
    turn_observer_capture_search_rack: bool = False,
    turn_observer_capture_macondo_rack: bool = False,
    turn_observer_capture_search_public_view: bool = False,
    preserve_agent_racks_across_seat_swap: bool = False,
) -> dict:
    """Search sits on even ``game_index`` (match_eval seat rule).

    ``collect_decision_wall=False`` keeps the historical result keys and does not
    wrap ``choose``. When True, the row gains end-to-end per-decision wall-ms
    arrays and totals for Mitsake and Macondo, timed with the same
    ``time.perf_counter`` boundary around ``agent.choose(view)`` only (move
    application and turn observers are excluded). Macondo samples include
    subprocess startup, IPC, and parsing; they are not engine-only BestPlay.

    ``collect_macondo_bestplay_wall=False`` does not parse helper telemetry.
    When True, CGP-helper oracles only: per-turn BestPlay ms, total, and
    ``context_error`` strings from one stdout ``METRICS_JSON`` record each call.
    """
    spec = opponent_spec or get_macondo_opponent(opponent_id)
    if collect_macondo_bestplay_wall and spec.oracle != CGP_BOT_ORACLE:
        raise ValueError(
            "collect_macondo_bestplay_wall requires a CGP bot helper oracle"
        )
    if turn_observer_capture_search_rack and turn_observer_capture_macondo_rack:
        raise ValueError("capture only one actor rack per turn telemetry stream")
    if (turn_observer_capture_search_rack or turn_observer_capture_macondo_rack) and turn_observer is None:
        raise ValueError("rack capture requires turn telemetry")
    game = Game.new(lexicon, seed=game_seed)
    search_seat = 0 if game_index % 2 == 0 else 1
    if preserve_agent_racks_across_seat_swap and game_index % 2 == 1:
        game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game.assert_tile_invariant()
    macondo_seat = 1 - search_seat
    initial_search_rack_fingerprint = None
    initial_opponent_rack_fingerprint = None
    initial_remaining_bag_fingerprint = None
    if preserve_agent_racks_across_seat_swap:
        initial_search_rack_fingerprint = hashlib.sha256(
            rack_token(game.racks[search_seat]).encode("ascii")
        ).hexdigest()
        initial_opponent_rack_fingerprint = hashlib.sha256(
            rack_token(game.racks[macondo_seat]).encode("ascii")
        ).hexdigest()
        ordered_bag = "".join(tile.token() for tile in game.bag)
        initial_remaining_bag_fingerprint = hashlib.sha256(
            ordered_bag.encode("ascii")
        ).hexdigest()
    search = _search_agent(
        game_seed,
        candidates=search_candidates,
        trials=search_trials,
        rollout_depth=search_rollout_depth,
        rollout_depth_ms_cap=search_rollout_depth_ms_cap,
        exact_endgame_tile_threshold=search_exact_endgame_tile_threshold,
        exact_endgame_keep_completed_action=search_exact_endgame_keep_completed_action,
        exact_endgame_root_order=search_exact_endgame_root_order,
        opponent_rack_model=search_opponent_rack_model,
        reply_eval=search_reply_eval,
        rollout_utility=search_rollout_utility,
        candidate_pool=search_candidate_pool,
        equity_lead_floor=search_equity_lead_floor,
        depth2_equity_gap_max=search_depth2_equity_gap_max,
        match_margin_weight=search_match_margin_weight,
        depth2_trial_rebalance_top_k=search_depth2_trial_rebalance_top_k,
        leave_weighted_rack_sample=search_leave_weighted_rack_sample,
        depth2_pv_candidate_first=search_depth2_pv_candidate_first,
        depth2_inner_eval=search_depth2_inner_eval,
        depth2_sequential_halving=search_depth2_sequential_halving,
        depth2_peg1_worlds=search_depth2_peg1_worlds,
        depth2_peg1_preendgame=search_depth2_peg1_preendgame,
        depth2_peg1_iterative_tt=search_depth2_peg1_iterative_tt,
        depth2_peg1_shared_tt=search_depth2_peg1_shared_tt,
        depth2_peg1_lmr=search_depth2_peg1_lmr,
        depth2_peg1_aspiration=search_depth2_peg1_aspiration,
        depth2_peg1_pvs=search_depth2_peg1_pvs,
        depth2_stop99=search_depth2_stop99,
        depth2_reply_topk=search_depth2_reply_topk,
        depth2_reply_tau=search_depth2_reply_tau,
        depth2_reply_score_uniform=search_depth2_reply_score_uniform,
        pair_trial_samples=search_pair_trial_samples,
        consider_exchanges=search_consider_exchanges,
        depth2_pure_trials=search_depth2_pure_trials,
        depth2_objective=search_depth2_objective,
        depth2_transition=search_depth2_transition,
        depth2_rack_sampling=search_depth2_rack_sampling,
        search_clock_policy=search_clock_policy,
        search_depth2_allocator=search_depth2_allocator,
        bingo_quiescence_extension=search_bingo_quiescence_extension,
        bingo_threat_extension=search_bingo_threat_extension,
        lead_flip_extension=search_lead_flip_extension,
        incremental_cross_masks=search_incremental_cross_masks,
        search_depth2_rave_rack_leave=search_depth2_rave_rack_leave,
        search_parallel_rollouts=search_parallel_rollouts,
        search_adaptive_late_game_depth=search_adaptive_late_game_depth,
        search_adaptive_late_game_depth_plies=search_adaptive_late_game_depth_plies,
        bagless_horizon_endgame=search_bagless_horizon_endgame,
        bagless_horizon_workers=search_bagless_horizon_workers,
        search_parallel_root_policy=search_parallel_root_policy,
        search_parallel_root_movegen=search_parallel_root_movegen,
        search_rack_point_control_variate=search_rack_point_control_variate,
        search_antithetic_rack_pairs=search_antithetic_rack_pairs,
        search_complete_game_rollouts=search_complete_game_rollouts,
        search_depth2_mccfr_rack_response=search_depth2_mccfr_rack_response,
        search_depth2_ismcts_rack_response=search_depth2_ismcts_rack_response,
        search_depth2_movegen_context_cache=search_depth2_movegen_context_cache,
        search_depth2_symmetric_root_support=search_depth2_symmetric_root_support,
        search_gumbel_root_policy_improvement=search_gumbel_root_policy_improvement,
        search_cached_equity_rank_keys=search_cached_equity_rank_keys,
        decision_trace=search_decision_diagnostics,
        cooperative_movegen_deadline=search_cooperative_movegen_deadline,
        decision_deadline_reserve_ms=search_decision_deadline_reserve_ms,
        total_decision_deadline_ms=total_decision_deadline_ms,
    )
    started = time.perf_counter()
    mitsake_decision_wall_ms: list[float] = []
    macondo_decision_wall_ms: list[float] = []
    macondo_bestplay_wall_ms: list[float] = []
    macondo_bestplay_context_errors: list[str] = []

    def agent_for_turn(player: int):
        if player == search_seat:
            agent = search
        else:
            agent = _MacondoAgent(
                game,
                spec=spec,
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_script,
                cgp_bot_exe=cgp_bot_exe,
                **(
                    {
                        "bestplay_wall_ms": macondo_bestplay_wall_ms,
                        "bestplay_context_errors": macondo_bestplay_context_errors,
                    }
                    if collect_macondo_bestplay_wall
                    else {}
                ),
            )
        if collect_decision_wall and turn_observer is None:
            sink = (
                mitsake_decision_wall_ms
                if player == search_seat
                else macondo_decision_wall_ms
            )
            return _EndToEndDecisionWallAgent(agent, sink)
        return agent

    def observe_turn(event: dict) -> None:
        if turn_observer is None:
            return
        if collect_decision_wall and event.get("event_type") == "completed_decision":
            sink = (
                mitsake_decision_wall_ms
                if event["player"] == search_seat
                else macondo_decision_wall_ms
            )
            sink.append(float(event["decision_elapsed_ms"]))
        before = event["scores_before"]
        after = event["scores_after"]
        turn_observer(
            {
                **event,
                "seed": game_seed,
                "game_index": game_index,
                "search_seat": search_seat,
                "agent_id": "search" if event["player"] == search_seat else spec.opponent_id,
                "spread_search_before": before[search_seat] - before[macondo_seat],
                "spread_search_after": after[search_seat] - after[macondo_seat],
                **(
                    {
                        "initial_search_rack_fingerprint": initial_search_rack_fingerprint,
                        "initial_opponent_rack_fingerprint": initial_opponent_rack_fingerprint,
                        "initial_remaining_bag_fingerprint": initial_remaining_bag_fingerprint,
                    }
                    if preserve_agent_racks_across_seat_swap
                    else {}
                ),
                **(
                    {"m695_policy_stats": dict(search.last_m695_stats)}
                    if event["player"] == search_seat
                    and getattr(search, "last_m695_stats", None)
                    else {}
                ),
                **(
                    {
                        "search_decision_diagnostics": search.last_decision_diagnostics,
                        "search_decision_trace": (
                            search.last_decision_trace.to_dict()
                            if search.last_decision_trace is not None else None
                        ),
                    }
                    if event["player"] == search_seat and search_decision_diagnostics
                    else {}
                ),
            }
        )

    play_match(
        game,
        agent_for_turn,
        max_turns=max_turns,
        turn_observer=observe_turn if turn_observer is not None else None,
        rack_capture_player=(
            search_seat
            if turn_observer is not None and turn_observer_capture_search_rack
            else macondo_seat
            if turn_observer is not None and turn_observer_capture_macondo_rack
            else None
        ),
        public_view_capture_player=(
            search_seat
            if turn_observer is not None and turn_observer_capture_search_public_view
            else None
        ),
    )
    elapsed = time.perf_counter() - started
    score_search = game.scores[search_seat]
    score_macondo = game.scores[macondo_seat]
    row = {
        "seed": game_seed,
        "score_search": score_search,
        "score_opponent": score_macondo,
        "spread_search": score_search - score_macondo,
        "end_reason": game.end_reason,
        "truncated": game.end_reason == "turn_limit",
        "wall_seconds": elapsed,
        "source": spec.opponent_id,
        "lexicon_label": lexicon.name,
        "search_seat": search_seat,
        "macondo_oracle": spec.oracle,
        "macondo_bot_code": spec.bot_code,
    }
    row.update(search_agent_game_diagnostics(search))
    if collect_decision_wall:
        row["mitsake_end_to_end_decision_wall_ms_by_decision"] = mitsake_decision_wall_ms
        row["mitsake_end_to_end_decision_wall_ms_total"] = sum(mitsake_decision_wall_ms)
        row["macondo_end_to_end_decision_wall_ms_by_decision"] = macondo_decision_wall_ms
        row["macondo_end_to_end_decision_wall_ms_total"] = sum(macondo_decision_wall_ms)
    if collect_macondo_bestplay_wall:
        row["macondo_bestplay_wall_ms_by_decision"] = macondo_bestplay_wall_ms
        row["macondo_bestplay_wall_ms_total"] = sum(macondo_bestplay_wall_ms)
        row["macondo_bestplay_context_errors"] = macondo_bestplay_context_errors
    return row


class _EndToEndDecisionWallAgent:
    """Record wall ms around ``choose`` only; inner agent is otherwise unused.

    Macondo timings include subprocess startup, IPC, and parsing. They do not
    measure engine-only BestPlay. Search diagnostics must keep using the
    unwrapped SearchAgent — ``agent_for_turn`` builds a fresh wrapper each turn.
    """

    def __init__(self, agent: object, sink: list[float]) -> None:
        self._agent = agent
        self._sink = sink

    def choose(self, view):  # noqa: ANN001 - agent protocol
        started = time.perf_counter()
        try:
            return self._agent.choose(view)
        finally:
            self._sink.append((time.perf_counter() - started) * 1000.0)


class _MacondoAgent:
    def __init__(
        self,
        game: Game,
        *,
        spec: MacondoOpponentSpec,
        macondo_exe: Path,
        macondo_cwd: Path,
        lua_script: Path | None,
        cgp_bot_exe: Path | None,
        bestplay_wall_ms: list[float] | None = None,
        bestplay_context_errors: list[str] | None = None,
    ) -> None:
        self._game = game
        self._spec = spec
        self._macondo_exe = macondo_exe
        self._macondo_cwd = macondo_cwd
        self._lua_script = lua_script
        self._cgp_bot_exe = cgp_bot_exe or cgp_bot_helper_path(macondo_cwd)
        self._bestplay_wall_ms = bestplay_wall_ms
        self._bestplay_context_errors = bestplay_context_errors

    def choose(self, view):  # noqa: ANN001 - agent protocol
        del view
        player = self._game.turn
        lex_token = cgp_lexicon_from_game_lexicon(self._game.lexicon.name)
        cgp = game_to_cgp(self._game, on_turn=player, lexicon=lex_token)
        if self._spec.oracle == CGP_BOT_ORACLE:
            player = self._game.turn
            opponent = 1 - player
            bot_code = effective_cgp_bot_code(
                self._spec.bot_code,
                tiles_in_bag=len(self._game.bag),
                cgp_lexicon=lex_token,
                on_turn_rack_size=len(self._game.racks[player]),
                opponent_rack_size=len(self._game.racks[opponent]),
            )
            on_bestplay_metrics = None
            if self._bestplay_wall_ms is not None:
                wall_ms = self._bestplay_wall_ms
                context_errors = self._bestplay_context_errors
                if context_errors is None:
                    raise RuntimeError("bestplay wall collection requires a context-error sink")

                def on_bestplay_metrics(metrics: MacondoBestPlayMetrics) -> None:
                    wall_ms.append(metrics["bestplay_elapsed_ns"] / 1_000_000.0)
                    context_errors.append(metrics["context_error"])

            candidates = macondo_bot_play(
                cgp,
                bot_code=bot_code,
                cgp_bot_exe=self._cgp_bot_exe,
                macondo_data_dir=self._macondo_cwd,
                timeout=cgp_bot_timeout_seconds(self._spec),
                **(
                    {"on_bestplay_metrics": on_bestplay_metrics}
                    if on_bestplay_metrics is not None
                    else {}
                ),
            )
        else:
            if self._lua_script is None:
                raise RuntimeError(f"Lua script required for opponent {self._spec.opponent_id}")
            candidates = macondo_hasty_play(
                cgp,
                macondo_exe=self._macondo_exe,
                macondo_cwd=self._macondo_cwd,
                lua_script=self._lua_script,
            )
        for play_line in candidates:
            try:
                return parse_macondo_play_line(self._game.board, play_line, self._game.lexicon)
            except IllegalMove:
                continue
        return pass_move()
