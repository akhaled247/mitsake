"""Instrumentation for search and move-generation benchmarks."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SearchStats:
    root_legal_moves: int = 0
    candidates: int = 0
    trials: int = 0
    simulations: int = 0
    opponent_reply_generations: int = 0
    root_generations: int = 0
    opponent_reply_max_score_calls: int = 0
    opponent_reply_play_generations: int = 0
    our_counter_generations: int = 0
    rollout_elapsed_ms: float = 0.0
    depth2_cap_hit: bool = False
    depth2_equity_gated: bool = False
    depth2_trials_full: int = 0
    depth2_trials_fallback_depth1: int = 0
    root_playout_trials: int = 0
    opponent_legal_moves_total: int = 0
    opponent_legal_moves_max: int = 0
    board_gen_context_lookups: int = 0
    board_gen_context_hits: int = 0
    exact_seconds: float = 0.0
    exact_solves: int = 0
    exact_nodes: int = 0
    posterior_updates: int = 0
    posterior_particles: int = 0
    posterior_effective_sample_size: float = 0.0
    posterior_sampling_seconds: float = 0.0
    posterior_fallbacks: int = 0
    root_gen_seconds: float = 0.0
    sampling_seconds: float = 0.0
    reply_seconds: float = 0.0
    sample_draws: int = 0
    wall_seconds: float = 0.0

    def replies_per_second(self) -> float | None:
        if self.wall_seconds <= 0:
            return None
        return self.opponent_reply_generations / self.wall_seconds

    def to_dict(self) -> dict:
        rps = self.replies_per_second()
        return {
            "root_legal_moves": self.root_legal_moves,
            "candidates": self.candidates,
            "trials": self.trials,
            "simulations": self.simulations,
            "opponent_reply_generations": self.opponent_reply_generations,
            "root_generations": self.root_generations,
            "opponent_reply_max_score_calls": self.opponent_reply_max_score_calls,
            "opponent_reply_play_generations": self.opponent_reply_play_generations,
            "our_counter_generations": self.our_counter_generations,
            "rollout_elapsed_ms": round(self.rollout_elapsed_ms, 3),
            "depth2_cap_hit": self.depth2_cap_hit,
            "depth2_equity_gated": self.depth2_equity_gated,
            "depth2_trials_full": self.depth2_trials_full,
            "depth2_trials_fallback_depth1": self.depth2_trials_fallback_depth1,
            "root_playout_trials": self.root_playout_trials,
            "opponent_legal_moves_total": self.opponent_legal_moves_total,
            "opponent_legal_moves_max": self.opponent_legal_moves_max,
            "board_gen_context_lookups": self.board_gen_context_lookups,
            "board_gen_context_hits": self.board_gen_context_hits,
            "exact_seconds": round(self.exact_seconds, 6),
            "exact_solves": self.exact_solves,
            "exact_nodes": self.exact_nodes,
            "posterior_updates": self.posterior_updates,
            "posterior_particles": self.posterior_particles,
            "posterior_effective_sample_size": round(self.posterior_effective_sample_size, 4),
            "posterior_sampling_seconds": round(self.posterior_sampling_seconds, 6),
            "posterior_fallbacks": self.posterior_fallbacks,
            "root_gen_seconds": round(self.root_gen_seconds, 6),
            "sampling_seconds": round(self.sampling_seconds, 6),
            "reply_seconds": round(self.reply_seconds, 6),
            "sample_draws": self.sample_draws,
            "wall_seconds": round(self.wall_seconds, 6),
            "opponent_reply_generations_per_second": round(rps, 3) if rps is not None else None,
        }


@dataclass
class MoveGenStats:
    calls: int = 0
    legal_moves_total: int = 0
    wall_seconds: float = 0.0

    def to_dict(self) -> dict:
        return {
            "calls": self.calls,
            "legal_moves_total": self.legal_moves_total,
            "wall_seconds": round(self.wall_seconds, 6),
            "mean_moves_per_call": (
                round(self.legal_moves_total / self.calls, 2) if self.calls else None
            ),
        }
