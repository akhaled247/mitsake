"""M844 exact synthetic posterior from board-conditioned legal-play choice."""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POOL = ("A", "A", "E", "I", "L", "N", "R", "S", "T", "?")
RACK_SIZE = 3
LAPSE = Fraction(1, 4)
CHILD_TIMEOUT = 30.0

from scrabble_engine.m844_play_choice_belief import (  # noqa: E402
    expected_rack_brier,
    posterior_for_action,
    score_greedy_lapse_likelihood,
    uniform_action_likelihood,
)


def action_id(move) -> str:
    if move.kind == "pass":
        return "PASS"
    return json.dumps(
        [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        separators=(",", ":"),
    )


def rack_prior_from_physical_indices():
    physical = tuple(POOL)
    counts: Counter[tuple[str, ...]] = Counter(
        tuple(sorted(physical[i] for i in chosen))
        for chosen in itertools.combinations(range(len(physical)), RACK_SIZE)
    )
    denominator = math_comb(len(physical), RACK_SIZE)
    prior = {rack: Fraction(n, denominator) for rack, n in sorted(counts.items())}
    if sum(prior.values(), Fraction(0)) != 1 or denominator != 120:
        raise AssertionError("physical rack prior failed exact normalization")
    return physical, prior, counts


def math_comb(n: int, k: int) -> int:
    return math.comb(n, k)


def oracle_likelihood(action_scores: dict[str, int]) -> dict[str, Fraction]:
    """Independent direct implementation of the frozen generator policy."""
    best_score = max(action_scores.values())
    best_actions = [key for key, score in action_scores.items() if score == best_score]
    size = len(action_scores)
    return {
        key: Fraction(1, 4 * size)
        + (Fraction(3, 4 * len(best_actions)) if action_scores[key] == best_score else 0)
        for key in action_scores
    }


def physical_index_oracle(prior, physical, model_likelihood, generated_likelihood):
    """Recompute all posteriors and expected Brier from physical tile indices."""
    posterior_rows = {}
    action_union = set(generated for row in generated_likelihood.values() for generated in row)
    for observed in action_union:
        joint_counts: Counter[tuple[str, ...]] = Counter()
        evidence = Fraction(0)
        for selected in itertools.combinations(range(len(physical)), RACK_SIZE):
            rack = tuple(sorted(physical[index] for index in selected))
            mass = Fraction(1, math_comb(len(physical), RACK_SIZE))
            likelihood = model_likelihood[rack].get(observed, Fraction(0))
            joint_counts[rack] += mass * likelihood
            evidence += mass * likelihood
        if evidence:
            posterior_rows[observed] = {
                rack: joint_counts[rack] / evidence for rack in prior
            }

    expected = Fraction(0)
    for selected in itertools.combinations(range(len(physical)), RACK_SIZE):
        true_rack = tuple(sorted(physical[index] for index in selected))
        true_mass = Fraction(1, math_comb(len(physical), RACK_SIZE))
        for action, action_probability in generated_likelihood[true_rack].items():
            posterior = posterior_rows[action]
            loss = sum(
                (posterior[rack] - (rack == true_rack)) ** 2 for rack in prior
            )
            expected += true_mass * action_probability * loss
    return posterior_rows, expected


def preflight() -> dict:
    scores = {"best": 12, "lower": 4, "tie": 12, "pass": 0}
    probabilities = score_greedy_lapse_likelihood(scores, lapse=LAPSE)
    uniform = uniform_action_likelihood(scores)
    checks = {
        "physical_assignment_count": math_comb(len(POOL), RACK_SIZE) == 120,
        "mixture_probability_mass": sum(probabilities.values(), Fraction(0)) == 1,
        "uniform_control_mass": sum(uniform.values(), Fraction(0)) == 1,
        "lapse_supports_all_actions": all(p > 0 for p in probabilities.values()),
        "greedy_ties_split_evenly": probabilities["best"] == probabilities["tie"],
        "greedy_action_exceeds_lower_score": probabilities["best"] > probabilities["lower"],
    }
    return {
        "experiment_id": "M-844",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "source_pool": list(POOL),
        "rack_size": RACK_SIZE,
        "game_lexicon_or_moves_loaded": False,
        "rack_worlds_enumerated": False,
    }


def exact_diagnostic() -> dict:
    os.environ["SCRABBLE_ENGINE"] = "python"
    from scrabble_engine.board import Board
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays, pass_move
    from scrabble_engine.rules import score_placements
    from scrabble_engine.tiles import Tile

    start = time.perf_counter()
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lex_path))
    board = Board()
    board.place(7, 7, Tile("A"))
    board.place(7, 8, Tile("T"))
    if not lexicon.contains("AT"):
        raise AssertionError("frozen board word AT is not in local NWL23")

    physical, prior, physical_counts = rack_prior_from_physical_indices()
    action_scores_by_rack: dict[tuple[str, ...], dict[str, int]] = {}
    for rack in prior:
        rack_tiles = [Tile("?", True) if face == "?" else Tile(face) for face in rack]
        plays = generate_plays(board, rack_tiles, lexicon)
        scores: dict[str, int] = {}
        for move in plays:
            score = score_placements(
                board, move.placements, lexicon, direction=move.direction or None
            ).score
            if score != move.score:
                raise AssertionError("move generator score differs from independent scorer")
            key = action_id(move)
            if key in scores:
                raise AssertionError("duplicate legal-action identity")
            scores[key] = int(score)
        scores["PASS"] = 0
        action_scores_by_rack[rack] = scores

    generator = {
        rack: oracle_likelihood(scores)
        for rack, scores in action_scores_by_rack.items()
    }
    treatment_model = {
        rack: score_greedy_lapse_likelihood(scores, lapse=LAPSE)
        for rack, scores in action_scores_by_rack.items()
    }
    uniform = {
        rack: uniform_action_likelihood(scores)
        for rack, scores in action_scores_by_rack.items()
    }
    action_union = sorted({action for row in action_scores_by_rack.values() for action in row})
    prior_only = {rack: {action: Fraction(1) for action in action_union} for rack in prior}

    treatment_brier = expected_rack_brier(prior, generator, treatment_model)
    uniform_brier = expected_rack_brier(prior, generator, uniform)
    prior_brier = expected_rack_brier(prior, generator, prior_only)
    oracle_posteriors, oracle_treatment_brier = physical_index_oracle(
        prior, physical, treatment_model, generator
    )
    oracle_uniform_posteriors, oracle_uniform_brier = physical_index_oracle(
        prior, physical, uniform, generator
    )
    oracle_prior_posteriors, oracle_prior_brier = physical_index_oracle(
        prior, physical, prior_only, generator
    )
    posterior_parity = True
    controls_posterior_parity = True
    changed_posteriors = 0
    for action in action_union:
        possible = any(action in row for row in generator.values())
        if possible:
            treatment_posterior = posterior_for_action(prior, treatment_model, action)
            posterior_parity = posterior_parity and treatment_posterior == oracle_posteriors[action]
            controls_posterior_parity = controls_posterior_parity and (
                posterior_for_action(prior, uniform, action) == oracle_uniform_posteriors[action]
                and posterior_for_action(prior, prior_only, action) == oracle_prior_posteriors[action]
            )
            if treatment_posterior != posterior_for_action(prior, prior_only, action):
                changed_posteriors += 1
    treatment_reduction_uniform = (
        (uniform_brier - treatment_brier) / uniform_brier if uniform_brier else Fraction(0)
    )
    treatment_reduction_prior = (
        (prior_brier - treatment_brier) / prior_brier if prior_brier else Fraction(0)
    )
    gates = {
        "at_least_20_rack_multisets": len(prior) >= 20,
        "at_least_2_actions": len(action_union) >= 2,
        "all_rack_action_likelihoods_normalized": all(
            sum(row.values(), Fraction(0)) == 1 for row in generator.values()
        ),
        "treatment_posterior_matches_physical_index_oracle": posterior_parity,
        "treatment_brier_matches_physical_index_oracle": treatment_brier == oracle_treatment_brier,
        "control_posteriors_match_physical_index_oracle": controls_posterior_parity,
        "control_briers_match_physical_index_oracle": (
            uniform_brier == oracle_uniform_brier and prior_brier == oracle_prior_brier
        ),
        "treatment_improves_uniform_by_5_percent": treatment_reduction_uniform >= Fraction(1, 20),
        "treatment_improves_prior_by_5_percent": treatment_reduction_prior >= Fraction(1, 20),
        "observations_change_posterior": changed_posteriors > 0,
        "within_30_seconds": time.perf_counter() - start <= CHILD_TIMEOUT,
    }
    return {
        "experiment_id": "M-844",
        "status": "PASS" if all(gates.values()) else "GATE_FAIL",
        "gates": gates,
        "fixture": {
            "board_word": "AT",
            "board_coordinates_zero_based": [[7, 7], [7, 8]],
            "pool": list(POOL),
            "rack_size": RACK_SIZE,
            "physical_assignments": len(physical),
            "rack_multisets": len(prior),
            "distinct_action_ids": len(action_union),
            "mutually_informative_actions": changed_posteriors,
        },
        "expected_rack_multiset_brier": {
            "score_greedy_lapse_treatment": str(treatment_brier),
            "independent_physical_index_oracle": str(oracle_treatment_brier),
            "uniform_legal_play_pass": str(uniform_brier),
            "independent_uniform_oracle": str(oracle_uniform_brier),
            "prior_only": str(prior_brier),
            "independent_prior_only_oracle": str(oracle_prior_brier),
            "relative_reduction_vs_uniform": str(treatment_reduction_uniform),
            "relative_reduction_vs_prior": str(treatment_reduction_prior),
        },
        "source_provenance": {
            "lexicon_sha256": __import__("hashlib").sha256(lex_path.read_bytes()).hexdigest(),
            "physical_rack_prior": True,
            "nwl23_local_only": True,
        },
        "elapsed_seconds": time.perf_counter() - start,
        "official_seeds": [],
        "macondo": False,
        "strength_evidence": False,
    }


def worker(output: Path) -> int:
    result = exact_diagnostic()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)
    return 0 if result["status"] == "PASS" else 2


def parent(output: Path) -> dict:
    from scripts.m841_process_watchdog import supervise

    child_output = output.with_name("M-844_child_result.json")
    if child_output.exists():
        child_output.unlink()
    supervised = supervise(
        [sys.executable, "-u", str(Path(__file__).resolve()), "--worker", "--output", str(child_output)],
        cwd=ROOT,
        log_dir=output.parent / "M-844_children" / "worker",
        timeout_seconds=CHILD_TIMEOUT,
    )
    child_result = json.loads(child_output.read_text(encoding="utf-8")) if child_output.exists() else None
    result = {
        "experiment_id": "M-844",
        "status": child_result["status"] if child_result else "RESOURCE_STOP",
        "supervisor": supervised,
        "child_result": child_result,
        "child_reaped": supervised.get("child_reaped", not supervised["timed_out"]),
        "no_external_seeds": True,
        "nwl23_local_only": True,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--output", type=Path, default=EXPERIMENTS / "M-844_results.json")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.preflight:
        result = preflight()
        print(json.dumps(result, indent=2))
    elif args.worker:
        raise SystemExit(worker(args.output))
    else:
        result = parent(args.output)
        print(json.dumps(result, indent=2))
        if result["status"] not in {"PASS", "GATE_FAIL", "RESOURCE_STOP"}:
            raise SystemExit(2)


if __name__ == "__main__":
    main()
