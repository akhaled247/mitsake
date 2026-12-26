"""M1462 opt-in canonical unseen-tile ordering for public-state invariance.

Mirrors M1461's integrity fix without changing defaults: when explicitly
installed by a research runner, wraps the native/Python search boundaries so
equivalent PublicViews with different Counter insertion order select the same
action for the same seed and configuration.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import replace

from . import agents as _agents
from . import native_bridge as _native_bridge

_INSTALLED = False
_ORIGINAL_NATIVE_SEARCH = _native_bridge.native_search_choose
_ORIGINAL_NATIVE_SEARCH_DEPTH2 = _native_bridge.native_search_choose_depth2
_ORIGINAL_SAMPLE_TILES = _agents._sample_tiles


def _canonical_view(view):
    ordered = Counter({key: value for key, value in sorted(view.unseen.items())})
    if list(view.unseen.items()) == list(ordered.items()):
        return view
    return replace(view, unseen=ordered)


def _canonical_sample_tiles(unseen, size, rng):
    ordered = Counter({key: value for key, value in sorted(unseen.items())})
    if list(unseen.items()) == list(ordered.items()):
        return _ORIGINAL_SAMPLE_TILES(unseen, size, rng)
    return _ORIGINAL_SAMPLE_TILES(ordered, size, rng)


def install_canonical_unseen() -> None:
    global _INSTALLED
    if _INSTALLED:
        return

    original_depth1 = _ORIGINAL_NATIVE_SEARCH
    original_depth2 = _ORIGINAL_NATIVE_SEARCH_DEPTH2

    def canonical_search_depth1(view, *args, **kwargs):
        return original_depth1(_canonical_view(view), *args, **kwargs)

    def canonical_search_depth2(view, *args, **kwargs):
        return original_depth2(_canonical_view(view), *args, **kwargs)

    _native_bridge.native_search_choose = canonical_search_depth1
    _native_bridge.native_search_choose_depth2 = canonical_search_depth2
    _agents._sample_tiles = _canonical_sample_tiles
    _INSTALLED = True


def restore_original_unseen() -> None:
    global _INSTALLED
    if not _INSTALLED:
        return
    _native_bridge.native_search_choose = _ORIGINAL_NATIVE_SEARCH
    _native_bridge.native_search_choose_depth2 = _ORIGINAL_NATIVE_SEARCH_DEPTH2
    _agents._sample_tiles = _ORIGINAL_SAMPLE_TILES
    _INSTALLED = False
