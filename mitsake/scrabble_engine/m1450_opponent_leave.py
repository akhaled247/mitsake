"""Runtime accelerator for the opt-in M1450 opponent-leave rollout utility.

The champion Rust path remains the default.  When an experiment explicitly
requests the Python ``legacy_minus_opponent_leave`` utility, this module
replaces the slow pure-Python root-generation/ranking pieces with the existing
native equivalents while leaving the candidate support and trial sampling
semantics unchanged.  It never installs itself at import time.
"""
from __future__ import annotations

from . import agents as _agents
from .native_bridge import native_list_plays, native_topk_static_equity

_INSTALLED = False
_ORIGINAL_RANK = _agents._rank_search_candidates
_ORIGINAL_GENERATE = _agents.generate_plays


def install_fast_opponent_leave() -> None:
    """Enable native root generation/ranking for explicit M1450 candidates."""
    global _INSTALLED
    if _INSTALLED:
        return

    original_rank = _ORIGINAL_RANK

    def fast_generate_plays(board, rack, lexicon):
        return native_list_plays(board, rack, lexicon)

    def fast_rank_search_candidates(plays, view, *, candidates, candidate_pool):
        if candidate_pool == "equity":
            return [
                move
                for _, move in native_topk_static_equity(
                    view.board, view.rack, view.lexicon, k=candidates
                )
            ]
        return original_rank(
            plays, view, candidates=candidates, candidate_pool=candidate_pool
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
