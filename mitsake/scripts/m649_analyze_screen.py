"""Integrity-gated paired analysis for the frozen M649 EX-182-derived screen."""
from __future__ import annotations

import json
from pathlib import Path
import sys

from scipy.stats import t

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scripts.m649_verify_freeze import verify

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20271223, 20271228))
T_CRIT_DF4_975 = float(t.ppf(0.975, 4))


def analyze_panels(control: dict, treatment: dict) -> dict:
    failures: list[str] = []
    expected = {
        "games": 10,
        "scheduled_games": 10,
        "search_rollout_depth": 2,
        "candidates": 12,
        "trials": 8,
        "search_rollout_depth_ms_cap": 1200.0,
        "search_exact_endgame_tile_threshold": 6,
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_rollout_utility": "legacy",
        "search_candidate_pool": "equity_score_union",
        "search_opponent_rack_model": "uniform",
        "search_depth2_rack_sampling": "uniform",
        "search_depth2_allocator": "uniform",
        "search_clock_policy": "flat",
        "search_depth2_reply_topk": 0,
        "search_depth2_reply_tau": 10.0,
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "seat_swap_pairs": True,
        "search_total_decision_deadline_ms": None,
        "search_decision_deadline_reserve_ms": 0.0,
        "search_cooperative_movegen_deadline": False,
    }
    for arm, panel, reply in (
        ("control", control, "max_score"),
        ("treatment", treatment, "equity_softmax_phase_stream"),
    ):
        for key, value in expected.items():
            if panel.get(key) != value:
                failures.append(f"{arm}.{key}: expected {value!r}, got {panel.get(key)!r}")
        if panel.get("search_reply_eval") != reply:
            failures.append(f"{arm}.search_reply_eval: expected {reply!r}")
        games = panel.get("games_detail", [])
        if len(games) != 10 or panel.get("truncated_games") != 0:
            failures.append(f"{arm}: wrong game count or truncated games")
        keys = [(int(g["seed"]), int(g["index"])) for g in games]
        if len(set(keys)) != 10 or {seed for seed, _ in keys} != SEEDS:
            failures.append(f"{arm}: seed/index coverage mismatch")
        if any(g.get("truncated") or g.get("end_reason") != "playout" for g in games):
            failures.append(f"{arm}: nonterminal or truncated game")
        counts = {seed: sum(1 for s, _ in keys if s == seed) for seed in SEEDS}
        if any(n != 2 for n in counts.values()):
            failures.append(f"{arm}: each seed must have two seat-swapped games")
    if control.get("opponent_version") != treatment.get("opponent_version"):
        failures.append("opponent version differs across arms")
    if failures:
        return {"integrity_passed": False, "failures": failures}

    def keyed(panel: dict) -> dict[tuple[int, int], dict]:
        return {(int(g["seed"]), int(g["index"])): g for g in panel["games_detail"]}

    cgames, tgames = keyed(control), keyed(treatment)
    deltas_by_seed: dict[str, list[float]] = {str(seed): [] for seed in sorted(SEEDS)}
    for key in sorted(cgames):
        c, treatment_game = cgames[key], tgames.get(key)
        if treatment_game is None:
            failures.append(f"missing paired game {key}")
            continue
        if c.get("agent_a_starts") != treatment_game.get("agent_a_starts"):
            failures.append(f"seat assignment mismatch at {key}")
            continue
        deltas_by_seed[str(key[0])].append(
            float(treatment_game["spread_search"]) - float(c["spread_search"])
        )
    if failures:
        return {"integrity_passed": False, "failures": failures}
    clusters = {seed: sum(values) / 2.0 for seed, values in deltas_by_seed.items()}
    combined_wall = float(control["total_wall_seconds"]) + float(treatment["total_wall_seconds"])
    if combined_wall > 3600:
        return {
            "integrity_passed": False,
            "failures": [f"combined panel wall {combined_wall:.3f}s exceeded 3600s"],
        }
    values = list(clusters.values())
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    half = T_CRIT_DF4_975 * (variance / len(values)) ** 0.5
    lo, hi = mean - half, mean + half
    return {
        "integrity_passed": True,
        "seed_cluster_deltas": clusters,
        "mean_treatment_minus_control": mean,
        "paired_t95": [lo, hi],
        "screen_pass": mean >= 8.0 and lo > 0.0,
        "evidence_against": hi <= 0.0,
        "control_mean_spread": float(control["mean_spread"]),
        "treatment_mean_spread": float(treatment["mean_spread"]),
        "control_spread_ci95": control["spread_ci95"],
        "treatment_spread_ci95": treatment["spread_ci95"],
        "combined_wall_seconds": combined_wall,
    }


def main() -> None:
    freeze_failures = verify()
    if freeze_failures:
        result = {"integrity_passed": False, "failures": [f"freeze mismatch: {freeze_failures}"]}
        (EXP / "M-649_screen_analysis.json").write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps(result, indent=2))
        raise SystemExit("M649 frozen input mismatch; no outcome analysis permitted")
    control = json.loads((EXP / "M-649_control_panel.json").read_text(encoding="utf-8"))
    treatment = json.loads((EXP / "M-649_treatment_panel.json").read_text(encoding="utf-8"))
    result = analyze_panels(control, treatment)
    log_failures = []
    for arm in ("control", "treatment"):
        log_path = EXP / f"M-649_{arm}_panel.log"
        log = log_path.read_text(encoding="utf-8", errors="replace").lower()
        matches = {word: log.count(word) for word in ("error", "failed", "failure", "timeout", "panic", "traceback")}
        if any(matches.values()):
            log_failures.append({"arm": arm, "matches": matches})
    if log_failures:
        result = {"integrity_passed": False, "failures": [f"error markers in panel logs: {log_failures}"]}
    (EXP / "M-649_screen_analysis.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
    if not result["integrity_passed"]:
        raise SystemExit("M649 integrity failure; no outcome analysis permitted")


if __name__ == "__main__":
    main()
