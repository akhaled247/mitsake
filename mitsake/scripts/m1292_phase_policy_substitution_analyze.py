"""Outcome analysis, gated by M1292's independent integrity audit."""
from __future__ import annotations
import hashlib, json, random, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RESULT = EXP / "M1292_phase_policy_substitution.json"
AUDIT = EXP / "M1292_phase_policy_substitution_audit.json"
SUMMARY = EXP / "M1292_phase_policy_substitution_summary.json"

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8-sig"))
    if audit.get("status") != "PASS_INTEGRITY_OUTCOME_BLIND_AUDIT" or audit.get("smoke") is not False:
        raise RuntimeError("outcome analysis blocked: independent integrity audit did not pass")
    if audit.get("result_sha256") != sha(RESULT):
        raise RuntimeError("audited M1292 result changed")
    if SUMMARY.exists():
        raise RuntimeError("refusing to overwrite M1292 summary")
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    rows = result["rows"]
    by = {(r["arm"], int(r["game_index"])): r for r in rows}
    cluster_mp, cluster_spread = [], []
    cluster_time_delta = []
    positive = 0
    for cluster in range(8):
        indices = (2*cluster, 2*cluster+1)
        control = [by[("control", i)] for i in indices]
        hybrid = [by[("hybrid", i)] for i in indices]
        c_mp = statistics.fmean(r["match_points"] for r in control)
        h_mp = statistics.fmean(r["match_points"] for r in hybrid)
        c_sp = statistics.fmean(r["spread"] for r in control)
        h_sp = statistics.fmean(r["spread"] for r in hybrid)
        cluster_mp.append(h_mp-c_mp)
        cluster_spread.append(h_sp-c_sp)
        cluster_time_delta.append(statistics.fmean(r["charged_ms"]["challenger"] for r in hybrid)
                                  - statistics.fmean(r["charged_ms"]["challenger"] for r in control))
        positive += int(h_mp > c_mp)
    rng = random.Random(12920101)
    def boot(values: list[float]) -> list[float]:
        draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                       for _ in range(20_000))
        return [draws[499], draws[19_499]]
    control = [r for r in rows if r["arm"] == "control"]
    hybrid = [r for r in rows if r["arm"] == "hybrid"]
    activations = [int(r["teacher_calls"]) for r in hybrid]
    mp = statistics.fmean(cluster_mp)
    passed = (mp >= 0.10 and positive >= 5 and sum(x >= 3 for x in activations) >= 12)
    payload = {
        "experiment": "M1292", "status": "ANALYZED_AFTER_INDEPENDENT_AUDIT",
        "audit_sha256": sha(AUDIT), "result_sha256": sha(RESULT),
        "control_wdl": {x: sum(r["outcome"] == x for r in control) for x in "WDL"},
        "hybrid_wdl": {x: sum(r["outcome"] == x for r in hybrid) for x in "WDL"},
        "control_match_points": statistics.fmean(r["match_points"] for r in control),
        "hybrid_match_points": statistics.fmean(r["match_points"] for r in hybrid),
        "paired_cluster_mp_delta_hybrid_minus_control": mp,
        "paired_cluster_mp_delta_ci95": boot(cluster_mp),
        "clusters_hybrid_positive": positive,
        "control_mean_spread": statistics.fmean(r["spread"] for r in control),
        "hybrid_mean_spread": statistics.fmean(r["spread"] for r in hybrid),
        "paired_cluster_spread_delta": statistics.fmean(cluster_spread),
        "paired_cluster_spread_ci95": boot(cluster_spread),
        "hybrid_teacher_calls_by_game": activations,
        "games_with_at_least_3_teacher_calls": sum(x >= 3 for x in activations),
        "total_teacher_calls": sum(activations),
        "mean_challenger_game_total_ms_control": statistics.fmean(r["charged_ms"]["challenger"] for r in control),
        "mean_challenger_game_total_ms_hybrid": statistics.fmean(r["charged_ms"]["challenger"] for r in hybrid),
        "mean_opponent_game_total_ms_control": statistics.fmean(r["charged_ms"]["opponent"] for r in control),
        "mean_opponent_game_total_ms_hybrid": statistics.fmean(r["charged_ms"]["opponent"] for r in hybrid),
        "mean_paired_challenger_time_delta_ms": statistics.fmean(cluster_time_delta),
        "registered_screen_gate_passed": passed,
        "bootstrap_seed": 12920101, "bootstrap_resamples": 20_000,
    }
    SUMMARY.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
