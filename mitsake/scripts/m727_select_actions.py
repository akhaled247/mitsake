"""Label-blind M727 action selection; never opens the sealed rack stream."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import time
from pathlib import Path

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.m727_decision_value import move_to_payload, select_root_actions
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.opponent_belief import update_rack_posterior

M704_MODEL = Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-704_selected_model_freeze.json"
EXPECTED_M704 = "044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177"
TEMPERATURE_MIXTURE = ((2.0, 0.5), (6.0, 0.5))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--skips", type=Path, required=True)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    if any(path.exists() for path in (args.predictions, args.skips, args.freeze)):
        raise FileExistsError("M727 selection artifacts already exist")
    if not args.roots.is_file() or not M704_MODEL.is_file():
        raise FileNotFoundError("M727 public roots or frozen M704 model is missing")
    model = json.loads(M704_MODEL.read_text(encoding="utf-8"))
    if model.get("model_freeze_sha256") != EXPECTED_M704:
        raise RuntimeError("frozen M704 model identity mismatch")
    expected = {
        "macondo-hasty": {"bag_count_before_ge_10": 2, "bag_count_before_lt_10": 2},
        "macondo-simming": {"bag_count_before_ge_10": 6, "bag_count_before_lt_10": 6},
    }
    for profile, phases in expected.items():
        actual = model["profile_models"][profile]["temperatures"]
        if actual != phases:
            raise RuntimeError(f"M704 temperature map changed for {profile}")

    lexicon = get_cached_lexicon(args.lexicon)
    _ensure_trie(lexicon)
    args.predictions.parent.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    rows = 0
    skipped = 0
    input_roots = 0
    with (args.roots.open("r", encoding="utf-8") as inp,
          args.predictions.open("x", encoding="utf-8") as out,
          args.skips.open("x", encoding="utf-8") as skip_out):
        for line_number, line in enumerate(inp, 1):
            root = json.loads(line)
            input_roots += 1
            if "actual_opponent_rack" in root or "rack" in root:
                raise ValueError(f"hidden rack label present in public root row {line_number}")
            profile = str(root["profile"])
            if profile not in expected:
                raise ValueError(f"unregistered opponent profile at row {line_number}")
            previous_view = deserialize_view(root["previous_view"], lexicon)
            current_view = deserialize_view(root["current_view"], lexicon)
            from scrabble_engine.m727_decision_value import move_from_payload

            previous_move = move_from_payload(root["previous_move"])
            key = tuple(int(value) for value in root["root_key"])
            rng_seed = 727_000_000 + key[0] * 100 + key[1] * 10 + key[2]
            posterior = update_rack_posterior(
                previous_view,
                previous_move,
                current_view,
                rng=random.Random(rng_seed),
                particle_budget=64,
                normalized_softmax=True,
                batch_normalized_softmax=True,
                diagnostic_expose_partial=True,
                physical_prior_correction=True,
                temperature_mixture=TEMPERATURE_MIXTURE,
            )
            if not posterior.updated or not posterior.diagnostic_physical_prior_particles:
                skip_out.write(json.dumps({
                    "root_key": root.get("root_key"),
                    "reason": posterior.fallback_reason or "missing_corrected_prior_support",
                    "proposals": posterior.particle_count,
                    "inference_ms": posterior.sampling_seconds * 1000.0,
                }, separators=(",", ":")) + "\n")
                skipped += 1
                continue
            try:
                selection = select_root_actions(
                    current_view,
                    previous_view,
                    previous_move,
                    posterior.diagnostic_partial_particles,
                    posterior.diagnostic_physical_prior_particles,
                    seed=rng_seed + 1_000_000,
                    candidate_count=12,
                )
            except ValueError as error:
                skip_out.write(json.dumps({
                    "root_key": root.get("root_key"),
                    "reason": f"root_action_support:{error}",
                    "proposals": posterior.particle_count,
                    "inference_ms": posterior.sampling_seconds * 1000.0,
                }, separators=(",", ":")) + "\n")
                skipped += 1
                continue
            row = {
                "root_key": list(key),
                "selection_seed": rng_seed + 1_000_000,
                "profile": profile,
                "previous_turn_index": int(root["previous_turn_index"]),
                "candidate_actions": [move_to_payload(move) for move in selection.actions],
                "uniform_action": move_to_payload(selection.uniform),
                "posterior_action": move_to_payload(selection.posterior),
                "uniform_discovery_value": selection.uniform_discovery_value,
                "posterior_discovery_value": selection.posterior_discovery_value,
                "particle_count": posterior.particle_count,
                "posterior_support": len(posterior.diagnostic_partial_particles),
                "prior_support": len(posterior.diagnostic_physical_prior_particles),
                "posterior_ess": posterior.effective_sample_size,
                "inference_ms": posterior.sampling_seconds * 1000.0,
                "inference_proposals": 64,
                "discovery_calls_per_arm": 12 * 64,
                "selection_calls_both_arms": selection.discovery_calls,
            }
            out.write(json.dumps(row, separators=(",", ":")) + "\n")
            rows += 1
            if rows % 10 == 0:
                out.flush()

    freeze = {
        "experiment": "M727",
        "status": "PREDICTIONS_FROZEN_PRE_LABELS",
        "public_roots_sha256": sha256(args.roots),
        "predictions_sha256": sha256(args.predictions),
        "m704_model_freeze_sha256": EXPECTED_M704,
        "temperature_mixture": [[t, w] for t, w in TEMPERATURE_MIXTURE],
        "root_count": rows,
        "input_root_count": input_roots,
        "skipped_root_count": skipped,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "skips_sha256": sha256(args.skips),
        "hidden_labels_opened": False,
    }
    freeze["freeze_sha256"] = hashlib.sha256(
        json.dumps(freeze, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    args.freeze.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
