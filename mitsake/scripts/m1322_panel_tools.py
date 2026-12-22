"""Blind audits and the preregistered paired-cluster summary for M1322."""
from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
N_BOOT = 20_000

sys.path.insert(0, str(ROOT))
from scripts import m1315_panel_tools as base  # noqa: E402


def require_config(stem: str, candidate: bool) -> dict:
    path = base.files(stem)["panel"]
    panel = json.loads(path.read_text(encoding="utf-8-sig"))
    expected = {
        "search_skip_sole_feasible_guarded_rollout": candidate,
        "candidates": 6, "trials": 4, "search_rollout_depth": 1,
        "search_candidate_pool": "equity", "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 20.0, "search_workers": 4,
        "siu_threads": 4, "siu_movetime_ms": 2000,
        "opponent_version": "macondo-zig-v1.0.8+NWL23",
        "search_reject_score_sacrifice_override": True,
    }
    errors = [f"panel {key}: expected {value!r}, got {panel.get(key)!r}"
              for key, value in expected.items() if panel.get(key) != value]
    if errors:
        raise SystemExit("configuration identity failed: " + "; ".join(errors))
    return panel


def audit(stem: str, candidate: bool, base_seed: int, clusters: int) -> None:
    require_config(stem, candidate)
    result = base.audit(stem, base_seed, clusters, None)
    if result.get("stage") != "integrity_pass":
        raise SystemExit(f"blind replay audit failed for {stem}")


def boot_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    boots = [statistics.fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(N_BOOT)]
    boots.sort()
    return [boots[int(0.025 * (N_BOOT - 1))], boots[int(0.975 * (N_BOOT - 1))]]


def match_points(spread: float) -> float:
    return 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0


def analyze(control_stem: str, candidate_stem: str, base_seed: int, clusters: int) -> dict:
    control, ct = base.audited_inputs(control_stem)
    candidate, xt = base.audited_inputs(candidate_stem)
    require_config(control_stem, False)
    require_config(candidate_stem, True)

    def by_seed(panel: dict) -> dict[int, list[dict]]:
        grouped: dict[int, list[dict]] = {}
        for row in panel["games_detail"]:
            grouped.setdefault(int(row["seed"]), []).append(row)
        return grouped

    cg, xg = by_seed(control), by_seed(candidate)
    seeds = [base_seed + i for i in range(clusters)]
    if set(cg) != set(seeds) or set(xg) != set(seeds):
        raise SystemExit("arm seed coverage mismatch")
    if any(len(rows) != 2 for rows in (*cg.values(), *xg.values())):
        raise SystemExit("each cluster must contain exactly two seat-swapped games")

    def event_totals(events: list[dict], agent_id: str) -> dict[int, float]:
        totals = {seed: 0.0 for seed in seeds}
        for event in events:
            if event.get("agent_id") == agent_id:
                totals[int(event["seed"])] += float(event["decision_elapsed_ms"])
        return totals

    ctime, xtime = event_totals(ct, "search"), event_totals(xt, "search")
    cmac, xmac = event_totals(ct, "macondo-zig-auto"), event_totals(xt, "macondo-zig-auto")
    dtime, dmac, dmp, dspread = [], [], [], []
    for seed in seeds:
        crows, xrows = cg[seed], xg[seed]
        dtime.append(xtime[seed] - ctime[seed])
        dmac.append(xmac[seed] - cmac[seed])
        dmp.append(statistics.fmean(match_points(float(r["spread_search"])) for r in xrows)
                   - statistics.fmean(match_points(float(r["spread_search"])) for r in crows))
        dspread.append(statistics.fmean(float(r["spread_search"]) for r in xrows)
                       - statistics.fmean(float(r["spread_search"]) for r in crows))

    def choices(events: list[dict]) -> dict[str, str]:
        out = {}
        for event in events:
            if event.get("agent_id") != "search":
                continue
            key, move = base.state_key(event), event.get("move_before")
            if key is not None and isinstance(move, dict):
                signature = base.action_key(move)
                if key in out and out[key] != signature:
                    raise SystemExit("one public state maps to multiple actions in an arm")
                out[key] = signature
        return out

    cc, xc = choices(ct), choices(xt)
    shared = set(cc) & set(xc)
    changed = sum(cc[key] != xc[key] for key in shared)
    def simulations_by_state(events: list[dict]) -> dict[str, int]:
        out = {}
        for event in events:
            if event.get("agent_id") != "search":
                continue
            key = base.state_key(event)
            if key is not None:
                if "search_completed_simulations" not in event:
                    raise SystemExit("turn telemetry lacks completed simulation count")
                out[key] = int(event["search_completed_simulations"])
        return out
    csim, xsim = simulations_by_state(ct), simulations_by_state(xt)
    paired_skip_activations = sum(xsim[k] == 0 and csim[k] == 24 for k in set(csim) & set(xsim))
    def outcome_counts(panel: dict) -> dict[str, int]:
        counts = {"wins": 0, "draws": 0, "losses": 0}
        for row in panel["games_detail"]:
            spread = float(row["spread_search"])
            counts["wins" if spread > 0 else "draws" if spread == 0 else "losses"] += 1
        return counts

    def simulation_census(events: list[dict]) -> dict:
        counts = [int(e["search_completed_simulations"]) for e in events
                  if e.get("agent_id") == "search"]
        return {"search_decisions": len(counts), "zero_simulation_decisions": counts.count(0),
                "full_24_simulation_decisions": counts.count(24),
                "other_simulation_counts": sum(v not in (0, 24) for v in counts)}

    ctotal, xtotal = sum(ctime.values()), sum(xtime.values())
    payload = {
        "experiment": "M1322", "status": "ANALYZED_AFTER_BOTH_BLIND_AUDITS",
        "clusters": clusters, "games_per_arm": clusters * 2,
        "candidate_minus_control_game_total_search_ms_mean": statistics.fmean(dtime),
        "candidate_minus_control_game_total_search_ms_ci95": boot_ci(dtime, 132201),
        "control_search_ms_total": ctotal, "candidate_search_ms_total": xtotal,
        "candidate_search_time_reduction_fraction": (ctotal - xtotal) / ctotal if ctotal else None,
        "candidate_minus_control_macondo_ms_mean": statistics.fmean(dmac),
        "candidate_minus_control_match_points_mean": statistics.fmean(dmp),
        "candidate_minus_control_match_points_ci95": boot_ci(dmp, 132202),
        "candidate_minus_control_spread_mean": statistics.fmean(dspread),
        "candidate_minus_control_spread_ci95": boot_ci(dspread, 132203),
        "control_wdl": outcome_counts(control), "candidate_wdl": outcome_counts(candidate),
        "shared_public_action_states": len(shared), "changed_actions": changed,
        "candidate_simulation_census": simulation_census(xt),
        "control_simulation_census": simulation_census(ct),
        "paired_zero_vs_24_simulation_activation_states": paired_skip_activations,
        "bootstrap_resamples": N_BOOT, "bootstrap_seed_time": 132201,
    }
    out = EXP / "M1322_summary.json"
    if out.exists():
        raise SystemExit(f"refusing summary overwrite: {out}")
    out.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return payload


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "audit" and len(sys.argv) == 6:
        audit(sys.argv[2], sys.argv[3].lower() == "true", int(sys.argv[4]), int(sys.argv[5]))
    elif len(sys.argv) >= 2 and sys.argv[1] == "analyze" and len(sys.argv) == 6:
        analyze(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    else:
        raise SystemExit("usage: m1322_panel_tools.py audit STEM CANDIDATE_BOOL BASE CLUSTERS | analyze CONTROL CANDIDATE BASE CLUSTERS")
