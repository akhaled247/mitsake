"""Analyze preregistered M-381 elapsed-compute-matched fixed-root panels."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from statistics import fmean


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(args: argparse.Namespace) -> dict:
    control, treatment = load_json(args.control), load_json(args.treatment)
    ci, ti = load_json(args.control_integrity), load_json(args.treatment_integrity)
    if not ci.get("integrity_pass") or not ti.get("integrity_pass"):
        raise ValueError("M-310 integrity failed")
    n = 5 if args.phase == "screen" else 20
    expected = (
        (control, f"M-381-{args.phase}-control", "uniform_fixed12"),
        (treatment, f"M-381-{args.phase}-treatment", "paired_sequential_halving"),
    )
    expected_seeds = (
        list(range(20266794, 20266799))
        if args.phase == "screen"
        else list(range(20266799, 20266819))
    )
    for panel, exp_id, allocator in expected:
        if panel.get("experiment_id") != exp_id:
            raise ValueError(f"unexpected panel id {panel.get('experiment_id')!r}")
        if panel.get("opponent_bot") != "macondo-simming":
            raise ValueError("unexpected opponent")
        if "nwl23" not in str(panel.get("lexicon", "")).casefold():
            raise ValueError("unexpected lexicon")
        # Panel schema is `candidates`/`trials` (not search_candidates/search_trials).
        expected_trials = 8 if allocator == "uniform_fixed12" else 12
        if panel.get("candidates") != 12 or panel.get("trials") != expected_trials:
            raise ValueError("candidate/trial configuration mismatch")
        if panel.get("search_depth2_allocator") != allocator:
            raise ValueError("allocator mismatch")
        if (panel.get("search_rollout_depth") != 2
                or panel.get("search_rollout_depth_ms_cap") != 6000.0
                or panel.get("search_candidate_pool") != "equity_score_union"
                or panel.get("search_depth2_objective") != "spread"
                or panel.get("search_depth2_transition") != "legacy"
                or panel.get("search_depth2_rack_sampling") != "uniform"
                or panel.get("search_opponent_rack_model") != "uniform"):
            raise ValueError("frozen common settings mismatch")
        if panel.get("scheduled_games") != n or panel.get("truncated_games") != 0:
            raise ValueError("incomplete panel")

    def games(panel: dict) -> dict[int, dict]:
        rows = panel.get("games_detail") or []
        if len(rows) != n:
            raise ValueError("per-game panel details missing")
        out = {}
        for row in rows:
            seed = int(row["seed"])
            if seed in out or row.get("truncated"):
                raise ValueError("duplicate seed or truncated game")
            records = row.get("depth2_decision_budget_records") or []
            for i, record in enumerate(records):
                ids = record.get("root_ids") or []
                visits = record.get("candidate_visits") or []
                root_count = int(record.get("root_count", -1))
                if (root_count < 1 or root_count > 12 or len(ids) != root_count
                        or len(set(ids)) != root_count or len(visits) != root_count
                        or bool(record.get("eligible")) != (root_count == 12)):
                    raise ValueError(f"budget/root gate failed at seed {seed}, decision {i}")
                if root_count < 12:
                    continue
                expected_calls = 96 if allocator_for(panel) == "uniform_fixed12" else 144
                if (record.get("requested_calls") != expected_calls
                        or record.get("completed_full_calls") != expected_calls
                        or record.get("fallback_calls") != 0
                        or record.get("cap_hit")):
                    raise ValueError(f"eligible-decision call/cap gate failed at seed {seed}, decision {i}")
                if allocator_for(panel) == "uniform_fixed12" and visits != [8] * 12:
                    raise ValueError(f"uniform visit schedule failed at seed {seed}, decision {i}")
                if allocator_for(panel) == "paired_sequential_halving" and sorted(visits) != [3] * 6 + [9] * 3 + [21] + [39] * 2:
                    raise ValueError(f"paired schedule failed at seed {seed}, decision {i}")
            out[seed] = row
        return out

    def allocator_for(panel: dict) -> str:
        return str(panel["search_depth2_allocator"])

    cg, tg = games(control), games(treatment)
    if set(cg) != set(tg):
        raise ValueError("paired seed blocks differ")
    seeds = sorted(cg)
    if seeds != expected_seeds:
        raise ValueError("panel seeds do not match the preregistered cohort")
    pairs = []
    for seed in seeds:
        c, t = cg[seed], tg[seed]
        if bool(c.get("agent_a_starts")) != bool(t.get("agent_a_starts")):
            raise ValueError(f"seat assignment mismatch for seed {seed}")
        pairs.append({
            "seed": seed,
            "control_spread": float(c["spread_search"]),
            "treatment_spread": float(t["spread_search"]),
            "delta": float(t["spread_search"]) - float(c["spread_search"]),
            "control_eligible_decisions": len(c["depth2_decision_budget_records"]),
            "treatment_eligible_decisions": len(t["depth2_decision_budget_records"]),
            "same_seat": bool(c["agent_a_starts"]),
        })
    deltas = [p["delta"] for p in pairs]
    mean = fmean(deltas)
    interval = None
    if args.phase == "confirm":
        rng = random.Random(3810001)
        boot = sorted(fmean(rng.choices(deltas, k=n)) for _ in range(10_000))
        interval = [boot[249], boot[9749]]
    control_caps = float(control["search_diagnostics"]["depth2_cap_hit_fraction"])
    treatment_caps = float(treatment["search_diagnostics"]["depth2_cap_hit_fraction"])
    cap_gap = abs(control_caps - treatment_caps)
    eligible_records = [
        record
        for panel_games in (cg, tg)
        for game in panel_games.values()
        for record in game["depth2_decision_budget_records"]
        if record.get("eligible")
    ]
    ineligible_records = [
        record
        for panel_games in (cg, tg)
        for game in panel_games.values()
        for record in game["depth2_decision_budget_records"]
        if not record.get("eligible")
    ]
    exact_calls_gate = bool(eligible_records) and all(
        record.get("completed_full_calls") == (96 if record.get("allocator") == "uniform_fixed12" else 144)
        and record.get("root_count") == 12
        and record.get("requested_calls") == (96 if record.get("allocator") == "uniform_fixed12" else 144)
        for record in eligible_records
    )
    cdiag, tdiag = control["search_diagnostics"], treatment["search_diagnostics"]
    control_compute_ms = float(cdiag["mean_search_ms_per_decision"]) + float(cdiag["mean_root_gen_ms_per_decision"])
    treatment_compute_ms = float(tdiag["mean_search_ms_per_decision"]) + float(tdiag["mean_root_gen_ms_per_decision"])
    compute_ratio = treatment_compute_ms / control_compute_ms if control_compute_ms > 0 else None
    compute_gate = compute_ratio is not None and 0.90 <= compute_ratio <= 1.10
    screen_gate = mean > -40 and exact_calls_gate and compute_gate and cap_gap <= .05
    signal = bool(args.phase == "confirm" and mean >= 8 and interval and interval[0] > 0 and exact_calls_gate and compute_gate and cap_gap <= .05)
    return {
        "schema_version": 1,
        "experiment_id": "M-381",
        "phase": args.phase,
        "status": "CONFIRM_SIGNAL" if signal else "SCREEN_OR_CONFIRM_NO_SIGNAL",
        "paired_games": n,
        "paired_mean_spread_delta": mean,
        "paired_bootstrap_95": interval,
        "bootstrap_seed": 3810001 if interval else None,
        "cap_hit_fraction": {"control": control_caps, "treatment": treatment_caps, "absolute_gap": cap_gap},
        "all_eligible_decisions_exact_root_call_schedule": exact_calls_gate,
        "elapsed_compute_ms_per_decision": {
            "control_search_plus_root_generation": control_compute_ms,
            "treatment_search_plus_root_generation": treatment_compute_ms,
            "treatment_control_ratio": compute_ratio,
            "parity_gate_pass": compute_gate,
        },
        "screen_continuation_gate_pass": screen_gate if args.phase == "screen" else None,
        "eligible_depth2_decisions": len(eligible_records),
        "ineligible_low_root_decisions": len(ineligible_records),
        "control_exact_endgame_solves": int(control.get("search_diagnostics", {}).get("exact_endgame_solves_total", 0)),
        "treatment_exact_endgame_solves": int(treatment.get("search_diagnostics", {}).get("exact_endgame_solves_total", 0)),
        "paired_spreads": pairs,
        "input_hashes": {
            "control_panel": digest(args.control),
            "treatment_panel": digest(args.treatment),
            "control_integrity": digest(args.control_integrity),
            "treatment_integrity": digest(args.treatment_integrity),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("screen", "confirm"), required=True)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--treatment", type=Path, required=True)
    parser.add_argument("--control-integrity", type=Path, required=True)
    parser.add_argument("--treatment-integrity", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
