"""Run the preregistered M739 seed-free synthetic feasibility gate."""
from __future__ import annotations

import hashlib
import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.m739_conditional_reply import (  # noqa: E402
    DEFAULT_L2, FEATURE_COUNT, _fit_targets, fit_conditional_logit,
    heldout_log_likelihood, probabilities,
)

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-739_tier2_synthetic_results.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(OUT))
    output_path = Path(parser.parse_args().output).resolve()
    allowed_dir = (ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments").resolve()
    if output_path.parent != allowed_dir or output_path.exists():
        raise SystemExit(f"output must be a new file directly under {allowed_dir}")
    started = time.perf_counter()
    rng = np.random.default_rng(7390201)

    # Exact expected-likelihood oracle validates the optimizer independently
    # from finite sampling noise.
    generating_beta = np.asarray((0.8, -0.55, 0.3, 0.65, 0.4, -0.25))
    oracle_x, oracle_y = [], []
    for _ in range(240):
        actions = rng.normal(size=(8, FEATURE_COUNT))
        oracle_x.append(actions)
        oracle_y.append(probabilities(actions, generating_beta))
    oracle = _fit_targets(oracle_x, oracle_y, l2=0.0, tolerance=1e-11)
    probe = rng.normal(size=(32, FEATURE_COUNT))
    max_probability_error = float(np.max(np.abs(
        oracle.predict(probe) - probabilities(probe, generating_beta)
    )))

    # Finite sampled labels test that the fitted model generalizes beyond
    # training games/choice sets against the uniform null.
    sampled_beta = np.asarray((1.8, -0.9, 0.7, 0.8, 0.5, -0.7))
    train_x, train_y, test_x, test_y = [], [], [], []
    for index in range(100):
        actions = rng.normal(size=(8 + index % 13, FEATURE_COUNT))
        chosen = int(rng.choice(len(actions), p=probabilities(actions, sampled_beta)))
        if index < 80:
            train_x.append(actions)
            train_y.append(chosen)
        else:
            test_x.append(actions)
            test_y.append(chosen)
    sampled_model = fit_conditional_logit(train_x, train_y, l2=DEFAULT_L2)
    heldout_mean_logp = heldout_log_likelihood(sampled_model, test_x, test_y)
    uniform_mean_logp = -float(np.mean([math.log(len(x)) for x in test_x]))

    # Preregistered 10,000-action-row CPU feasibility bound.
    timing_rng = np.random.default_rng(7390202)
    timing_x, timing_y = [], []
    for _ in range(1_000):
        actions = timing_rng.normal(size=(10, FEATURE_COUNT))
        timing_x.append(actions)
        timing_y.append(int(timing_rng.integers(0, len(actions))))
    timing_start = time.perf_counter()
    timing_model = fit_conditional_logit(timing_x, timing_y, l2=DEFAULT_L2)
    runtime_seconds = time.perf_counter() - timing_start

    result = {
        "experiment": "M739",
        "stage": "seed-free Tier 2 synthetic feasibility",
        "preregistration": "M-739_cross_fitted_conditional_reply_preregistration.md",
        "amendment": "M-739_preregistration_amendment01_synthetic_oracle.md",
        "seed_policy": "local deterministic PRNG only; no Macondo seeds or archived rows",
        "oracle": {
            "choice_sets": len(oracle_x),
            "iterations": oracle.iterations,
            "converged": oracle.converged,
            "max_probability_error": max_probability_error,
            "gate_tolerance": 1e-6,
        },
        "sampled_generalization": {
            "training_choice_sets": len(train_x),
            "heldout_choice_sets": len(test_x),
            "heldout_mean_logp": heldout_mean_logp,
            "uniform_null_mean_logp": uniform_mean_logp,
            "gate_pass": heldout_mean_logp > uniform_mean_logp,
            "converged": sampled_model.converged,
        },
        "runtime": {
            "action_rows": sum(len(x) for x in timing_x),
            "seconds": runtime_seconds,
            "gate_seconds": 5.0,
            "converged": timing_model.converged,
        },
        "overall_gate_pass": bool(
            oracle.converged and max_probability_error <= 1e-6
            and heldout_mean_logp > uniform_mean_logp and sampled_model.converged
            and runtime_seconds <= 5.0 and timing_model.converged
        ),
        "wall_seconds_including_setup": time.perf_counter() - started,
        "source_sha256": {
            "model": digest(ROOT / "mitsake" / "scrabble_engine" / "m739_conditional_reply.py"),
            "tests": digest(ROOT / "mitsake" / "tests" / "test_m739_conditional_reply.py"),
            "runner": digest(Path(__file__)),
        },
    }
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["overall_gate_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
