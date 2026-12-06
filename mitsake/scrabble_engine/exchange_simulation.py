"""Public-world complete-game simulation for experimental exchange ranking.

Uses Scrabble's ordinary score-plus-leave continuation policy and actual
terminal settlement. No unsupported full-rack leaf table is consulted.
"""
from __future__ import annotations

from dataclasses import dataclass
import random
import time
from typing import Callable

from .game import Game, PublicView
from .m683_rollout import physical_assignment
from .moves import Move
from .tiles import Tile


@dataclass(frozen=True)
class SimulationResult:
    complete: bool
    final_spread: int | None
    turns: int
    reason: str
    elapsed_s: float


def static_continuation(view: PublicView) -> Move:
    """Static equity plus the existing legal-exchange policy, public inputs only."""
    from .agents import _exchange_if_strictly_better, _fallback_exchange
    from .native_bridge import native_topk_static_equity
    ranked = native_topk_static_equity(view.board, view.rack, view.lexicon, 1)
    if not ranked:
        return _fallback_exchange(view)
    play = ranked[0][1]
    return _exchange_if_strictly_better(view, play) or play


def simulate_public_action(
    view: PublicView,
    action: Move,
    *,
    world_seed: int,
    continuation: Callable[[PublicView], Move] = static_continuation,
    max_turns: int = 120,
    time_budget_s: float = 1.0,
) -> SimulationResult:
    """Sample a uniform public world and play to settlement or explicit cap.

    Identical view/seed pairs give all root candidates the same initial hidden
    rack and ordered bag. Policies receive only each acting player's public
    observation. Cap results have no score and must never enter a mean as 0.
    The deadline is cooperative between moves; a runner must also enforce a
    process timeout when native move generation can exceed a hard deadline.
    """
    if type(max_turns) is not int or max_turns < 1:
        raise ValueError('max_turns must be a positive integer')
    if not 0 < time_budget_s < float('inf'):
        raise ValueError('time budget must be finite and positive')
    if sum(view.unseen.values()) != view.bag_count + view.opponent_rack_size:
        raise ValueError('public unseen inventory does not match rack plus bag')
    start = time.perf_counter()
    rack, bag = physical_assignment(view.unseen, view.opponent_rack_size, world_seed)
    tile = lambda token: Tile('?', True) if token == '?' else Tile(token, False)
    game = Game(view.lexicon, seed=world_seed, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.racks[view.player] = list(view.rack)
    game.racks[1-view.player] = [tile(t) for t in rack]
    game.bag = [tile(t) for t in reversed(bag)]
    game.scores = list(view.scores)
    game.turn = view.player
    game.consecutive_zeros = view.consecutive_zeros
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.rng = random.Random(world_seed)
    game.assert_tile_invariant()
    turns = 0
    while not game.over:
        if time.perf_counter() - start >= time_budget_s:
            return SimulationResult(False, None, turns, 'time_cap', time.perf_counter()-start)
        if turns >= max_turns:
            return SimulationResult(False, None, turns, 'turn_cap', time.perf_counter()-start)
        move = action if turns == 0 else continuation(game.public_view())
        game.apply(move)
        turns += 1
        game.assert_tile_invariant()
    elapsed = time.perf_counter()-start
    if elapsed >= time_budget_s:
        return SimulationResult(False, None, turns, 'time_cap', elapsed)
    spread = game.scores[view.player] - game.scores[1-view.player]
    return SimulationResult(True, spread, turns, game.end_reason, elapsed)
