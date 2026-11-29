"""M-145: per-turn game timeline JSONL for panel seed replay (EX-182 court).

JSONL record schema (one object per completed turn, ``schema_version`` **1**):

- ``schema_version`` (int): **1** (game timeline; distinct from M-138 trace v1)
- ``timeline_id`` (str): batch label, e.g. ``M-145-smoke``
- ``git_revision`` (str)
- ``panel_json`` (str): source bench JSON path (relative to ai-vault-scrabble when possible)
- ``experiment_id`` (str | null): from panel JSON when present
- ``seed`` (int), ``game_index`` (int), ``search_seat`` (int): 0 or 1
- ``opponent_id`` (str): Macondo opponent id (e.g. ``macondo-simming``)
- ``court``: frozen EX-182 kwargs echo
- ``turn_index`` (int): 0-based ply in replay
- ``player`` (int): seat that just moved
- ``notation`` (str), ``move_score`` (int)
- ``scores`` ([int, int]), ``spread_search`` (int): search seat minus opponent
- ``bag_count`` (int): tiles remaining in bag after the move
- ``phase`` (str): ``opening`` | ``midgame`` | ``late`` (heuristic for M-146)
- ``game_over`` (bool), ``end_reason`` (str | null): terminal flag from history
- ``search_diagnostics`` (object | null): populated on search-seat moves only

Output: ``AI_Vault/experiments/traces/<timeline_id>.jsonl`` (append unless ``--overwrite``).
"""


from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from scrabble_engine.cgp_parity_audit import default_macondo_paths, ex182_search_agent
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import _MacondoAgent
from scrabble_engine.macondo_opponents import get_macondo_opponent
from scrabble_engine.tiles import make_bag
from scrabble_engine.tiles import RACK_SIZE

SCHEMA_VERSION = 1
COURT = {
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 1200.0,
    "search_total_decision_deadline_ms": None,
    "search_cooperative_movegen_deadline": False,
    "search_decision_deadline_reserve_ms": 0.0,
    "search_exact_endgame_tile_threshold": 6,
    "search_candidates": 12,
    "search_trials": 8,
    "search_candidate_pool": "equity_score_union",
    "search_reply_eval": "max_score",
    "search_rollout_utility": "legacy",
    "search_opponent_rack_model": "uniform",
    "depth2_transition": "legacy",
    "depth2_rack_sampling": "uniform",
    "search_clock_policy": "flat",
    "search_depth2_allocator": "uniform",
    "search_bingo_quiescence_extension": False,
    "search_bingo_threat_extension": False,
    "search_lead_flip_extension": False,
    "search_incremental_cross_masks": False,
    "search_depth2_rave_rack_leave": False,
    "search_parallel_rollouts": False,
    "search_parallel_root_policy": "legacy_fixed",
    "search_parallel_root_movegen": False,
    "search_rack_point_control_variate": False,
    "search_antithetic_rack_pairs": False,
    "search_complete_game_rollouts": False,
    "search_depth2_mccfr_rack_response": False,
    "search_depth2_ismcts_rack_response": False,
    "search_depth2_movegen_context_cache": False,
    "search_gumbel_root_policy_improvement": False,
}


def _court_agent(game_seed: int, overrides: dict[str, Any]) -> "SearchAgent":
    """EX-182 frozen court, optionally overridden for knob-court timelines (M-224)."""
    from scrabble_engine.agents import SearchAgent

    if not overrides:
        return ex182_search_agent(game_seed)
    return SearchAgent(
        seed=game_seed,
        candidates=int(overrides.get("candidates", 12)),
        trials=int(overrides.get("trials", 8)),
        rollout_depth=int(overrides.get("rollout_depth", 2)),
        rollout_depth_ms_cap=float(overrides.get("ms_cap", 1200.0)),
        total_decision_deadline_ms=overrides.get("total_decision_deadline_ms"),
        search_cooperative_movegen_deadline=bool(
            overrides.get("search_cooperative_movegen_deadline", False)
        ),
        search_decision_deadline_reserve_ms=float(
            overrides.get("search_decision_deadline_reserve_ms", 0.0)
        ),
        exact_endgame_tile_threshold=int(overrides.get("exact_endgame_tile_threshold", 6)),
        opponent_rack_model=str(overrides.get("opponent_rack_model", "uniform")),
        candidate_pool=str(overrides.get("candidate_pool", "equity_score_union")),
        reply_eval="max_score",
        rollout_utility="legacy",
        depth2_inner_eval=overrides.get("inner_eval", "score"),
        depth2_sequential_halving=bool(overrides.get("sequential_halving", False)),
        depth2_peg1_worlds=bool(overrides.get("peg1_worlds", False)),
        depth2_peg1_preendgame=bool(overrides.get("peg1_preendgame", False)),
        depth2_peg1_iterative_tt=bool(overrides.get("peg1_iterative_tt", False)),
        depth2_peg1_shared_tt=bool(overrides.get("peg1_shared_tt", False)),
        depth2_peg1_lmr=bool(overrides.get("peg1_lmr", False)),
        depth2_peg1_aspiration=bool(overrides.get("peg1_aspiration", False)),
        depth2_peg1_pvs=bool(overrides.get("peg1_pvs", False)),
        depth2_stop99=bool(overrides.get("stop99", False)),
        depth2_reply_topk=int(overrides.get("reply_topk", 0)),
        depth2_reply_tau=float(overrides.get("reply_tau", 10.0)),
        pair_trial_samples=bool(overrides.get("pair_trial_samples", False)),
        depth2_objective=str(overrides.get("depth2_objective", "spread")),
        depth2_transition=str(overrides.get("depth2_transition", "legacy")),
        depth2_rack_sampling=str(overrides.get("depth2_rack_sampling", "uniform")),
        search_clock_policy=str(overrides.get("search_clock_policy", "flat")),
        search_depth2_allocator=str(overrides.get("search_depth2_allocator", "uniform")),
        bingo_quiescence_extension=bool(overrides.get("search_bingo_quiescence_extension", False)),
        bingo_threat_extension=bool(overrides.get("search_bingo_threat_extension", False)),
        lead_flip_extension=bool(overrides.get("search_lead_flip_extension", False)),
        incremental_cross_masks=bool(overrides.get("search_incremental_cross_masks", False)),
        search_depth2_rave_rack_leave=bool(overrides.get("search_depth2_rave_rack_leave", False)),
        search_parallel_rollouts=bool(overrides.get("search_parallel_rollouts", False)),
        search_parallel_root_policy=str(overrides.get("search_parallel_root_policy", "legacy_fixed")),
        search_parallel_root_movegen=bool(overrides.get("search_parallel_root_movegen", False)),
        search_rack_point_control_variate=bool(overrides.get("search_rack_point_control_variate", False)),
        search_antithetic_rack_pairs=bool(overrides.get("search_antithetic_rack_pairs", False)),
        search_complete_game_rollouts=bool(overrides.get("search_complete_game_rollouts", False)),
        search_depth2_mccfr_rack_response=bool(overrides.get("search_depth2_mccfr_rack_response", False)),
        search_depth2_ismcts_rack_response=bool(overrides.get("search_depth2_ismcts_rack_response", False)),
        search_depth2_movegen_context_cache=bool(overrides.get("search_depth2_movegen_context_cache", False)),
        search_gumbel_root_policy_improvement=bool(overrides.get("search_gumbel_root_policy_improvement", False)),
    )


def _git_rev() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True
    ).strip()


def _panel_rel(path: Path) -> str:
    path = path.resolve()
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _phase_heuristic(turn_index: int, bag_count: int, end_reason: str | None) -> str:
    if end_reason in ("playout", "six_zeros"):
        return "late"
    if bag_count <= 10 or turn_index >= 28:
        return "late"
    if turn_index < 8 and bag_count >= 60:
        return "opening"
    return "midgame"


def _stats_record(agent) -> dict[str, Any]:
    stats = agent.last_stats
    if stats is None:
        return {}
    out: dict[str, Any] = {
        "depth2_cap_hit": bool(stats.depth2_cap_hit),
        "depth2_effective_cap_ms": float(getattr(stats, "depth2_effective_cap_ms", 0.0)),
        "depth2_candidate_visits": list(getattr(stats, "depth2_candidate_visits", [])),
        "gumbel_pool_ranks": list(getattr(stats, "gumbel_pool_ranks", [])),
        "gumbel_selected_roots": list(getattr(stats, "gumbel_selected_roots", [])),
        "gumbel_q_ranks": list(getattr(stats, "gumbel_q_ranks", [])),
        "board_bingo_probabilities": list(getattr(stats, "board_bingo_probabilities", [])),
        "board_bingo_support_fallbacks": int(getattr(stats, "board_bingo_support_fallbacks", 0)),
        "board_bingo_stratum_trials": int(getattr(stats, "board_bingo_stratum_trials", 0)),
        "depth2_bingo_extension_trials": int(stats.depth2_bingo_extension_trials),
        "bingo_threat_tests": int(stats.bingo_threat_tests),
        "bingo_threats_found": int(stats.bingo_threats_found),
        "bingo_threat_extension_trials": int(stats.bingo_threat_extension_trials),
        "lead_flip_extension_trials": int(stats.lead_flip_extension_trials),
        "bingo_threats_closed": int(stats.bingo_threats_closed),
        "bingo_threat_opponent_bingos": int(stats.bingo_threat_opponent_bingos),
        "depth2_trials_full": int(stats.depth2_trials_full),
        "depth2_trials_fallback_depth1": int(stats.depth2_trials_fallback_depth1),
        "imm_backup_active": bool(getattr(stats, "imm_backup_active", False)),
        "imm_backup_fallback": bool(getattr(stats, "imm_backup_fallback", False)),
        "imm_backup_candidate_coverage": list(
            getattr(stats, "imm_backup_candidate_coverage", [])
        ),
        "imm_backup_legacy_means": [
            float(value) for value in getattr(stats, "imm_backup_legacy_means", [])
        ],
        "imm_backup_heuristic_means": [
            float(value) for value in getattr(stats, "imm_backup_heuristic_means", [])
        ],
        "imm_backup_mixed_means": [
            float(value) for value in getattr(stats, "imm_backup_mixed_means", [])
        ],
        "rollout_elapsed_ms": float(stats.rollout_elapsed_ms),
        "depth2_equity_gated": bool(getattr(stats, "depth2_equity_gated", False)),
        "exact_endgame_solves": int(stats.exact_solves),
        "exact_endgame_nodes": int(stats.exact_nodes),
        "exact_endgame_seconds": float(stats.exact_seconds),
        "peg1_bstar_expansions": int(getattr(stats, "peg1_bstar_expansions", 0)),
        "peg1_bstar_bound_updates": int(getattr(stats, "peg1_bstar_bound_updates", 0)),
        "peg1_bstar_proof_terminations": int(getattr(stats, "peg1_bstar_proof_terminations", 0)),
        "peg1_bstar_invalid_intervals": int(getattr(stats, "peg1_bstar_invalid_intervals", 0)),
        "peg1_iterative_tt_cross_world_probes": int(
            getattr(stats, "peg1_iterative_tt_cross_world_probes", 0)
        ),
        "peg1_iterative_tt_cross_world_hits": int(
            getattr(stats, "peg1_iterative_tt_cross_world_hits", 0)
        ),
        "posterior_updates": int(stats.posterior_updates),
        "posterior_particles": int(stats.posterior_particles),
        "posterior_effective_sample_size": float(stats.posterior_effective_sample_size),
        "posterior_choice_survivors": int(stats.posterior_choice_survivors),
        "posterior_sampling_seconds": float(stats.posterior_sampling_seconds),
        "decision_deadline_overrun_ms": float(stats.decision_deadline_overrun_ms),
        "movegen_deadline_interrupted": bool(stats.movegen_deadline_interrupted),
        "posterior_fallbacks": int(stats.posterior_fallbacks),
        "posterior_resampling_events": int(stats.posterior_resampling_events),
        "posterior_history_length": int(stats.posterior_history_length),
        "posterior_valid_particles": int(stats.posterior_valid_particles),
        "posterior_fallback_reason": stats.posterior_fallback_reason,
        "draw_conditioned_eligible": bool(getattr(stats, "draw_conditioned_eligible", False)),
        "draw_conditioned_full_update": bool(getattr(stats, "draw_conditioned_full_update", False)),
        "parallel_worker_jobs": list(stats.parallel_worker_jobs),
        "parallel_root_visits": list(stats.parallel_root_visits),
        "parallel_root_peak_in_flight": int(stats.parallel_root_peak_in_flight),
        "rack_point_cv_samples": int(stats.rack_point_cv_samples),
        "rack_point_cv_raw_variance": float(stats.rack_point_cv_raw_variance),
        "rack_point_cv_adjusted_variance": float(stats.rack_point_cv_adjusted_variance),
        "rack_point_cv_covariance": float(stats.rack_point_cv_covariance),
        "antithetic_pair_count": int(stats.antithetic_pair_count),
        "antithetic_pair_covariance": float(stats.antithetic_pair_covariance),
        "antithetic_pair_correlation": float(stats.antithetic_pair_correlation),
        "mccfr_iterations": int(stats.mccfr_iterations),
        "mccfr_root_strategy": [float(value) for value in stats.mccfr_root_strategy],
        "mccfr_root_entropy": float(stats.mccfr_root_entropy),
        "mccfr_response_visits": int(stats.mccfr_response_visits),
        "mccfr_information_sets": int(stats.mccfr_information_sets),
        "mccfr_fallback": bool(stats.mccfr_fallback),
    }
    for name in (
        "despot_scenarios",
        "despot_observation_branches",
        "despot_merged_scenarios",
        "despot_policy_nodes",
        "despot_selected_policy_size",
        "despot_branch_penalty",
        "despot_candidate_coverage",
        "despot_bound_lower",
        "despot_bound_upper",
        "despot_bound_gap",
        "despot_bound_expansions",
        "despot_bound_updates",
        "despot_bound_prunes",
        "despot_bound_invalid",
    ):
        out[name] = getattr(stats, name)
    weight = getattr(agent, "match_margin_weight", None)
    if weight is not None and weight != 0.0:
        out["match_margin_weight"] = float(weight)
    top_k = int(getattr(agent, "depth2_trial_rebalance_top_k", 0) or 0)
    if top_k > 0:
        out["depth2_trial_rebalance_top_k"] = top_k
    return out


def _court_record(overrides: dict[str, Any] | None) -> dict[str, Any]:
    record = dict(COURT)
    if overrides:
        record["search_exact_endgame_tile_threshold"] = int(
            overrides.get(
                "exact_endgame_tile_threshold",
                record["search_exact_endgame_tile_threshold"],
            )
        )
        record["overrides"] = overrides
        court_fields = {
            "rollout_depth": "search_rollout_depth",
            "ms_cap": "search_rollout_depth_ms_cap",
            "trials": "search_trials",
            "candidates": "search_candidates",
            "depth2_objective": "search_depth2_objective",
            "depth2_transition": "depth2_transition",
            "depth2_rack_sampling": "depth2_rack_sampling",
            "search_clock_policy": "search_clock_policy",
            "search_depth2_allocator": "search_depth2_allocator",
            "candidate_pool": "search_candidate_pool",
            "total_decision_deadline_ms": "search_total_decision_deadline_ms",
            "search_cooperative_movegen_deadline": "search_cooperative_movegen_deadline",
            "search_decision_deadline_reserve_ms": "search_decision_deadline_reserve_ms",
        }
        for override_key, court_key in court_fields.items():
            if override_key in overrides:
                record[court_key] = overrides[override_key]
        record["search_opponent_rack_model"] = str(
            overrides.get("opponent_rack_model", record["search_opponent_rack_model"])
        )
        for option in (
            "search_parallel_rollouts",
            "search_parallel_root_movegen",
            "search_rack_point_control_variate",
            "search_antithetic_rack_pairs",
            "search_complete_game_rollouts",
            "search_depth2_mccfr_rack_response",
            "search_depth2_ismcts_rack_response",
            "search_depth2_movegen_context_cache",
            "search_gumbel_root_policy_improvement",
            "search_cooperative_movegen_deadline",
        ):
            if option in overrides:
                record[option] = bool(overrides[option])
        if "search_parallel_root_policy" in overrides:
            record["search_parallel_root_policy"] = str(overrides["search_parallel_root_policy"])
    return record


def resolve_panel_game(
    panel: dict[str, Any], *, seed: int | None, game_index: int | None
) -> tuple[dict[str, Any], str]:
    rows = panel.get("games_detail") or []
    if not rows:
        raise ValueError("panel JSON has no games_detail")
    if seed is not None:
        row = next((r for r in rows if int(r["seed"]) == int(seed)), None)
        if row is None:
            raise ValueError(f"seed {seed} not in panel games_detail")
    elif game_index is not None:
        row = next((r for r in rows if int(r["index"]) == int(game_index)), None)
        if row is None:
            raise ValueError(f"game_index {game_index} not in panel games_detail")
    else:
        row = rows[0]
    opponent = row.get("external_source") or panel.get("external_source") or "macondo-simming"
    return row, str(opponent)


def seeds_from_panel_json(path: Path) -> list[int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [int(r["seed"]) for r in data.get("games_detail", [])]


def _install_timeline_hook(
    game: Game,
    *,
    search_seat: int,
    sink: list[dict[str, Any]],
    base_meta: dict[str, Any],
    pending_diag: list[dict[str, Any] | None],
) -> None:
    turn_index = 0
    orig_finish = game._finish_turn

    def _finish_turn(score: int, text: str) -> None:
        nonlocal turn_index
        player = game.turn
        diag = pending_diag[0] if player == search_seat else None
        orig_finish(score, text)
        entry = game.history[-1]
        scores = entry["scores"]
        spread = int(scores[search_seat] - scores[1 - search_seat])
        end = entry.get("end")
        bag_count = len(game.bag)
        sink.append(
            {
                **base_meta,
                "turn_index": turn_index,
                "player": player,
                "notation": entry["notation"],
                "move_score": int(entry["score"]),
                "scores": list(scores),
                "spread_search": spread,
                "bag_count": bag_count,
                "phase": _phase_heuristic(turn_index, bag_count, end),
                "game_over": end is not None,
                "end_reason": end,
                "search_diagnostics": diag,
            }
        )
        turn_index += 1
        pending_diag[0] = None

    game._finish_turn = _finish_turn  # type: ignore[method-assign]


def _new_game(lexicon, seed: int) -> Game:
    game = Game(lexicon, seed=seed)
    game.bag = make_bag()
    game.rng.shuffle(game.bag)
    game.racks[0] = game._draw(RACK_SIZE)
    game.racks[1] = game._draw(RACK_SIZE)
    game.assert_tile_invariant()
    return game


def replay_game_timeline(
    lexicon,
    game_seed: int,
    *,
    game_index: int,
    opponent_id: str,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    cgp_bot_exe: Path | None,
    base_meta: dict[str, Any],
    court_overrides: dict[str, Any] | None = None,
    max_turns: int = 120,
) -> list[dict[str, Any]]:
    search_seat = 0 if game_index % 2 == 0 else 1
    game = _new_game(lexicon, game_seed)
    sink: list[dict[str, Any]] = []
    pending: list[dict[str, Any] | None] = [None]
    _install_timeline_hook(
        game,
        search_seat=search_seat,
        sink=sink,
        base_meta=base_meta,
        pending_diag=pending,
    )

    spec = get_macondo_opponent(opponent_id)
    agent = _court_agent(game_seed, court_overrides or {})

    class _TraceSearch:
        def choose(self, view):  # noqa: ANN001
            move = agent.choose(view)
            pending[0] = _stats_record(agent)
            return move

    wrapped = _TraceSearch()

    def agent_for_turn(player: int):
        if player == search_seat:
            return wrapped
        return _MacondoAgent(
            game,
            spec=spec,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
            cgp_bot_exe=cgp_bot_exe,
        )

    play_match(game, agent_for_turn, max_turns=max_turns)
    return sink


def _panel_games_to_replay(
    panel: dict[str, Any],
    *,
    seed: int | None,
    game_index: int | None,
    max_games: int | None,
) -> list[tuple[dict[str, Any], str]]:
    rows = panel.get("games_detail") or []
    if seed is not None:
        return [resolve_panel_game(panel, seed=seed, game_index=None)]
    if game_index is not None:
        return [resolve_panel_game(panel, seed=None, game_index=game_index)]
    if max_games is not None:
        limited = rows[:max_games]
        out: list[tuple[dict[str, Any], str]] = []
        for row in limited:
            opponent = row.get("external_source") or panel.get("external_source") or "macondo-simming"
            out.append((row, str(opponent)))
        return out
    return [resolve_panel_game(panel, seed=None, game_index=None)]


def run_timeline_replay(
    *,
    panel_json: Path,
    out_path: Path,
    timeline_id: str,
    seed: int | None,
    game_index: int | None,
    max_games: int | None,
    overwrite: bool,
    dry_run: bool,
    max_turns: int,
    court_overrides: dict[str, Any] | None = None,
) -> int:
    panel_json = panel_json.resolve()
    if not panel_json.is_file():
        print(f"missing panel json {panel_json}", file=sys.stderr)
        return 2

    panel = json.loads(panel_json.read_text(encoding="utf-8"))
    games = _panel_games_to_replay(
        panel, seed=seed, game_index=game_index, max_games=max_games
    )
    experiment_id = panel.get("experiment_id")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and not overwrite and not dry_run:
        print(f"refusing to append without --overwrite: {out_path}", file=sys.stderr)
        return 2

    if dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "schema_version": SCHEMA_VERSION,
                    "games": [
                        {"seed": int(r[0]["seed"]), "game_index": int(r[0]["index"]), "opponent_id": r[1]}
                        for r in games
                    ],
                    "out_path": str(out_path),
                    "timeline_id": timeline_id,
                },
                indent=2,
            )
        )
        return 0

    macondo_exe, macondo_cwd, lua_default = default_macondo_paths(REPO)
    if not macondo_exe.is_file():
        print(f"missing {macondo_exe}", file=sys.stderr)
        return 2

    lua_script = lua_default
    from scrabble_engine.macondo_opponents import CGP_BOT_ORACLE, cgp_bot_helper_path, require_cgp_bot_helper

    lex = get_cached_lexicon(str(default_lexicon_path()))
    rev = _git_rev()
    total_turns = 0
    mode = "w" if overwrite or not out_path.exists() else "a"

    with out_path.open(mode, encoding="utf-8") as fh:
        for row, opponent_id in games:
            spec = get_macondo_opponent(opponent_id)
            if spec.oracle == CGP_BOT_ORACLE:
                cgp_bot = require_cgp_bot_helper(macondo_cwd)
            else:
                cgp_bot = cgp_bot_helper_path(macondo_cwd)
            game_seed = int(row["seed"])
            g_index = int(row["index"])
            base_meta = {
                "schema_version": SCHEMA_VERSION,
                "timeline_id": timeline_id,
                "git_revision": rev,
                "panel_json": _panel_rel(panel_json),
                "experiment_id": experiment_id,
                "seed": game_seed,
                "game_index": g_index,
                "search_seat": 0 if g_index % 2 == 0 else 1,
                "opponent_id": opponent_id,
                "court": _court_record(court_overrides),
            }
            rows = replay_game_timeline(
                lex,
                game_seed,
                game_index=g_index,
                opponent_id=opponent_id,
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_script,
                cgp_bot_exe=cgp_bot,
                base_meta=base_meta,
                court_overrides=court_overrides,
                max_turns=max_turns,
            )
            for record in rows:
                fh.write(json.dumps(record, sort_keys=True) + "\n")
            total_turns += len(rows)
            fh.flush()

    print(f"wrote {total_turns} turns ({len(games)} games) -> {out_path}")
    return 0 if total_turns >= 1 else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--panel-json",
        type=Path,
        default=AI_VAULT_ROOT
        / "experiments"
        / "bench-external"
        / "EX-196_confirm_20263571_10games.json",
    )
    parser.add_argument("--timeline-id", default="M-145-smoke")
    parser.add_argument(
        "--jsonl-out",
        type=Path,
        default=None,
        help="default AI_Vault/experiments/traces/<timeline-id>.jsonl",
    )
    parser.add_argument("--seed", type=int, default=None, help="game seed from panel")
    parser.add_argument("--game-index", type=int, default=None, help="games_detail index")
    parser.add_argument(
        "--max-games",
        type=int,
        default=None,
        help="replay first N games from panel (when --seed/--game-index unset)",
    )
    parser.add_argument("--max-turns", type=int, default=120)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--inner-eval",
        default=None,
        choices=("score", "static_equity", "equity_select", "equity_charge", "counter_search"),
        help="search_depth2_inner_eval override (EX-206 family)",
    )
    parser.add_argument("--sequential-halving", action="store_true", help="EX-209")
    parser.add_argument("--peg1-worlds", action="store_true", help="EX-210")
    parser.add_argument("--peg1-preendgame", action="store_true", help="EX-246 staged one-bag continuation")
    parser.add_argument("--peg1-iterative-tt", action="store_true", help="EX-247 TT-backed iterative PEG")
    parser.add_argument("--peg1-shared-tt", action="store_true", help="EX-252 shared cross-world PEG TT")
    parser.add_argument("--peg1-lmr", action="store_true", help="EX-248 late-move-reduced iterative PEG")
    parser.add_argument("--peg1-aspiration", action="store_true", help="EX-249 aspiration-window iterative PEG")
    parser.add_argument("--peg1-pvs", action="store_true", help="EX-250 PVS iterative PEG")
    parser.add_argument("--rollout-depth", type=int, default=None, help="1 | 2 | 4")
    parser.add_argument("--trials", type=int, default=None)
    parser.add_argument("--candidates", type=int, default=None)
    parser.add_argument("--candidate-pool", choices=("equity", "equity_score_union", "equity_score_union_capfill", "equity4_score8", "equity4_score8_budget96", "equity4_score8_capfill", "strategic_action_abstraction"), default=None)
    parser.add_argument("--ms-cap", type=float, default=None)
    parser.add_argument("--total-decision-deadline-ms", type=float, default=None)
    parser.add_argument("--search-decision-deadline-reserve-ms", type=float, default=None)
    parser.add_argument("--exact-endgame-tile-threshold", type=int, default=None)
    parser.add_argument(
        "--opponent-rack-model",
        choices=(
            "uniform", "observed_play_posterior", "counterfactual_choice_filter",
            "persistent_observed_play_smc", "resample_move_observed_play",
            "draw_conditioned_observed_play", "observed_play_softmax_posterior",
        ),
        default=None,
    )
    parser.add_argument("--reply-topk", type=int, default=None, help="EX-215 stochastic reply K")
    parser.add_argument("--reply-tau", type=float, default=None)
    parser.add_argument("--stop99", action="store_true", help="EX-214")
    parser.add_argument("--pair-trial-samples", action="store_true", help="EX-220 paired complete worlds")
    parser.add_argument(
        "--depth2-objective",
        choices=("spread", "win_prob", "empirical_win_prob", "cvar25", "margin_cvar25", "despot", "despot_bound", "imm_backup"),
        default=None,
        help="Depth-2 objective (spread, win probability, CVaR-25, state-conditioned CVaR-25, or sparse policy)",
    )
    parser.add_argument("--depth2-transition", choices=("legacy", "legal_state"), default=None)
    parser.add_argument("--depth2-rack-sampling", choices=("uniform", "bingo_stratified", "board_bingo_stratified"), default=None)
    parser.add_argument("--search-clock-policy", choices=("flat", "branch_complexity", "move_stability", "game_time_fixed", "game_time_bank"), default=None)
    parser.add_argument("--search-depth2-allocator", choices=("uniform", "puct_root", "progressive_widening", "uniform_total", "ucbv_root", "paired_sequential_halving"), default=None)
    parser.add_argument("--bingo-quiescence-extension", action="store_true")
    parser.add_argument("--bingo-threat-extension", action="store_true")
    parser.add_argument("--lead-flip-extension", action="store_true")
    parser.add_argument("--incremental-cross-masks", action="store_true")
    parser.add_argument("--search-depth2-rave-rack-leave", action="store_true")
    parser.add_argument("--search-parallel-rollouts", action="store_true")
    parser.add_argument("--search-parallel-root-policy", choices=("legacy_fixed", "fixed", "wu_uct", "top_two_thompson"), default=None)
    parser.add_argument("--search-parallel-root-movegen", action="store_true")
    parser.add_argument("--search-rack-point-control-variate", action="store_true")
    parser.add_argument("--search-antithetic-rack-pairs", action="store_true")
    parser.add_argument("--search-complete-game-rollouts", action="store_true")
    parser.add_argument("--search-depth2-mccfr-rack-response", action="store_true")
    parser.add_argument("--search-depth2-ismcts-rack-response", action="store_true")
    parser.add_argument("--search-depth2-movegen-context-cache", action="store_true")
    parser.add_argument("--search-gumbel-root-policy-improvement", action="store_true")
    parser.add_argument("--search-cooperative-movegen-deadline", action="store_true")
    args = parser.parse_args(argv)
    overrides: dict[str, Any] = {}
    if args.inner_eval:
        overrides["inner_eval"] = args.inner_eval
    if args.sequential_halving:
        overrides["sequential_halving"] = True
    if args.peg1_worlds:
        overrides["peg1_worlds"] = True
    if args.peg1_preendgame:
        overrides["peg1_preendgame"] = True
    if args.peg1_iterative_tt:
        overrides["peg1_iterative_tt"] = True
    if args.peg1_shared_tt:
        overrides["peg1_shared_tt"] = True
    if args.peg1_lmr:
        overrides["peg1_lmr"] = True
    if args.peg1_aspiration:
        overrides["peg1_aspiration"] = True
    if args.peg1_pvs:
        overrides["peg1_pvs"] = True
    if args.rollout_depth is not None:
        overrides["rollout_depth"] = args.rollout_depth
    if args.trials is not None:
        overrides["trials"] = args.trials
    if args.candidates is not None:
        overrides["candidates"] = args.candidates
    if args.candidate_pool is not None:
        overrides["candidate_pool"] = args.candidate_pool
    if args.ms_cap is not None:
        overrides["ms_cap"] = args.ms_cap
    if args.total_decision_deadline_ms is not None:
        overrides["total_decision_deadline_ms"] = args.total_decision_deadline_ms
    if args.search_decision_deadline_reserve_ms is not None:
        overrides["search_decision_deadline_reserve_ms"] = args.search_decision_deadline_reserve_ms
    if args.exact_endgame_tile_threshold is not None:
        overrides["exact_endgame_tile_threshold"] = args.exact_endgame_tile_threshold
    if args.opponent_rack_model is not None:
        overrides["opponent_rack_model"] = args.opponent_rack_model
    if args.reply_topk is not None:
        overrides["reply_topk"] = args.reply_topk
    if args.reply_tau is not None:
        overrides["reply_tau"] = args.reply_tau
    if args.stop99:
        overrides["stop99"] = True
    if args.pair_trial_samples:
        overrides["pair_trial_samples"] = True
    if args.depth2_objective is not None:
        overrides["depth2_objective"] = args.depth2_objective
    if args.depth2_transition is not None:
        overrides["depth2_transition"] = args.depth2_transition
    if args.depth2_rack_sampling is not None:
        overrides["depth2_rack_sampling"] = args.depth2_rack_sampling
    if args.search_clock_policy is not None:
        overrides["search_clock_policy"] = args.search_clock_policy
    if args.search_depth2_allocator is not None:
        overrides["search_depth2_allocator"] = args.search_depth2_allocator
    if args.bingo_quiescence_extension:
        overrides["search_bingo_quiescence_extension"] = True
    if args.bingo_threat_extension:
        overrides["search_bingo_threat_extension"] = True
    if args.lead_flip_extension:
        overrides["search_lead_flip_extension"] = True
    if args.incremental_cross_masks:
        overrides["search_incremental_cross_masks"] = True
    if args.search_depth2_rave_rack_leave:
        overrides["search_depth2_rave_rack_leave"] = True
    if args.search_parallel_rollouts:
        overrides["search_parallel_rollouts"] = True
    if args.search_parallel_root_policy is not None:
        overrides["search_parallel_root_policy"] = args.search_parallel_root_policy
    if args.search_parallel_root_movegen:
        overrides["search_parallel_root_movegen"] = True
    if args.search_rack_point_control_variate:
        overrides["search_rack_point_control_variate"] = True
    if args.search_antithetic_rack_pairs:
        overrides["search_antithetic_rack_pairs"] = True
    if args.search_complete_game_rollouts:
        overrides["search_complete_game_rollouts"] = True
    if args.search_depth2_mccfr_rack_response:
        overrides["search_depth2_mccfr_rack_response"] = True
    if args.search_depth2_ismcts_rack_response:
        overrides["search_depth2_ismcts_rack_response"] = True
    if args.search_depth2_movegen_context_cache:
        overrides["search_depth2_movegen_context_cache"] = True
    if args.search_gumbel_root_policy_improvement:
        overrides["search_gumbel_root_policy_improvement"] = True
    if args.search_cooperative_movegen_deadline:
        overrides["search_cooperative_movegen_deadline"] = True
    out = args.jsonl_out or (
        AI_VAULT_ROOT / "experiments" / "traces" / f"{args.timeline_id}.jsonl"
    )
    return run_timeline_replay(
        panel_json=args.panel_json,
        out_path=out,
        timeline_id=args.timeline_id,
        seed=args.seed,
        game_index=args.game_index,
        max_games=args.max_games,
        overwrite=args.overwrite,
        dry_run=args.dry_run,
        max_turns=args.max_turns,
        court_overrides=overrides or None,
    )


if __name__ == "__main__":
    raise SystemExit(main())
