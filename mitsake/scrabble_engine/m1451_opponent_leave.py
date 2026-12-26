"""Runtime accelerator for the opt-in M1451 opponent-leave rollout utility.

The champion Rust path remains the default.  When an experiment explicitly
requests the Python ``legacy_minus_opponent_leave`` utility, this module
accelerates root candidate ranking with the existing native
``rank_search_candidates`` implementation (the same comparator used by the
native control path) and avoids materializing every legal move in Python.  It
never installs itself at import time and never alters a native legacy agent.
"""
from __future__ import annotations

from . import agents as _agents
from .native_bridge import native_max_play_score, native_rank_search_candidates

_INSTALLED = False
_ORIGINAL_RANK = _agents._rank_search_candidates
_ORIGINAL_GENERATE = _agents.generate_plays


class _CountedLegalPlays:
    """List-like count sentinel used only when the patched ranker ignores plays."""

    __slots__ = ("count",)

    def __init__(self, count: int) -> None:
        self.count = int(count)

    def __bool__(self) -> bool:
        return self.count > 0

    def __len__(self) -> int:
        return self.count


def install_fast_opponent_leave() -> None:
    """Enable native exact candidate ranking for explicit M1451 candidates."""
    global _INSTALLED
    if _INSTALLED:
        return

    def fast_generate_plays(board, rack, lexicon):
        summary = native_max_play_score(board, rack, lexicon)
        return _CountedLegalPlays(summary.count)

    def fast_rank_search_candidates(plays, view, *, candidates, candidate_pool):
        return native_rank_search_candidates(
            view, candidates=candidates, candidate_pool=candidate_pool
        )

    _agents.generate_plays = fast_generate_plays
    _agents._rank_search_candidates = fast_rank_search_candidates
    _INSTALLED = True


def restore_original_opponent_leave() -> None:
    """Restore module globals (used by tests; panel processes are one-shot)."""
    global _INSTALLED
    if not _INSTALLED:
        return
    _agents.generate_plays = _ORIGINAL_GENERATE
    _agents._rank_search_candidates = _ORIGINAL_RANK
    _INSTALLED = False
