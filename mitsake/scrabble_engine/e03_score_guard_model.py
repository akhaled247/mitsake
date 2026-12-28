"""Frozen E03 conditional score-sacrifice guard model (default-off).

Fit on fresh local synthetic 3-ply prefixes seeds 996000001-996000808
(370 guard disagreements); local holdout seeds 997000001-997000306
(149 disagreements) selected fixed probability threshold 0.35. This module
contains only frozen public-feature coefficients and no game state.
"""
from __future__ import annotations

import math

FEATURE_NAMES = (
    "score_gap",
    "leave_delta",
    "base_mean_gap",
    "turnover_delta",
    "bingo_ch",
    "bag_frac",
    "margin_frac",
    "opp_frac",
    "exposure_delta",
    "leave_len_delta",
    "vowel_balance_ch",
    "blank_kept_ch",
)
FEATURE_MEAN = (
    8.297297297297296,
    2.2243996298796422,
    14.254129359609372,
    -0.7135135135135136,
    0.15675675675675677,
    0.9609729729729735,
    -0.305108108108108,
    1.0,
    -0.032432432432432434,
    0.7135135135135136,
    -0.003198198198198195,
    0.062162162162162166,
)
FEATURE_STD = (
    8.538829797871587,
    6.473182613833056,
    10.60210138499973,
    1.3612716952158241,
    0.36357128044973636,
    0.03402193060413103,
    0.39001332505190434,
    1.0,
    0.7633687975744722,
    1.3612716952158241,
    0.19899781880373849,
    0.2414498452215018,
)
WEIGHTS_STANDARDIZED = (
    -2.113474715065182,
    1.8460544269607677,
    0.45500077282978013,
    -0.26433850737963577,
    0.16894671756666302,
    -0.05528612954423617,
    0.07508806774951815,
    0.0,
    -0.15592020577524698,
    0.26433850737963577,
    0.011256474532742498,
    -0.40394087636567544,
)
BIAS_STANDARDIZED = -1.8883513036870518
THRESHOLD = 0.35


def predict_positive(features) -> tuple[float, bool]:
    z = BIAS_STANDARDIZED
    for value, name, mean, std, weight in zip(
        features, FEATURE_NAMES, FEATURE_MEAN, FEATURE_STD, WEIGHTS_STANDARDIZED
    ):
        if not math.isfinite(float(value)):
            raise ValueError(f"non-finite guard feature {name}")
        z += ((float(value) - mean) / std) * weight
    probability = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
    return probability, probability >= THRESHOLD
