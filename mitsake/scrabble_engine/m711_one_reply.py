"""M711 exact one-reply ranker using native max-score rack batches."""
from __future__ import annotations

import math
import time

from .m709_one_reply import (
    M709ResourceLimit,
    OneReplyAnalysis,
    RootReplyValue,
    rack_world_probabilities,
)


def analyze_public_view_one_reply_batched(
    view, *, max_seconds: float = 20.0, max_expansions: int = 100_000,
) -> OneReplyAnalysis:
    from .native_bridge import native_list_plays, native_max_play_score_batch
    from .tiles import Tile

    if not math.isfinite(max_seconds) or max_seconds <= 0 or max_expansions <= 0:
        raise ValueError("M711 resource limits must be positive")
    started = time.monotonic()
    if view.bag_count not in (1, 2, 3):
        raise ValueError("M711 is defined only for bag sizes 1-3")
    worlds = rack_world_probabilities(view.unseen, view.opponent_rack_size)
    actions = native_list_plays(view.board, list(view.rack), view.lexicon)
    if len(actions) < 2:
        raise ValueError("M711 requires at least two legal root plays")
    racks = [
        [Tile("?", True) if token == "?" else Tile(token) for token in rack]
        for rack, _ in worlds
    ]
    values = []
    expansions = 0
    current_spread = view.scores[view.player] - view.scores[1 - view.player]
    for action in actions:
        if time.monotonic() - started >= max_seconds:
            raise M709ResourceLimit(
                "M711 per-root time cap exceeded",
                elapsed=time.monotonic() - started,
                expansions=expansions,
            )
        after = view.board.copy()
        for placement in action.placements:
            after.place(
                placement.row,
                placement.col,
                Tile(placement.letter, placement.is_blank),
            )
        reply_summaries = native_max_play_score_batch(after, racks, view.lexicon)
        if len(reply_summaries) != len(worlds):
            raise RuntimeError("M711 native max-reply batch length mismatch")
        expansions += sum(summary.count for summary in reply_summaries)
        if expansions > max_expansions:
            raise M709ResourceLimit(
                "M711 per-root expansion cap exceeded",
                elapsed=time.monotonic() - started,
                expansions=expansions,
            )
        expected_reply = math.fsum(
            probability * summary.max_score
            for (_, probability), summary in zip(worlds, reply_summaries)
        )
        values.append(RootReplyValue(
            action=action,
            expected_spread=current_spread + action.score - expected_reply,
            expected_reply_score=expected_reply,
        ))
    values.sort(key=lambda item: (
        -item.expected_spread,
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in item.action.placements)),
    ))
    return OneReplyAnalysis(
        ranking=tuple(values),
        hidden_world_count=len(worlds),
        legal_root_count=len(actions),
        world_reply_expansions=expansions,
        elapsed_seconds=time.monotonic() - started,
    )
