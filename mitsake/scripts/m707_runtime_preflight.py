"""M707 Tier2 local feasibility gate for score-weighted rack likelihoods."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m707_model import phase_temperature_mixture, profile_map_weights
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.repo_layout import AI_VAULT_ROOT


SEEDS = tuple(range(7070301, 7070321))
MODEL_PATH = AI_VAULT_ROOT / "experiments" / "M-704_selected_model_freeze.json"
OUTPUT = AI_VAULT_ROOT / "experiments" / "M-707_runtime_preflight_retry1.json"


def source_state(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed)
    previous_view = game.public_view()
    own_move = GreedyAgent().choose(previous_view)
    game.apply(own_move)
    opponent_move = GreedyAgent().choose(game.public_view())
    game.apply(opponent_move)
    game.assert_tile_invariant()
    return previous_view, own_move, game.public_view(previous_view.player)


def call(state, *, proposal_seed: int, temperature: float, mixture=None):
    previous_view, previous_move, current_view = state
    started = time.perf_counter()
    posterior = update_rack_posterior(
        previous_view,
        previous_move,
        current_view,
        rng=random.Random(proposal_seed),
        particle_budget=64,
        temperature=temperature,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        inference_batch_size=64,
        max_inference_seconds=0.500,
        leave_coefficient=1.0,
        temperature_mixture=mixture,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if posterior.updated:
        if abs(sum(weight for _, weight in posterior.particles) - 1.0) > 1e-10:
            raise AssertionError("posterior weights failed normalization")
        for rack, _ in posterior.particles:
            for tile in set(rack):
                if rack.count(tile) > current_view.unseen[tile]:
                    raise AssertionError("posterior violates public unseen counts")
    return {
        "elapsed_ms": elapsed_ms,
        "updated": posterior.updated,
        "fallback_reason": posterior.fallback_reason,
        "particle_count": posterior.particle_count,
        "ess": posterior.effective_sample_size,
        "within_500ms": posterior.updated and elapsed_ms <= 500.0,
    }


def main():
    model_bytes = MODEL_PATH.read_bytes()
    models = json.loads(model_bytes)
    if models.get("model_freeze_sha256") != "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177":
        raise RuntimeError("M704 selected model freeze identity mismatch")
    profile_weights = {
        profile: profile_map_weights(models, profile)
        for profile in ("macondo-hasty", "macondo-simming")
    }
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for index, seed in enumerate(SEEDS):
        profile = "macondo-hasty" if index % 2 == 0 else "macondo-simming"
        weights = profile_weights[profile]
        map_row = max(weights, key=lambda item: item["weight"])
        state = source_state(seed, lexicon)
        bag_before = state[2].bag_count
        phase = "high_bag" if bag_before >= 10 else "low_bag"
        mixture = phase_temperature_mixture(weights, phase)
        map_temperature = float(map_row["high"] if phase == "high_bag" else map_row["low"])
        for arm, temp, mix in (
            ("map", map_temperature, None),
            ("mixture", map_temperature, mixture),
        ):
            result = call(state, proposal_seed=seed * 1009 + 17, temperature=temp, mixture=mix)
            rows.append({
                "seed": seed,
                "profile": profile,
                "phase": phase,
                "arm": arm,
                **result,
            })
    mixture_rows = [row for row in rows if row["arm"] == "mixture"]
    per_profile = {}
    for profile in ("macondo-hasty", "macondo-simming"):
        group = [row for row in mixture_rows if row["profile"] == profile]
        per_profile[profile] = {
            "calls": len(group),
            "within_cap_fraction": sum(row["within_500ms"] for row in group) / len(group),
            "fallback_fraction": sum(not row["updated"] for row in group) / len(group),
            "median_elapsed_ms": sorted(row["elapsed_ms"] for row in group)[len(group) // 2],
        }
    result = {
        "experiment_id": "M707",
        "stage": "Tier2 local runtime feasibility",
        "m704_model_freeze_sha256": "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177",
        "m704_model_file_sha256": hashlib.sha256(model_bytes).hexdigest(),
        "seeds": list(SEEDS),
        "row_count": len(rows),
        "per_profile_mixture": per_profile,
        "rows": rows,
        "tier2_pass": all(
            item["within_cap_fraction"] >= 0.75 and item["fallback_fraction"] <= 0.25
            for item in per_profile.values()
        ),
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    print(f"artifact={OUTPUT}")


if __name__ == "__main__":
    main()
