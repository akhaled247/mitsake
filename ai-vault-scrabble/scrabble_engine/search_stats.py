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
    opponent_legal_moves_total: int = 0
    opponent_legal_moves_max: int = 0
    board_gen_context_lookups: int = 0
    board_gen_context_hits: int = 0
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
            "opponent_legal_moves_total": self.opponent_legal_moves_total,
            "opponent_legal_moves_max": self.opponent_legal_moves_max,
            "board_gen_context_lookups": self.board_gen_context_lookups,
            "board_gen_context_hits": self.board_gen_context_hits,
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
