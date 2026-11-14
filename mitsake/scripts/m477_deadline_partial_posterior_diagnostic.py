"""M-477: compare deadline-truncated posterior prefixes to full-64 targets."""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.opponent_belief import update_rack_posterior  # noqa: E402
from scripts.m403_identical_state_compute_diagnostic import (  # noqa: E402
    _seed,
    select_states,
    sha256,
)

TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/traces/M-402_control_screen_20267100.jsonl"
AUDIT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-310_live_data_audit_20267100_M402_control.json"
TRACE_SHA256 = "3b5e6370bd4705a0d7fb9a2d20eb994af3a9966db8da1322b0898b185efe94a1"
AUDIT_SHA256 = "2ab584e27406a060b4b8a4b345be879f2c44eefaed01e3367e05eb518bf684f2"
PARTICLES = 64
BUDGET_SECONDS = 0.5
REPETITIONS = 5
WHOLE_CAP_SECONDS = 600.0


def _distribution(rows) -> dict[tuple[str, ...], float]:
    return {tuple(rack): float(weight) for rack, weight in rows}


def _tvd(left: dict, right: dict) -> float:
    keys = set(left) | set(right)
    return 0.5 * sum(abs(left.get(key, 0.0) - right.get(key, 0.0)) for key in keys)


def _ess(distribution: dict) -> float:
    return 1.0 / sum(weight * weight for weight in distribution.values()) if distribution else 0.0


def _run(state: dict, seed: int, budgeted: bool) -> dict:
    result = update_rack_posterior(
        state["previous_view"], state["previous_move"], state["current_view"],
        rng=random.Random(seed), particle_budget=PARTICLES, temperature=3.0,
        normalized_softmax=True, batch_normalized_softmax=True,
        max_inference_seconds=BUDGET_SECONDS if budgeted else None,
        inference_batch_size=PARTICLES,
        deadline_aware_batch=budgeted,
        diagnostic_expose_partial=True,
    )
    if budgeted and not result.updated:
        if result.fallback_reason != "inference_budget_exhausted" or result.particles:
            raise AssertionError("partial diagnostic escaped the invalid-posterior fallback")
    if not budgeted and (not result.updated or result.fallback_reason is not None):
        raise RuntimeError(f"full-64 reference failed: {result.fallback_reason}")
    return {
        "updated": result.updated,
        "fallback_reason": result.fallback_reason,
        "runtime_seconds": result.sampling_seconds,
        "proposal_count": result.particle_count,
        "proposal_counts": [[list(rack), count] for rack, count in result.diagnostic_proposal_counts],
        "weighted": [[list(rack), weight] for rack, weight in result.diagnostic_partial_particles],
        "ess": _ess(_distribution(result.diagnostic_partial_particles)),
    }


def run(output: Path, trace: Path = TRACE, audit: Path = AUDIT) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M-477 output: {output}")
    if sha256(trace) != TRACE_SHA256 or sha256(audit) != AUDIT_SHA256:
        raise ValueError("frozen M-403 trace/audit checksum mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace, audit, lexicon)
    started = time.perf_counter()
    pairs = []
    for state_index, state in enumerate(states):
        for repetition in range(-1, REPETITIONS):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-477 exceeded the frozen 600s run cap")
            seed = _seed(state["seed"], state["game_index"], state["current_turn_index"], repetition)
            full = _run(state, seed, budgeted=False)
            partial = _run(state, seed, budgeted=True)
            partial_proposal_count = sum(count for _, count in partial["proposal_counts"])
            partial_unweighted = {
                tuple(rack): count / partial_proposal_count
                for rack, count in partial["proposal_counts"]
            } if partial_proposal_count else {}
            full_weighted = _distribution(full["weighted"])
            partial_weighted = _distribution(partial["weighted"])
            row = {
                "state_index": state_index,
                "seed": state["seed"],
                "game_index": state["game_index"],
                "current_turn_index": state["current_turn_index"],
                "repetition": repetition,
                "warmup": repetition == -1,
                "proposal_rng_seed": seed,
                "full": full,
                "partial": partial,
                "partial_completed_proposals": partial_proposal_count,
                "partial_unique_racks": len(partial_unweighted),
                "weighted_prefix_tvd": _tvd(partial_weighted, full_weighted) if partial_weighted else None,
                "unweighted_prefix_tvd": _tvd(partial_unweighted, full_weighted) if partial_unweighted else None,
                "weighted_closer": (
                    _tvd(partial_weighted, full_weighted) < _tvd(partial_unweighted, full_weighted)
                    if partial_weighted and partial_unweighted else None
                ),
            }
            pairs.append(row)
    measured = [row for row in pairs if not row["warmup"]]
    high_state = 3  # Frozen M-406 high-cost state; never selected from M-477 outcomes.
    high_rows = [row for row in measured if row["state_index"] == high_state]
    usable = [row for row in high_rows if row["partial_completed_proposals"] >= 4]
    closer = sum(row["weighted_closer"] is True for row in usable)
    hypothesis = "SUPPORTED_DIAGNOSTIC_ONLY" if len(usable) >= 4 and closer >= 4 else (
        "FALSIFIED" if len(usable) < 4 or closer <= 2 else "INCONCLUSIVE"
    )
    payload = {
        "schema_version": 1,
        "experiment_id": "M-477",
        "status": "COMPLETE_DIAGNOSTIC_ONLY",
        "interpretation_limit": "No live-search consumption, playing-strength claim, or promotion inference.",
        "trace_sha256": sha256(trace),
        "audit_sha256": sha256(audit),
        "states": len(states),
        "measured_repetitions_per_state": REPETITIONS,
        "warmup_pairs": len(states),
        "budget_seconds": BUDGET_SECONDS,
        "proposal_count": PARTICLES,
        "high_cost_state_index_by_completed_prefix": high_state,
        "high_cost_state_usable_prefixes": len(usable),
        "high_cost_state_weighted_closer_count": closer,
        "hypothesis_outcome": hypothesis,
        "elapsed_seconds": time.perf_counter() - started,
        "pairs": pairs,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--audit", type=Path, default=AUDIT)
    args = parser.parse_args()
    print(json.dumps(run(args.output, args.trace, args.audit), indent=2))


if __name__ == "__main__":
    main()
