"""One-shot M708 local posterior-Tv and runtime feasibility experiment."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m707_model import phase_temperature_mixture, profile_map_weights
from scrabble_engine.m708_adaptive_mixture import adaptive_mixture_posterior
from scrabble_engine.native_bridge import native_softmax_action_probabilities_shared_superrack_multi_temperature
from scrabble_engine.opponent_belief import _sample_tokens
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.tiles import Tile


SEEDS = tuple(range(7080501, 7080521))
MODEL_PATH = AI_VAULT_ROOT / "experiments" / "M-704_selected_model_freeze.json"
OUTPUT = AI_VAULT_ROOT / "experiments" / "M-708_runtime_preflight_retry3.json"
FREEZE_SHA = "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177"


def make_state(seed: int, target_phase: str, lexicon):
    game = Game.new(lexicon, seed=seed)
    target_bag_ceiling = 60 if target_phase == "high_bag" else 9
    while len(game.bag) > target_bag_ceiling:
        move = GreedyAgent().choose(game.public_view())
        game.apply(move)
        if game.over:
            raise RuntimeError(f"game ended before low-bag fixture: seed={seed}")
    if target_phase == "high_bag" and len(game.bag) < 10:
        raise RuntimeError("high-bag source unexpectedly crossed threshold")
    previous_view = game.public_view()
    own_move = GreedyAgent().choose(previous_view)
    game.apply(own_move)
    if game.over:
        raise RuntimeError(f"game ended after own move: seed={seed}")
    opponent_move = GreedyAgent().choose(game.public_view())
    game.apply(opponent_move)
    if game.over:
        raise RuntimeError(f"game ended after observed move: seed={seed}")
    current_view = game.public_view(previous_view.player)
    phase = "high_bag" if current_view.bag_count >= 10 else "low_bag"
    if phase != target_phase:
        raise RuntimeError(f"phase mismatch seed={seed}: wanted {target_phase}, got {phase}")
    game.assert_tile_invariant()
    return previous_view, own_move, opponent_move, current_view


def candidate_rows(state, seed: int):
    previous_view, own_move, observed_move, current_view = state
    played = Counter("?" if p.is_blank else p.letter for p in observed_move.placements)
    old_own = Counter("?" if tile.is_blank else tile.letter for tile in previous_view.rack)
    used_own = Counter("?" if p.is_blank else p.letter for p in own_move.placements)
    remaining_own = old_own - used_own
    current_own = Counter("?" if tile.is_blank else tile.letter for tile in current_view.rack)
    own_draw = current_own - remaining_own
    after_own_draw = Counter(previous_view.unseen) - own_draw
    pool = after_own_draw - played
    if any(value < 0 for value in pool.values()):
        raise AssertionError("observed play is not physically supported")
    old_rack_size = previous_view.opponent_rack_size
    remaining_size = old_rack_size - sum(played.values())
    draw_count = min(sum(played.values()), max(0, previous_view.bag_count - sum(own_draw.values())))
    rng = random.Random(seed * 101 + 23)
    prior_racks = []
    current_racks = []
    for _ in range(64):
        additional = _sample_tokens(pool, remaining_size, rng)
        if additional is None:
            raise AssertionError("cannot draw legal old rack proposal")
        old_tokens = [token for token, count in sorted(played.items()) for _ in range(count)]
        old_tokens.extend(additional)
        old_counts = Counter(old_tokens)
        residual = after_own_draw - old_counts
        refill = _sample_tokens(residual, draw_count, rng)
        if refill is None:
            raise AssertionError("cannot draw legal refill proposal")
        postplay = old_counts - played
        postplay.update(refill)
        if sum(postplay.values()) != current_view.opponent_rack_size:
            raise AssertionError("proposal rack size mismatch")
        if any(postplay[tile] > current_view.unseen[tile] for tile in postplay):
            raise AssertionError("proposal violates public tile counts")
        prior_racks.append([Tile("?", True) if token == "?" else Tile(token) for token in old_tokens])
        current_racks.append(tuple(sorted(postplay.elements())))
    return prior_racks, current_racks


def main():
    model_bytes = MODEL_PATH.read_bytes()
    models = json.loads(model_bytes)
    if models.get("model_freeze_sha256") != FREEZE_SHA:
        raise RuntimeError("M704 selected model freeze identity mismatch")
    profile_weights = {
        profile: profile_map_weights(models, profile)
        for profile in ("macondo-hasty", "macondo-simming")
    }
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for index, seed in enumerate(SEEDS):
        target_phase = "high_bag" if index < 10 else "low_bag"
        profile = "macondo-hasty" if index % 2 == 0 else "macondo-simming"
        state = make_state(seed, target_phase, lexicon)
        mixture = phase_temperature_mixture(profile_weights[profile], target_phase)
        started = time.perf_counter()
        prior_racks, current_racks = candidate_rows(state, seed)
        prior = [1.0 / len(prior_racks)] * len(prior_racks)
        board = state[0].board.copy()
        for placement in state[1].placements:
            board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        observed = state[2]
        evaluated = {}
        def evaluate(temperature):
            values = native_softmax_action_probabilities_shared_superrack_multi_temperature(
                board, prior_racks, observed, lexicon, (temperature,)
            )
            probabilities = tuple(row[0][0] for row in values)
            evaluated[temperature] = probabilities
            return probabilities

        adaptive = adaptive_mixture_posterior(
            prior, mixture, evaluate, tv_tolerance=0.10, max_components=3
        )
        adaptive_elapsed_ms = (time.perf_counter() - started) * 1000.0
        full = native_softmax_action_probabilities_shared_superrack_multi_temperature(
            board, prior_racks, observed, lexicon, tuple(t for t, _ in mixture)
        )
        full_by_temp = {
            temperature: tuple(row[0][j] for row in full)
            for j, (temperature, _) in enumerate(mixture)
        }
        exact_unnormalized = [
            prior[i] * math.fsum(weight * full_by_temp[temperature][i]
                                 for temperature, weight in mixture)
            for i in range(len(prior))
        ]
        exact_total = math.fsum(exact_unnormalized)
        if exact_total <= 0.0:
            raise AssertionError("exact oracle has zero posterior evidence")
        exact_posterior = [value / exact_total for value in exact_unnormalized]
        exact_by_rack = Counter()
        adaptive_by_rack = Counter()
        for rack, weight in zip(current_racks, exact_posterior):
            exact_by_rack[rack] += weight
        for rack, weight in zip(current_racks, adaptive.posterior):
            adaptive_by_rack[rack] += weight
        actual_tv = 0.5 * math.fsum(
            abs(exact_by_rack[key] - adaptive_by_rack[key])
            for key in (exact_by_rack.keys() | adaptive_by_rack.keys())
        )
        if actual_tv > adaptive.tv_upper_bound + 1e-12:
            raise AssertionError("certified bound failed exact posterior oracle")
        rows.append({
            "seed": seed,
            "profile": profile,
            "phase": target_phase,
            "proposal_count": len(prior_racks),
            "components_total": len(mixture),
            "components_evaluated": adaptive.components_evaluated,
            "tv_upper_bound": adaptive.tv_upper_bound,
            "actual_tv": actual_tv,
            "adaptive_elapsed_ms": adaptive_elapsed_ms,
            "within_500ms": adaptive_elapsed_ms <= 500.0,
            "exact": adaptive.exact,
            "posterior_normalized": abs(math.fsum(adaptive.posterior) - 1.0) <= 1e-10,
            "public_tile_support": all(
                count <= state[3].unseen[token]
                for rack in current_racks
                for token, count in Counter(rack).items()
            ),
        })
    per_cell = {}
    for profile in profile_weights:
        for phase in ("high_bag", "low_bag"):
            group = [r for r in rows if r["profile"] == profile and r["phase"] == phase]
            per_cell[f"{profile}/{phase}"] = {
                "calls": len(group),
                "within_500ms_fraction": sum(r["within_500ms"] for r in group) / len(group),
                "stopped_by_3_fraction": sum(r["components_evaluated"] <= 3 for r in group) / len(group),
                "mean_components": math.fsum(r["components_evaluated"] for r in group) / len(group),
                "max_actual_tv": max(r["actual_tv"] for r in group),
                "max_bound": max(r["tv_upper_bound"] for r in group),
            }
    gates = {
        "all_tv_bounds_cover": all(r["actual_tv"] <= r["tv_upper_bound"] + 1e-12 for r in rows),
        "all_normalized_and_supported": all(r["posterior_normalized"] and r["public_tile_support"] for r in rows),
        "each_cell_75pct_stopped_by_3": all(v["stopped_by_3_fraction"] >= 0.75 for v in per_cell.values()),
        "each_cell_75pct_within_500ms": all(v["within_500ms_fraction"] >= 0.75 for v in per_cell.values()),
    }
    result = {
        "experiment_id": "M708",
        "stage": "Tier2 local adaptive-mixture feasibility",
        "m704_model_freeze_sha256": FREEZE_SHA,
        "m704_model_file_sha256": hashlib.sha256(model_bytes).hexdigest(),
        "seeds": list(SEEDS),
        "row_count": len(rows),
        "per_profile_phase": per_cell,
        "gates": gates,
        "tier2_pass": all(gates.values()),
        "rows": rows,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    print(f"artifact={OUTPUT}")


if __name__ == "__main__":
    main()
