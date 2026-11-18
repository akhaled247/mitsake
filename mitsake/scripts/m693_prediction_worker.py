"""Resident M693 predictor. Reads public JSONL jobs and never opens Game or labels."""
from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m680_composition_belief import exact_composition_from_public_transition  # noqa: E402
from scrabble_engine.m692_public_data import assert_public_row, deserialize_move, deserialize_view  # noqa: E402
from scrabble_engine.opponent_belief import update_rack_posterior  # noqa: E402

TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")


def predict(row: dict, arm: str, lexicon) -> dict:
    assert_public_row(row)
    previous = deserialize_view(row["previous_view"], lexicon)
    current = deserialize_view(row["current_view"], lexicon)
    move = deserialize_move(row["previous_move"])
    started = time.perf_counter()
    if arm == "exact":
        result = exact_composition_from_public_transition(
            previous, move, current, temperature=6.0, max_worlds=250_000,
        )
        vector = result.composition
        elapsed_ms = result.elapsed_seconds * 1000.0
        diagnostics = {"candidate_racks": result.candidate_racks,
                       "supported_racks": result.supported_racks}
    elif arm == "particle":
        seed = int(row["source_seed"]) * 1009 + int(row["turn_index"])
        result = update_rack_posterior(
            previous, move, current, rng=random.Random(seed), particle_budget=64,
            temperature=6.0, leave_coefficient=1.0, normalized_softmax=True,
            batch_normalized_softmax=True, max_inference_seconds=0.500,
            inference_batch_size=64, deadline_aware_batch=True,
        )
        if not result.updated or not result.particles:
            raise RuntimeError(f"particle posterior incomplete: {result.fallback_reason}")
        mass = sum(float(weight) for _, weight in result.particles)
        size = current.opponent_rack_size
        if mass <= 0 or size <= 0:
            raise RuntimeError("particle posterior has invalid mass or rack size")
        sums = {token: 0.0 for token in TILE_TYPES}
        for rack, weight in result.particles:
            for token, count in Counter(rack).items():
                sums[token] += float(weight) * count / size
        vector = tuple(sums[token] / mass for token in TILE_TYPES)
        elapsed_ms = float(result.sampling_seconds) * 1000.0
        diagnostics = {"particle_count": int(result.particle_count),
                       "effective_sample_size": float(result.effective_sample_size)}
    else:
        raise ValueError("M693 arm must be exact or particle")
    vector = [float(value) for value in vector]
    if len(vector) != 27 or any(not 0 <= p <= 1 for p in vector):
        raise AssertionError("invalid 27-type composition")
    if abs(sum(vector) - 1.0) > 1e-12:
        raise AssertionError("prediction is not normalized")
    return {"probabilities": vector, "elapsed_ms": elapsed_ms,
            "worker_wall_ms": (time.perf_counter() - started) * 1000.0,
            "diagnostics": diagnostics}


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"exact", "particle"}:
        raise SystemExit("usage: python m693_prediction_worker.py exact|particle")
    arm = sys.argv[1]
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    print(json.dumps({"type": "READY", "arm": arm}), flush=True)
    for line in sys.stdin:
        try:
            request = json.loads(line)
            if set(request) != {"request_id", "row"}:
                raise ValueError("request envelope schema mismatch")
            request_id = request["request_id"]
            result = predict(request["row"], arm, lexicon)
            reply = {"type": "RESULT", "request_id": request_id,
                     "state_id": f"{request['row']['source_seed']}:{request['row']['turn_index']}:{request['row']['observer_seat']}",
                     "arm": arm, **result, "hidden_labels_read": False}
        except Exception as exc:  # protocol reports failure without leaking row data
            reply = {"type": "ERROR", "request_id": request.get("request_id") if "request" in locals() else None,
                     "arm": arm, "error_type": type(exc).__name__}
        print(json.dumps(reply, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
