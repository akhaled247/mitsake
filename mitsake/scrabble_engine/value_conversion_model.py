"""VALUE-102 frozen post-reply conversion-probability model (default-off)."""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from .evaluate import leave_value
from .tiles import LETTER_VALUES

MODEL_PATH = Path(__file__).with_name("value102_conversion_weights.json")
CLASSES = ("loss", "tie", "win")
BASE_FEATURE_NAMES = (
    "margin",
    "sqrt_tiles_unseen",
    "margin_sqrt_tiles_unseen",
)
CANDIDATE_FEATURE_NAMES = BASE_FEATURE_NAMES + (
    "leave_value",
    "max_play_score",
    "board_tiles",
    "blank_count",
    "s_count",
    "vowels",
    "duplicates",
    "last_reply_score",
    "last_own_score",
    "rack_points",
)

_CACHED_WEIGHTS: dict | None = None


def _rack_tokens(rack) -> list[str]:
    return ["?" if tile.is_blank else str(tile.letter).upper() for tile in rack]


def post_reply_features(view, history) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Return (candidate_features, baseline_features) for a public post-reply state.

    ``view`` is the acting seat's public view at the start of its turn (after
    the opponent's reply). Only public board/scores/history and the acting
    seat's own rack are read.
    """
    from .native_bridge import native_max_play_score

    actor = int(view.player)
    opponent = 1 - actor
    margin = float(int(view.scores[actor]) - int(view.scores[opponent]))
    tiles_unseen = max(1, int(view.bag_count) + int(view.opponent_rack_size))
    sqrt_tiles = math.sqrt(float(tiles_unseen))
    base = (
        margin / 50.0,
        sqrt_tiles / 10.0,
        (margin / 50.0) * (sqrt_tiles / 10.0),
    )
    tokens = _rack_tokens(view.rack)
    counts = Counter(tokens)
    rack_leave = float(leave_value(tokens, lexicon_name=view.lexicon.name))
    max_play = float(native_max_play_score(view.board, view.rack, view.lexicon).max_score)
    board_tiles = float(view.board.tile_count())
    blanks = float(counts.get("?", 0))
    s_count = float(counts.get("S", 0))
    vowels = float(sum(1 for token in tokens if token in "AEIOU"))
    duplicates = float(
        sum(
            max(0, count - 1)
            for token, count in counts.items()
            if token not in "SE?"
        )
    )
    rack_points = float(
        sum(LETTER_VALUES.get(token, 0) for token in tokens if token != "?")
    )
    last_reply = 0.0
    last_own = 0.0
    if history:
        last = history[-1]
        if int(last.get("player", -1)) == actor and len(history) >= 2:
            last_own = float(last.get("score", 0))
            last_reply = float(history[-2].get("score", 0))
        else:
            last_reply = float(last.get("score", 0))
            if len(history) >= 2:
                last_own = float(history[-2].get("score", 0))
    candidate = base + (
        rack_leave / 20.0,
        max_play / 50.0,
        board_tiles / 100.0,
        blanks,
        s_count,
        vowels / 7.0,
        duplicates / 2.0,
        last_reply / 50.0,
        last_own / 50.0,
        rack_points / 50.0,
    )
    return candidate, base


def softmax_probs(weights, features) -> np.ndarray:
    """3-class probabilities in CLASSES order; weights shape (3, n+1) has bias col 0."""
    w = np.asarray(weights, dtype=np.float64)
    x = np.asarray(features, dtype=np.float64)
    if w.ndim != 2 or w.shape[0] != 3 or w.shape[1] != x.shape[0] + 1:
        raise ValueError("weights/feature shape mismatch")
    logits = w @ np.concatenate(([1.0], x))
    logits = logits - float(np.max(logits))
    exp = np.exp(logits)
    return exp / float(np.sum(exp))


def mp_probability(probs) -> float:
    p = np.asarray(probs, dtype=np.float64)
    return float(p[2] + 0.5 * p[1])


def load_weights(path: Path | str | None = None) -> dict:
    global _CACHED_WEIGHTS
    resolved = Path(path) if path is not None else MODEL_PATH
    if path is None and _CACHED_WEIGHTS is not None:
        return _CACHED_WEIGHTS
    data = json.loads(resolved.read_text(encoding="utf-8"))
    if data.get("classes") != list(CLASSES):
        raise ValueError("unexpected VALUE-102 class order")
    if data.get("feature_names") != list(CANDIDATE_FEATURE_NAMES):
        raise ValueError("unexpected VALUE-102 candidate features")
    if data.get("base_feature_names") != list(BASE_FEATURE_NAMES):
        raise ValueError("unexpected VALUE-102 baseline features")
    data["candidate_weights"] = np.asarray(data["candidate_weights"], dtype=np.float64)
    data["baseline_weights"] = np.asarray(data["baseline_weights"], dtype=np.float64)
    if path is None:
        _CACHED_WEIGHTS = data
    return data


def predict_mp(weights, features) -> float:
    return mp_probability(softmax_probs(weights, features))
