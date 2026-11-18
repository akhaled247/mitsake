"""Predict one M692 public transition; this module never opens Game or labels."""
from __future__ import annotations

import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m680_composition_belief import exact_composition_from_public_transition  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_move, deserialize_view  # noqa: E402
from scrabble_engine.opponent_belief import update_rack_posterior  # noqa: E402

TILE_TYPES = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")


def _uniform(view) -> tuple[float, ...]:
    total = sum(view.unseen.values())
    if total <= 0:
        raise ValueError("M692 public unseen pool is empty")
    return tuple(float(view.unseen.get(token, 0)) / total for token in TILE_TYPES)


def main(path: Path, arm: str) -> None:
    row = json.loads(path.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(default_lexicon_path())
    previous = deserialize_view(row["previous_view"], lexicon)
    current = deserialize_view(row["current_view"], lexicon)
    move = deserialize_move(row["previous_move"])
    started = time.perf_counter()
    if arm == "exact":
        result = exact_composition_from_public_transition(
            previous, move, current, temperature=6.0, max_worlds=250_000,
        )
        vector = result.composition
        diagnostics = {
            "elapsed_ms": result.elapsed_seconds * 1000.0,
            "candidate_racks": result.candidate_racks,
            "supported_racks": result.supported_racks,
        }
    elif arm == "particle":
        proposal_seed = int(row["source_seed"]) * 1009 + int(row["turn_index"])
        result = update_rack_posterior(
            previous, move, current, rng=random.Random(proposal_seed),
            particle_budget=64, temperature=6.0, leave_coefficient=1.0,
            normalized_softmax=True, batch_normalized_softmax=True,
            max_inference_seconds=0.500, inference_batch_size=64,
            deadline_aware_batch=True,
        )
        if not result.updated or not result.particles:
            raise RuntimeError(f"particle posterior incomplete: {result.fallback_reason}")
        totals = {token: 0.0 for token in TILE_TYPES}
        total_weight = sum(float(weight) for _, weight in result.particles)
        rack_size = current.opponent_rack_size
        if total_weight <= 0 or rack_size <= 0:
            raise RuntimeError("particle posterior has invalid total mass or rack size")
        from collections import Counter
        for rack, weight in result.particles:
            for token, count in Counter(rack).items():
                totals[token] += float(weight) * count / rack_size
        vector = tuple(totals[token] / total_weight for token in TILE_TYPES)
        diagnostics = {
            "elapsed_ms": float(result.sampling_seconds) * 1000.0,
            "worker_wall_ms": (time.perf_counter() - started) * 1000.0,
            "particle_count": int(result.particle_count),
            "effective_sample_size": float(result.effective_sample_size),
        }
    else:
        raise ValueError("M692 prediction arm must be exact or particle")
    if len(vector) != 27 or any(not 0.0 <= float(value) <= 1.0 for value in vector):
        raise AssertionError("M692 predictor emitted an invalid 27-type composition")
    if abs(sum(vector) - 1.0) > 1e-12:
        raise AssertionError("M692 prediction vector is not normalized")
    print(json.dumps({
        "state_id": f"{row['source_seed']}:{row['turn_index']}:{row['observer_seat']}",
        "arm": arm, "probabilities": [float(value) for value in vector],
        "elapsed_ms": diagnostics["elapsed_ms"], "diagnostics": diagnostics,
        "hidden_labels_read": False,
    }, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python scripts/m692_prediction_worker.py <public-row.json> exact|particle")
    main(Path(sys.argv[1]), sys.argv[2])
