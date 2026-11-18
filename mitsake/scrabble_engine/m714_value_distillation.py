"""Pure feature and ridge-regression helpers for the M714 diagnostic."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .board import PREMIUMS
from .evaluate import equity, leave_value, remaining_letters


FEATURE_NAMES = (
    "equity", "score", "tiles_played", "bingo", "leave_length", "leave_vowels",
    "leave_consonants", "leave_blanks", "leave_high_tiles", "leave_duplicate_excess",
    "leave_value", "bag_count", "board_tile_count", "score_difference", "legal_count",
    "premiums_tl_occupied", "premiums_dl_occupied", "premiums_tw_occupied", "premiums_dw_occupied",
    "quadrant_0", "quadrant_1", "quadrant_2", "quadrant_3", "horizontal", "span",
    "centroid_row", "centroid_col", "new_dl", "new_tl", "new_dw", "new_tw",
    "new_cross_edges", "exposed_premium_squares",
)


def _leave_features(rack, placements, lexicon_name: str) -> tuple[float, ...]:
    leave = remaining_letters(rack, placements)
    counts = Counter(leave)
    vowels = sum(counts[t] for t in "AEIOU")
    consonants = sum(counts[t] for t in "BCDFGHJKLMNPQRSTVWXYZ")
    return (
        float(len(leave)), float(vowels), float(consonants), float(counts["?"]),
        float(sum(counts[t] for t in "JQXZ")),
        float(sum(max(0, n - 1) for n in counts.values())),
        float(leave_value(leave, lexicon_name=lexicon_name)),
    )


def action_features(view, move, legal_count: int) -> tuple[float, ...]:
    """Compute the frozen 33 public root-action features in FEATURE_NAMES order."""
    placements = tuple(move.placements)
    if not placements:
        raise ValueError("M714 features require a tile placement")
    equity_value = float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name))
    leave = _leave_features(view.rack, placements, view.lexicon.name)
    board_tiles = [(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None]
    quadrants = [0.0] * 4
    for r, c in board_tiles:
        quadrants[(r >= 7) * 2 + (c >= 7)] += 1.0
    occupied_premiums = {name: 0.0 for name in ("TL", "DL", "TW", "DW")}
    for r, c in board_tiles:
        premium = PREMIUMS[r][c]
        if premium:
            occupied_premiums[premium] += 1.0
    rows = [p.row for p in placements]
    cols = [p.col for p in placements]
    horizontal = len(set(rows)) == 1
    span = (max(cols) - min(cols) + 1) if horizontal else (max(rows) - min(rows) + 1)
    occupied_before = {(r, c) for r, c in board_tiles}
    new_squares = {(p.row, p.col) for p in placements}
    cross_edges = 0
    exposed = set()
    for r, c in new_squares:
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, c + dc
            if not (0 <= rr < 15 and 0 <= cc < 15):
                continue
            if (rr, cc) in occupied_before:
                cross_edges += 1
            elif (rr, cc) not in new_squares and PREMIUMS[rr][cc]:
                exposed.add((rr, cc))
    new_premium = Counter(PREMIUMS[r][c] for r, c in new_squares)
    return (
        equity_value, float(move.score), float(len(placements)), float(len(placements) == 7),
        *leave, float(view.bag_count), float(len(board_tiles)), float(view.scores[view.player] - view.scores[1-view.player]),
        float(legal_count), occupied_premiums["TL"], occupied_premiums["DL"],
        occupied_premiums["TW"], occupied_premiums["DW"], *quadrants,
        float(horizontal), float(span), math.fsum(rows) / len(rows), math.fsum(cols) / len(cols),
        float(new_premium["DL"]), float(new_premium["TL"]), float(new_premium["DW"]),
        float(new_premium["TW"]), float(cross_edges), float(len(exposed)),
    )


@dataclass(frozen=True)
class RidgeValueModel:
    mean: tuple[float, ...]
    scale: tuple[float, ...]
    weights: tuple[float, ...]
    intercept: float
    alpha: float

    def predict(self, features) -> float:
        x = np.asarray(features, dtype=np.float64)
        mean = np.asarray(self.mean)
        scale = np.asarray(self.scale)
        weights = np.asarray(self.weights)
        if x.shape != mean.shape or not np.isfinite(x).all():
            raise ValueError("M714 feature vector has invalid shape or values")
        return float(self.intercept + np.dot((x - mean) / scale, weights))

    def to_dict(self) -> dict:
        return {"feature_names": list(FEATURE_NAMES), "mean": list(self.mean),
                "scale": list(self.scale), "weights": list(self.weights),
                "intercept": self.intercept, "alpha": self.alpha}


def fit_ridge(features, targets, *, alpha: float = 10.0) -> RidgeValueModel:
    x = np.asarray(features, dtype=np.float64)
    y = np.asarray(targets, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != len(FEATURE_NAMES) or y.shape != (x.shape[0],):
        raise ValueError("M714 training matrix/target shape mismatch")
    if x.shape[0] < 2 or not np.isfinite(x).all() or not np.isfinite(y).all() or alpha != 10.0:
        raise ValueError("M714 requires finite training data and frozen alpha=10")
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-12] = 1.0
    z = (x - mean) / scale
    y_mean = float(y.mean())
    weights = np.linalg.solve(z.T @ z + alpha * np.eye(z.shape[1]), z.T @ (y - y_mean))
    return RidgeValueModel(tuple(map(float, mean)), tuple(map(float, scale)),
                           tuple(map(float, weights)), y_mean, alpha)
