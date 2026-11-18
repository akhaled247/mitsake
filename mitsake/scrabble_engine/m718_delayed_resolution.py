"""Tiny exact oracle and Scrabble information-set keys for M718 research."""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence


def _validate_world_matrices(world_matrices: Sequence[Sequence[Sequence[float]]]) -> tuple[int, int, int]:
    if not world_matrices:
        raise ValueError("at least one hidden world is required")
    rows = len(world_matrices[0])
    cols = len(world_matrices[0][0]) if rows else 0
    if rows == 0 or cols == 0:
        raise ValueError("payoff matrix must have at least one action per player")
    for matrix in world_matrices:
        if len(matrix) != rows or any(len(row) != cols for row in matrix):
            raise ValueError("all worlds must share the same abstract action dimensions")
        if any(not math.isfinite(float(value)) for row in matrix for value in row):
            raise ValueError("payoffs must be finite")
    return len(world_matrices), rows, cols


def delayed_resolution_pure_value(
    world_matrices: Sequence[Sequence[Sequence[float]]],
) -> tuple[float, int, int]:
    """Solve a tiny zero-sum root/one-opponent-infoset game.

    Rows are root actions, columns are the opponent's shared action at one
    information set. Worlds are averaged before the opponent's action is
    selected, so the opponent cannot condition on hidden world identity.
    This exact pure-strategy oracle is intentionally narrow; it is not a
    general extensive-form game solver.
    """
    count, rows, cols = _validate_world_matrices(world_matrices)
    expected = [[sum(float(world[r][c]) for world in world_matrices) / count
                 for c in range(cols)] for r in range(rows)]
    row_values = [min(row) for row in expected]
    root_action = max(range(rows), key=lambda r: (row_values[r], -r))
    opponent_action = min(range(cols), key=lambda c: (expected[root_action][c], c))
    return expected[root_action][opponent_action], root_action, opponent_action


def perfect_information_value(
    world_matrices: Sequence[Sequence[Sequence[float]]],
) -> tuple[float, int]:
    """PIMC control: optimize a separate opponent action inside each world."""
    count, rows, cols = _validate_world_matrices(world_matrices)
    row_values = [sum(min(float(world[r][c]) for c in range(cols))
                      for world in world_matrices) / count for r in range(rows)]
    root_action = max(range(rows), key=lambda r: (row_values[r], -r))
    return row_values[root_action], root_action


def scrabble_information_set_key(state: Mapping) -> tuple:
    """Encode one player's observation; omit other rack and bag order.

    Required fields: actor, board_fingerprint, scores, own_rack, bag_count,
    consecutive_zeros, and public_history. Private fields for other players
    and hidden bag order are deliberately ignored.
    """
    required = ("actor", "board_fingerprint", "scores", "own_rack", "bag_count",
                "consecutive_zeros", "public_history")
    missing = [name for name in required if name not in state]
    if missing:
        raise ValueError(f"information state missing fields: {missing}")
    actor = int(state["actor"])
    if actor not in (0, 1):
        raise ValueError("actor must be player 0 or 1")
    history = tuple(tuple(event) for event in state["public_history"])
    return (actor, state["board_fingerprint"], tuple(map(int, state["scores"])),
            tuple(sorted(map(str, state["own_rack"]))), int(state["bag_count"]),
            int(state["consecutive_zeros"]), history)


def game_information_set_key(game, actor: int | None = None) -> tuple:
    """Encode the current player's Scrabble observation from a full Game.

    Full game states can differ in an opponent rack or bag order while mapping
    to the same key. Public history is copied into immutable scalar tuples.
    """
    if actor is None:
        actor = game.turn
    if actor not in (0, 1):
        raise ValueError("actor must be player 0 or 1")
    events = tuple(
        (int(event["player"]), str(event["notation"]), int(event["score"]),
         tuple(map(int, event["scores"])))
        for event in game.history
    )
    return scrabble_information_set_key({
        "actor": actor,
        "board_fingerprint": game.board.fingerprint(),
        "scores": game.scores,
        "own_rack": tuple(tile.token() for tile in game.racks[actor]),
        "bag_count": len(game.bag),
        "consecutive_zeros": game.consecutive_zeros,
        "public_history": events,
    })
