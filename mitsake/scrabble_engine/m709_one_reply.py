"""One-reply response-aware ranking over a finite hidden-rack distribution."""
from __future__ import annotations

import math
import time
from collections import Counter
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class RootReplyValue:
    action: Hashable
    expected_spread: float
    expected_reply_score: float


@dataclass(frozen=True)
class OneReplyAnalysis:
    ranking: tuple[RootReplyValue, ...]
    hidden_world_count: int
    legal_root_count: int
    world_reply_expansions: int
    elapsed_seconds: float


class M709ResourceLimit(RuntimeError):
    def __init__(self, message: str, *, elapsed: float, expansions: int):
        super().__init__(message)
        self.elapsed = elapsed
        self.expansions = expansions


def analyze_public_view_one_reply(
    view, *, max_seconds: float = 20.0, max_expansions: int = 100_000,
) -> OneReplyAnalysis:
    """Rank every legal root play against exact hidden racks and native replies."""
    from .native_bridge import native_list_plays
    from .tiles import Tile

    if not math.isfinite(max_seconds) or max_seconds <= 0 or max_expansions <= 0:
        raise ValueError("M709 resource limits must be positive")
    started = time.monotonic()
    if view.bag_count not in (1, 2, 3):
        raise ValueError("M709 is defined only for bag sizes 1-3")
    worlds = rack_world_probabilities(view.unseen, view.opponent_rack_size)
    actions = native_list_plays(view.board, list(view.rack), view.lexicon)
    if len(actions) < 2:
        raise ValueError("M709 requires at least two legal root plays")
    cache = {}
    expansions = 0

    def replies(action, rack_tokens):
        nonlocal expansions
        elapsed = time.monotonic() - started
        if elapsed >= max_seconds:
            raise M709ResourceLimit(
                "M709 per-root time cap exceeded",
                elapsed=elapsed,
                expansions=expansions,
            )
        key = tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in action.placements))
        board = cache.get(key)
        if board is None:
            board = view.board.copy()
            for placement in action.placements:
                board.place(
                    placement.row,
                    placement.col,
                    Tile(placement.letter, placement.is_blank),
                )
            cache[key] = board
        rack = [Tile("?", True) if token == "?" else Tile(token) for token in rack_tokens]
        legal_replies = native_list_plays(board, rack, view.lexicon)
        expansions += len(legal_replies)
        if expansions > max_expansions:
            raise M709ResourceLimit(
                "M709 per-root expansion cap exceeded",
                elapsed=time.monotonic() - started,
                expansions=expansions,
            )
        return (move.score for move in legal_replies)

    current_spread = view.scores[view.player] - view.scores[1 - view.player]
    ranking = rank_one_reply_actions(
        actions,
        worlds,
        current_spread=current_spread,
        root_score=lambda action: action.score,
        reply_scores=replies,
        tie_key=lambda action: tuple(sorted(
            (p.row, p.col, p.letter, p.is_blank) for p in action.placements
        )),
    )
    return OneReplyAnalysis(
        ranking=ranking,
        hidden_world_count=len(worlds),
        legal_root_count=len(actions),
        world_reply_expansions=expansions,
        elapsed_seconds=time.monotonic() - started,
    )


def rack_world_probabilities(
    unseen: Mapping[str, int], rack_size: int,
) -> tuple[tuple[tuple[str, ...], float], ...]:
    """Enumerate the multiset-hypergeometric rack marginal exactly."""
    counts = tuple(sorted((str(tile), int(count)) for tile, count in unseen.items() if count))
    if any(count < 0 for _, count in counts):
        raise ValueError("unseen counts must be nonnegative")
    total = sum(count for _, count in counts)
    if rack_size < 0 or rack_size > total:
        raise ValueError("rack size is outside unseen inventory")
    denominator = math.comb(total, rack_size)
    worlds: list[tuple[tuple[str, ...], float]] = []

    def visit(index: int, left: int, selected: list[str], numerator: int) -> None:
        if index == len(counts):
            if left == 0:
                worlds.append((tuple(selected), numerator / denominator))
            return
        tile, available = counts[index]
        remaining_capacity = sum(count for _, count in counts[index + 1:])
        low = max(0, left - remaining_capacity)
        high = min(available, left)
        for chosen in range(low, high + 1):
            selected.extend([tile] * chosen)
            visit(
                index + 1,
                left - chosen,
                selected,
                numerator * math.comb(available, chosen),
            )
            if chosen:
                del selected[-chosen:]

    visit(0, rack_size, [], 1)
    worlds.sort(key=lambda item: item[0])
    if not worlds or not math.isclose(
        math.fsum(probability for _, probability in worlds), 1.0,
        rel_tol=0.0, abs_tol=1e-12,
    ):
        raise AssertionError("rack-world probabilities failed normalization")
    return tuple(worlds)


def rank_one_reply_actions(
    actions: Sequence[Hashable],
    worlds: Sequence[tuple[Sequence[str], float]],
    *,
    current_spread: float,
    root_score: Callable[[Hashable], float],
    reply_scores: Callable[[Hashable, Sequence[str]], Iterable[float]],
    tie_key: Callable[[Hashable], object] = repr,
) -> tuple[RootReplyValue, ...]:
    """Rank common root actions by exact expected immediate-reply spread."""
    if not actions or not worlds or not math.isfinite(current_spread):
        raise ValueError("actions/worlds must be nonempty and spread finite")
    probabilities = [float(probability) for _, probability in worlds]
    if any(not math.isfinite(p) or p < 0.0 for p in probabilities):
        raise ValueError("world probabilities must be finite and nonnegative")
    if not math.isclose(math.fsum(probabilities), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("world probabilities must sum to one")
    values = []
    for action in actions:
        score = float(root_score(action))
        if not math.isfinite(score):
            raise ValueError("root score must be finite")
        expected_reply = 0.0
        for (rack, probability) in worlds:
            scores = tuple(float(value) for value in reply_scores(action, rack))
            if any(not math.isfinite(value) for value in scores):
                raise ValueError("reply scores must be finite")
            expected_reply += probability * max(scores, default=0.0)
        values.append(RootReplyValue(
            action=action,
            expected_spread=current_spread + score - expected_reply,
            expected_reply_score=expected_reply,
        ))
    return tuple(sorted(values, key=lambda item: (-item.expected_spread, tie_key(item.action)))
                 )
