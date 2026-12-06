"""Exact endgame search when the bag is empty and both racks are known.

Ordinary play uses `Game` state, not `PublicView`. When the bag is empty the
opponent's multiset is determined, so minimax over the true racks is legal for
the engine. Test fixtures may supply racks explicitly.
"""

from __future__ import annotations

from dataclasses import dataclass

from collections import Counter

from .game import Game, PublicView
from .moves import Move, generate_plays, pass_move
from .tiles import Tile


@dataclass(frozen=True, slots=True)
class EndgameResult:
    score_diff: int
    move: Move | None
    nodes: int
    exact: bool = True


# Total tiles on both racks at or below this count when the bag is empty.
EXACT_ENDGAME_TILE_THRESHOLD = 6


def bag_empty_exact_eligible(
    game: Game, tile_threshold: int = EXACT_ENDGAME_TILE_THRESHOLD
) -> bool:
    if game.over or len(game.bag) != 0:
        return False
    rack_tiles = len(game.racks[0]) + len(game.racks[1])
    return rack_tiles <= tile_threshold


def public_view_exact_eligible(
    view: PublicView, tile_threshold: int = EXACT_ENDGAME_TILE_THRESHOLD
) -> bool:
    if view.bag_count != 0:
        return False
    return len(view.rack) + view.opponent_rack_size <= tile_threshold


def tiles_from_unseen(unseen: Counter) -> list[Tile]:
    tiles: list[Tile] = []
    for letter, count in sorted(unseen.items()):
        for _ in range(count):
            if letter == "?":
                tiles.append(Tile("?", True))
            else:
                tiles.append(Tile(letter, False))
    return tiles


def game_from_public_view(view: PublicView) -> Game:
    """Rebuild a `Game` from public information when the bag is empty.

    With no tiles left in the bag, the unseen multiset is exactly the opponent's
    rack. This is not oracle access during ordinary midgame play.
    """
    if view.bag_count != 0:
        raise ValueError("game_from_public_view requires an empty bag")
    unseen_total = sum(view.unseen.values())
    if unseen_total != view.opponent_rack_size:
        raise ValueError("unseen multiset does not match opponent rack size")
    game = Game(view.lexicon, seed=0, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.turn = view.player
    game.scores = [view.scores[0], view.scores[1]]
    game.consecutive_zeros = view.consecutive_zeros
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.bag = []
    opponent = 1 - view.player
    game.racks[view.player] = list(view.rack)
    game.racks[opponent] = tiles_from_unseen(view.unseen)
    game.assert_tile_invariant()
    return game


def _clone_for_search(game: Game) -> Game:
    data = game.to_dict()
    data["history"] = []
    data["over"] = False
    data["end_reason"] = None
    data["adjustment"] = None
    return Game.from_dict(data, game.lexicon)


def _state_key(game: Game, root_player: int) -> tuple:
    """Identity of a searched position.

    ``root_player`` is part of the key because stored values are that player's
    score difference, not a side-to-move negamax value. ``cache_token()`` is
    part of the key because two in-memory lists can share a name and still
    accept different words, and because ``id(lexicon)`` can be recycled after
    the object is collected. The bag is empty for every legal call.
    ``endgame_mode`` is omitted: ``wespa_double`` and ``transfer`` change the
    spread by the same amount, so they do not change this utility.
    """
    board = tuple(
        tuple(cell.token() if cell is not None else None for cell in row)
        for row in game.board.grid
    )
    return (
        game.lexicon.cache_token(),
        root_player,
        board,
        tuple(sorted(tile.token() for tile in game.racks[0])),
        tuple(sorted(tile.token() for tile in game.racks[1])),
        game.turn,
        tuple(game.scores),
        game.consecutive_zeros,
        game.over,
        game.end_reason,
    )


def _utility(game: Game, root_player: int) -> int:
    return game.scores[root_player] - game.scores[1 - root_player]


def _legal_actions(game: Game) -> list[Move]:
    rack = tuple(game.racks[game.turn])
    actions = generate_plays(game.board, rack, game.lexicon)
    actions.append(pass_move())
    return actions


def solve_exact(
    game: Game,
    *,
    root_player: int | None = None,
    memo: dict | None = None,
    tile_threshold: int = EXACT_ENDGAME_TILE_THRESHOLD,
) -> EndgameResult:
    """Return root-player utility with the acting player choosing the root move."""
    if not bag_empty_exact_eligible(game, tile_threshold):
        raise ValueError("exact solver requires an unfinished position with an empty bag")
    if root_player is None:
        root_player = game.turn
    table = memo if memo is not None else {}
    nodes = 0

    def alphabeta(state: Game, alpha: int, beta: int) -> int:
        nonlocal nodes
        nodes += 1
        key = _state_key(state, root_player)
        cached = table.get(key)
        if cached is not None:
            return cached
        if state.over:
            value = _utility(state, root_player)
            table[key] = value
            return value
        alpha_original, beta_original = alpha, beta
        actions = _legal_actions(state)
        if not actions:
            actions = [pass_move()]
        if state.turn == root_player:
            best = -10**9
            for move in actions:
                child = _clone_for_search(state)
                child.apply(move)
                value = alphabeta(child, alpha, beta)
                best = max(best, value)
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        else:
            best = 10**9
            for move in actions:
                child = _clone_for_search(state)
                child.apply(move)
                value = alphabeta(child, alpha, beta)
                best = min(best, value)
                beta = min(beta, best)
                if alpha >= beta:
                    break
        # Fail-low and fail-high results are bounds, not exact utilities.
        # Keep the public memo contract (integer exact values) by caching
        # only results strictly inside the original search window.
        if alpha_original < best < beta_original:
            table[key] = best
        return best

    actions = _legal_actions(game)
    if not actions:
        actions = [pass_move()]
    maximizing = game.turn == root_player
    best_move = actions[0]
    best_value = -10**9 if maximizing else 10**9
    alpha = -10**9
    beta = 10**9
    for move in actions:
        child = _clone_for_search(game)
        child.apply(move)
        value = alphabeta(child, alpha, beta)
        if (maximizing and value > best_value) or (not maximizing and value < best_value):
            best_value = value
            best_move = move
        if maximizing:
            alpha = max(alpha, best_value)
        else:
            beta = min(beta, best_value)
    return EndgameResult(score_diff=best_value, move=best_move, nodes=nodes, exact=True)
