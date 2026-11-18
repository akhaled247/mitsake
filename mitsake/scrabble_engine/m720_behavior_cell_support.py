"""Fixed-width equity-anchored behavior-cell move support for M720."""
from __future__ import annotations

from collections.abc import Sequence

from .moves import Move


SUPPORT_WIDTH = 12
EQUITY_ANCHORS = 4


def behavior_cell(features: Sequence[float]) -> tuple[int, int]:
    """Map M714 features to (exposed-premium-count bin, rack-leave-value bin)."""
    if len(features) != 33:
        raise ValueError("M720 requires the frozen 33-feature M714 action vector")
    exposed, leave = float(features[32]), float(features[10])
    if exposed < 0 or not exposed.is_integer():
        raise ValueError("M720 exposed-premium count must be a nonnegative integer")
    exposure_bin = 0 if exposed == 0 else 1 if exposed == 1 else 2
    leave_bin = 0 if leave < 0 else 1 if leave < 5 else 2
    return exposure_bin, leave_bin


def _identity(move: Move) -> tuple:
    if move.kind == "play":
        return "play", move.placement_key()
    if move.kind == "exchange":
        return "exchange", tuple(move.exchange)
    if move.kind == "pass":
        return "pass",
    raise ValueError(f"unknown M720 action kind: {move.kind}")


def select_behavior_cell_support(
    ordered_legal_moves: Sequence[Move],
    action_features: Sequence[Sequence[float]],
    *,
    width: int = SUPPORT_WIDTH,
    anchors: int = EQUITY_ANCHORS,
) -> tuple[Move, ...]:
    """Select equity anchors then distinct-cell elites from frozen move order.

    The caller supplies every legal move in the frozen equity-score-union
    ranking order and its aligned M714 feature vector. A stable order resolves
    all within-cell and final-fallback ties.
    """
    if width != SUPPORT_WIDTH or anchors != EQUITY_ANCHORS:
        raise ValueError("M720 support width and anchor count are frozen at 12 and 4")
    if len(ordered_legal_moves) != len(action_features) or len(ordered_legal_moves) < width:
        raise ValueError("M720 requires aligned features for at least 12 legal moves")
    ids = [_identity(move) for move in ordered_legal_moves]
    if len(set(ids)) != len(ids):
        raise ValueError("M720 legal move input contains duplicate canonical actions")
    cells = [behavior_cell(row) for row in action_features]
    if any(len(row) != 33 for row in action_features):
        raise ValueError("M720 action feature width mismatch")

    selected = list(range(anchors))
    selected_ids = set(ids[:anchors])
    represented = {cells[index] for index in selected}
    for index, identity in enumerate(ids):
        if len(selected) == width:
            break
        if identity in selected_ids or cells[index] in represented:
            continue
        selected.append(index)
        selected_ids.add(identity)
        represented.add(cells[index])
    if len(selected) < width:
        for index, identity in enumerate(ids):
            if len(selected) == width:
                break
            if identity not in selected_ids:
                selected.append(index)
                selected_ids.add(identity)
    if len(selected) != width or len(selected_ids) != width:
        raise AssertionError("M720 failed to produce a unique fixed-width support")
    return tuple(ordered_legal_moves[index] for index in selected)


def equity_top_support(ordered_legal_moves: Sequence[Move], *, width: int = SUPPORT_WIDTH) -> tuple[Move, ...]:
    if width != SUPPORT_WIDTH or len(ordered_legal_moves) < width:
        raise ValueError("M720 control requires at least 12 moves and frozen width 12")
    result = tuple(ordered_legal_moves[:width])
    if len({_identity(move) for move in result}) != width:
        raise ValueError("M720 control contains duplicate actions")
    return result
