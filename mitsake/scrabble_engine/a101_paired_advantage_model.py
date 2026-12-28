"""Frozen A101 paired-continuation action-advantage linear model (default-off).

Trained only on fresh synthetic public roots/pairs/deals with ridge alpha=10.0;
weights frozen in A101_MODEL_FREEZE_2026-12-28.json before holdout.
"""
from __future__ import annotations

from collections import Counter

from .evaluate import exposure_penalty, leave_value, remaining_letters
from .tiles import LETTER_VALUES

FEATURE_NAMES = (
    "score",
    "leave_value",
    "placements",
    "bingo",
    "exposure",
    "blank_kept",
    "s_kept",
    "vowels",
    "leave_points",
    "duplicates",
    "main_word_len",
    "words_count",
)
WEIGHTS = (
    21.541096683986808,
    15.642554671772801,
    5.82375539527736,
    13.166840433561335,
    22.155425399245008,
    15.24004008956108,
    26.234280804497004,
    -1.842477605574808,
    -5.3282201232393716,
    -1.8991244082667131,
    13.900777866844201,
    -10.896891836214026,
)
RIDGE_ALPHA = 10.0


def move_features(view, move) -> tuple[float, ...]:
    """Actor-local public/own-rack choice-time features for one legal play."""
    if move.kind != "play":
        return tuple(0.0 for _ in FEATURE_NAMES)
    tokens = remaining_letters(view.rack, move.placements)
    leave_val = leave_value(tokens, lexicon_name=view.lexicon.name)
    points = float(sum(LETTER_VALUES.get(token, 0) for token in tokens if token != "?"))
    counts = Counter(tokens)
    vowels = sum(1 for token in tokens if token in "AEIOU")
    duplicates = sum(
        max(0, count - 1) for token, count in counts.items() if token not in "SE?"
    )
    placements = len(move.placements)
    words_count = len(move.words) if move.words else 1
    main_len = len(move.main_word) if move.main_word else placements
    return (
        move.score / 50.0,
        leave_val / 20.0,
        placements / 7.0,
        1.0 if (move.score >= 50 or placements == 7) else 0.0,
        exposure_penalty(view.board, move.placements) / 10.0,
        1.0 if "?" in tokens else 0.0,
        float(counts.get("S", 0)),
        vowels / 7.0,
        points / 30.0,
        duplicates / 2.0,
        main_len / 7.0,
        words_count / 3.0,
    )


def score_features(features) -> float:
    return float(sum(weight * float(value) for weight, value in zip(WEIGHTS, features)))


def score_move(view, move) -> float:
    return score_features(move_features(view, move))
