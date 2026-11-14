"""Analyze preregistered paired-seed M-378 online panels."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from statistics import fmean


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def analyze(args: argparse.Namespace) -> dict:
    control = _load(args.control)
    treatment = _load(args.treatment)
    control_integrity = _load(args.control_integrity)
    treatment_integrity = _load(args.treatment_integrity)
    if not control_integrity.get("integrity_pass") or not treatment_integrity.get("integrity_pass"):
        raise ValueError("M-310 integrity failed for one or both arms")

    expected_n = 5 if args.phase == "screen" else 20
    expected_control_id = f"M-378-{args.phase}-control"
    expected_treatment_id = f"M-378-{args.phase}-treatment"
    for panel, experiment_id, allocator in (
        (control, expected_control_id, "uniform"),
        (treatment, expected_treatment_id, "paired_sequential_halving"),
    ):
        if panel.get("experiment_id") != experiment_id:
            raise ValueError(f"unexpected experiment_id: {panel.get('experiment_id')!r}")
        if panel.get("opponent_bot") != "macondo-simming":
            raise ValueError("unexpected opponent")
        if "nwl23" not in str(panel.get("lexicon", "")).casefold():
            raise ValueError("unexpected lexicon")
        if panel.get("search_candidates") != 12 or panel.get("search_trials") != 8:
            raise ValueError("candidate/trial configuration differs from preregistration")
        if panel.get("search_depth2_allocator") != allocator:
            raise ValueError("allocator differs from preregistration")
        if panel.get("search_rollout_depth") != 2 or panel.get("search_rollout_depth_ms_cap") != 6000.0:
            raise ValueError("depth/cap differs from preregistration")
        if panel.get("search_opponent_rack_model") != "uniform":
            raise ValueError("rack model differs from preregistration")
        if panel.get("search_candidate_pool") != "equity_score_union":
            raise ValueError("candidate pool differs from preregistration")
        if panel.get("search_depth2_objective") != "spread":
            raise ValueError("objective differs from preregistration")
        if panel.get("search_depth2_transition") != "legacy":
            raise ValueError("transition differs from preregistration")
        if panel.get("search_depth2_rack_sampling") != "uniform":
            raise ValueError("rack-sampling setting differs from preregistration")
        if panel.get("search_clock_policy") != "flat":
            raise ValueError("clock policy differs from preregistration")
        if int(panel.get("scheduled_games", 0)) != expected_n or int(panel.get("truncated_games", -1)) != 0:
            raise ValueError("panel game count/truncation differs from preregistration")

    def by_seed(panel):
        details = panel.get("games_detail") or []
        if len(details) != expected_n:
            raise ValueError("missing per-game details")
        result = {}
        for row in details:
            seed = int(row["seed"])
            if seed in result or row.get("truncated"):
                raise ValueError("duplicate seed or truncated game")
            if int(row.get("pairing_key", seed)) != seed:
                raise ValueError("pairing key is not the registered game seed")
            result[seed] = row
        return result

    crows = by_seed(control)
    trows = by_seed(treatment)
    if set(crows) != set(trows):
        raise ValueError("control and treatment seed blocks do not match")
    seeds = sorted(crows)
    for seed in seeds:
        if bool(crows[seed]["agent_a_starts"]) != bool(trows[seed]["agent_a_starts"]):
            raise ValueError(f"seat assignment differs for paired seed {seed}")

    deltas = [float(trows[seed]["spread_search"]) - float(crows[seed]["spread_search"]) for seed in seeds]
    c_evals = sum(int(row.get("depth2_trials_full", 0)) + int(row.get("depth2_trials_fallback_depth1", 0)) for row in crows.values())
    t_evals = sum(int(row.get("depth2_trials_full", 0)) + int(row.get("depth2_trials_fallback_depth1", 0)) for row in trows.values())
    eval_ratio = abs(t_evals - c_evals) / max(c_evals, t_evals, 1)
    c_caps = fmean(float(row.get("depth2_cap_hit_fraction", 0.0)) for row in crows.values())
    t_caps = fmean(float(row.get("depth2_cap_hit_fraction", 0.0)) for row in trows.values())
    cap_gap = abs(t_caps - c_caps)
    compute_pass = eval_ratio <= 0.05 and cap_gap <= 0.05

    bootstrap = None
    if args.phase == "confirm":
        rng = random.Random(3780001)
        samples = [
            fmean(rng.choices(deltas, k=len(deltas)))
            for _ in range(10_000)
        ]
        samples.sort()
        bootstrap = [samples[249], samples[9749]]

    mean_delta = fmean(deltas)
    signal = bool(
        args.phase == "confirm"
        and mean_delta >= 8.0
        and bootstrap is not None
        and bootstrap[0] > 0.0
        and compute_pass
    )
    harm = mean_delta <= -8.0 or (bootstrap is not None and bootstrap[1] < 0.0)
    spread_by_seed = [
        {
            "seed": seed,
            "agent_a_starts": bool(crows[seed]["agent_a_starts"]),
            "control_spread": float(crows[seed]["spread_search"]),
            "treatment_spread": float(trows[seed]["spread_search"]),
            "delta": delta,
        }
        for seed, delta in zip(seeds, deltas)
    ]
    output = {
        "schema_version": 1,
        "experiment_id": "M-378",
        "phase": args.phase,
        "paired_games": len(seeds),
        "seeds": [seeds[0], seeds[-1]],
        "paired_mean_spread_delta": mean_delta,
        "paired_bootstrap_95": bootstrap,
        "bootstrap_seed": 3780001 if bootstrap is not None else None,
        "control_mean_spread": fmean(float(row["spread_search"]) for row in crows.values()),
        "treatment_mean_spread": fmean(float(row["spread_search"]) for row in trows.values()),
        "control_total_completed_evaluations": c_evals,
        "treatment_total_completed_evaluations": t_evals,
        "completed_evaluation_relative_difference": eval_ratio,
        "control_mean_cap_hit_fraction": c_caps,
        "treatment_mean_cap_hit_fraction": t_caps,
        "control_mean_search_ms_per_decision": fmean(
            float(row.get("mean_search_ms_per_decision", 0.0)) for row in crows.values()
        ),
        "treatment_mean_search_ms_per_decision": fmean(
            float(row.get("mean_search_ms_per_decision", 0.0)) for row in trows.values()
        ),
        "control_mean_game_wall_seconds": fmean(float(row.get("wall_seconds", 0.0)) for row in crows.values()),
        "treatment_mean_game_wall_seconds": fmean(float(row.get("wall_seconds", 0.0)) for row in trows.values()),
        "cap_hit_fraction_absolute_difference": cap_gap,
        "compute_parity_pass": compute_pass,
        "exploration_signal": signal,
        "harm_signal": harm,
        "control_integrity_sha256": _sha256(args.control_integrity),
        "treatment_integrity_sha256": _sha256(args.treatment_integrity),
        "control_panel_sha256": _sha256(args.control),
        "treatment_panel_sha256": _sha256(args.treatment),
        "paired_games_detail": spread_by_seed,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("screen", "confirm"), required=True)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--treatment", type=Path, required=True)
    parser.add_argument("--control-integrity", type=Path, required=True)
    parser.add_argument("--treatment-integrity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(analyze(args), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
