"""Frozen-model transfer scoring and pre-call result schema for M721."""
from __future__ import annotations

import json
import math
from typing import Sequence


def make_result_shell(
    root: dict,
    candidate_keys: Sequence,
    treatment_predictions: Sequence[float],
    ridge_predictions: Sequence[float],
    equity_scores: Sequence[float],
) -> dict:
    """Build and JSON-validate every root output field before reference calls."""
    required_root = ("source_seed", "turn_index", "player", "search_seat", "opponent_profile")
    missing_root = [name for name in required_root if name not in root]
    if missing_root:
        raise ValueError(f"M721 result shell missing root metadata: {missing_root}")
    if not (len(candidate_keys) == len(treatment_predictions) == len(ridge_predictions)
            == len(equity_scores) == 12):
        raise ValueError("M721 output shell requires exactly 12 actions per arm")
    signals = [*map(float, treatment_predictions), *map(float, ridge_predictions),
               *map(float, equity_scores)]
    if any(not math.isfinite(x) for x in signals):
        raise ValueError("M721 output shell requires finite predictions and equity")
    indices = {
        "pairwise_choice": max(range(12), key=lambda i: (treatment_predictions[i], -i)),
        "ridge_choice": max(range(12), key=lambda i: (ridge_predictions[i], -i)),
        "equity_choice": max(range(12), key=lambda i: (equity_scores[i], -i)),
    }
    shell = {
        "source_seed": int(root["source_seed"]), "turn_index": int(root["turn_index"]),
        "player": int(root["player"]), "search_seat": int(root["search_seat"]),
        "opponent_profile": str(root["opponent_profile"]),
        "generator_profile": "searchagent", "candidate_count": 12,
        "candidate_keys": candidate_keys,
        "pairwise_predictions": list(map(float, treatment_predictions)),
        "ridge_predictions": list(map(float, ridge_predictions)),
        "equity_scores": list(map(float, equity_scores)),
        **indices,
        "reference_candidate_means": [], "world_ids": [], "evaluator_ids": [],
        "world_digests": [], "calls": 0, "per_action_counts": [],
    }
    # This catches missing, non-JSON, or nonfinite fields before native values.
    encoded = json.dumps(shell, sort_keys=True, separators=(",", ":"), allow_nan=False)
    decoded = json.loads(encoded)
    validate_result_shell(decoded)
    return decoded


def validate_result_shell(row: dict) -> None:
    required = {
        "source_seed", "turn_index", "player", "search_seat", "opponent_profile",
        "generator_profile", "candidate_count", "candidate_keys",
        "pairwise_predictions", "ridge_predictions", "equity_scores",
        "pairwise_choice", "ridge_choice", "equity_choice",
        "reference_candidate_means", "world_ids", "evaluator_ids", "world_digests",
        "calls", "per_action_counts",
    }
    missing = required.difference(row)
    if missing:
        raise ValueError(f"M721 result shell missing fields: {sorted(missing)}")
    if row["candidate_count"] != 12 or len(row["candidate_keys"]) != 12:
        raise ValueError("M721 result shell action width mismatch")
    if len({json.dumps(key, sort_keys=True) for key in row["candidate_keys"]}) != 12:
        raise ValueError("M721 result shell candidate identities are not unique")
    for name in ("pairwise_predictions", "ridge_predictions", "equity_scores"):
        if len(row[name]) != 12 or any(not math.isfinite(float(x)) for x in row[name]):
            raise ValueError(f"M721 result shell {name} malformed")
    for name in ("pairwise_choice", "ridge_choice", "equity_choice"):
        if not 0 <= int(row[name]) < 12:
            raise ValueError(f"M721 result shell {name} outside support")
    json.dumps(row, allow_nan=False)
