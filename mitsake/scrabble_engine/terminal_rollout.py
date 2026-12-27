"""Paired public-world terminal rollout evaluation.

This module implements the opt-in late-game candidate evaluator developed in
exploration.  For each candidate root play, it advances the candidate into the
same sampled public world (same hidden opponent rack and ordered bag) and plays
the game to settlement with the deterministic native static-equity policy.
Candidates are compared by mean terminal spread over completed paired worlds.
No hidden information is read.
"""
from __future__ import annotations

import random
import statistics
import time

from .game import Game, PublicView
from .moves import Move, generate_exchanges, pass_move
from .tiles import Tile


def _token_tile(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    return Tile(token.upper(), token.islower())


def make_public_world(view: PublicView, world_seed: int) -> Game:
    """Construct a consistent public-information world for ``world_seed``."""
    pool = [
        token
        for token, count in view.unseen.items()
        for _ in range(int(count))
    ]
    rng = random.Random(world_seed)
    rng.shuffle(pool)
    cut = int(view.opponent_rack_size)
    game = Game(view.lexicon, seed=world_seed, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.racks[view.player] = list(view.rack)
    game.racks[1 - view.player] = [_token_tile(token) for token in pool[:cut]]
    game.bag = [_token_tile(token) for token in pool[cut:]]
    game.scores = list(view.scores)
    game.turn = int(view.player)
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.assert_tile_invariant()
    return game


def static_equity_continuation(game: Game) -> Move:
    """Deterministic static-equity play (existing exchange/pass fallback)."""
    from .native_bridge import native_topk_static_equity

    view = game.public_view()
    ranked = native_topk_static_equity(view.board, view.rack, view.lexicon, k=1)
    if ranked:
        return ranked[0][1]
    exchanges = generate_exchanges(view.rack, view.bag_count)
    return exchanges[0] if exchanges else pass_move()


def finish_terminal_world(game: Game, *, max_plies: int = 180) -> list[int]:
    """Play a sampled world to settlement with the static-equity policy."""
    ply = len(game.history)
    while not game.over and ply < max_plies:
        game.apply(static_equity_continuation(game))
        ply += 1
    if not game.over:
        raise RuntimeError("terminal rollout exceeded maximum plies")
    return [int(value) for value in game.scores]


def evaluate_candidates(
    view: PublicView,
    moves: list[Move],
    *,
    worlds: int,
    world_seed_base: int,
    deadline: float,
    guard_score_limit: int | None = None,
    opponent_replies: int = 1,
    opponent_reply_aggregate: str = "min",
) -> dict:
    """Evaluate paired terminal worlds for candidates under a cooperative deadline.

    With ``opponent_replies == 1`` (the legacy terminal-rollout path), the
    continuation follows the deterministic static-equity policy directly.
    With ``opponent_replies > 1``, the first opponent response is enumerated
    from the top static-equity replies and the candidate value is the minimum
    (or mean) terminal spread across those explicit responses; continuation
    after the response is the static-equity policy. Complete worlds only enter
    the means. A world interrupted by the deadline is discarded. If no world
    completes, index 0 is returned as an explicit fallback.
    """
    if not moves:
        raise ValueError("moves must not be empty")
    if opponent_replies < 1:
        raise ValueError("opponent_replies must be positive")
    if opponent_reply_aggregate not in ("min", "mean"):
        raise ValueError("opponent_reply_aggregate must be 'min' or 'mean'")
    actor = int(view.player)
    n = len(moves)
    sums = [0.0] * n
    completed = 0
    for world_index in range(int(worlds)):
        if time.perf_counter() >= deadline:
            break
        world_seed = int(world_seed_base) + world_index
        values: list[float] = []
        interrupted = False
        for move in moves:
            if time.perf_counter() >= deadline:
                interrupted = True
                break
            game = make_public_world(view, world_seed)
            game.apply(move)
            if opponent_replies == 1 or game.over:
                scores = finish_terminal_world(game)
                values.append(float(scores[actor] - scores[1 - actor]))
                continue
            from .native_bridge import native_topk_static_equity

            opponent_view = game.public_view()
            replies = [
                reply
                for _, reply in native_topk_static_equity(
                    opponent_view.board,
                    opponent_view.rack,
                    opponent_view.lexicon,
                    k=opponent_replies,
                )
            ]
            if not replies:
                replies = [pass_move()]
            branch_values: list[float] = []
            for reply in replies:
                branch = make_public_world(view, world_seed)
                branch.apply(move)
                if not branch.over:
                    branch.apply(reply)
                branch_scores = finish_terminal_world(branch)
                branch_values.append(
                    float(branch_scores[actor] - branch_scores[1 - actor])
                )
            if opponent_reply_aggregate == "min":
                values.append(min(branch_values))
            else:
                values.append(statistics.fmean(branch_values))
        if interrupted:
            break
        for index, value in enumerate(values):
            sums[index] += value
        completed += 1
    means = [value / completed if completed else 0.0 for value in sums]
    if completed == 0:
        return {
            "selected_index": 0,
            "means": means,
            "worlds_completed": 0,
            "fallback": True,
        }
    allowed = [
        index
        for index, move in enumerate(moves)
        if guard_score_limit is None or move.score >= guard_score_limit
    ]
    if not allowed:
        allowed = [0]
    selected = max(allowed, key=lambda index: (means[index], -index))
    return {
        "selected_index": int(selected),
        "means": means,
        "worlds_completed": int(completed),
        "fallback": False,
    }
