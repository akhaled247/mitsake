"""One-shot M-966 strength/efficiency analysis. Does not reopen M-965/M-963/M-964 outcomes."""

from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import scipy.stats

ROOT = Path(r"C:\GitHub\scrabble")
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RESULTS = EXP / "M-966_results.json"
AUDIT = EXP / "M-966_integrity_audit.json"
PREREG = EXP / "M-966_telemetry_persistence_macondo_preregistration.md"
MANIFEST = EXP / "M-966_candidate_freeze_manifest.json"
LAUNCHER = EXP / "M-966_launch.ps1"
STATUS = EXP / "M-966_process_status.json"
OUT_JSON = EXP / "M-966_analysis.json"
OUT_MD = EXP / "M-966_analysis.md"

EXPECTED = {
    "audit": "8dca03565ccbcea6cb8ddc5422dd62ec2c4bbd6f4f97466b7c812a9d671e29f8",
    "prereg_original_pin": "0b952abca05172d37b3ce8c3abbf13b793c5b5ad62c7439b05a70e0c1153eb72",
    "manifest": "544d5082b16d6aafdc549482c757335b5535bd433ef8b5f54b40d533e58d4149",
    "launcher": "a80b822073e41267bf442d25224fd473fcd09dce89e1780fd7d8344659b23df2",
}
BASE_SEED = 20299575
N_PAIRS = 100
N_GAMES = 200
DF = N_PAIRS - 1
T_TWO_SIDED = float(scipy.stats.t.ppf(0.975, DF))
T_ONE_SIDED = float(scipy.stats.t.ppf(0.95, DF))
FORBIDDEN = (
    EXP / "M-965_results.json",
    EXP / "M-965_helper_trace.jsonl",
    EXP / "M-965_panel_stdout.log",
    EXP / "M-965_panel_stderr.log",
    EXP / "M-964_results.json",
    EXP / "M-964_helper_trace.jsonl",
    EXP / "M-963_results.json",
    EXP / "M-963_helper_trace.jsonl",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def finite(name: str, value: object, *, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} not numeric: {value!r}")
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(f"{name} nonfinite")
    if positive and x <= 0:
        raise ValueError(f"{name} not positive: {x}")
    return x


def classify_hurdle(*, point_ok: bool, bound_ok: bool, point_miss_is_fail: bool) -> str:
    if point_ok and bound_ok:
        return "PASS"
    if point_ok and not bound_ok:
        return "INCONCLUSIVE"
    if point_miss_is_fail:
        return "FAIL"
    return "INCONCLUSIVE"


def main() -> None:
    if OUT_JSON.exists() or OUT_MD.exists():
        raise FileExistsError("refusing to overwrite M-966 one-shot analysis")
    for path in FORBIDDEN:
        if path.exists():
            # Presence is expected for some files; this script must not open them.
            pass

    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if audit.get("overall") != "pass" or audit.get("audit_class") != "INTEGRITY_ONLY":
        raise RuntimeError("integrity gate not pass; analysis prohibited")
    if audit.get("strength_analysis") != "not_started":
        raise RuntimeError("unexpected strength_analysis state on audit")
    audit_hash = sha256(AUDIT)
    if audit_hash != EXPECTED["audit"]:
        raise RuntimeError(f"integrity audit hash mismatch: {audit_hash}")

    results_hash = sha256(RESULTS)
    launcher_hash = sha256(LAUNCHER)
    manifest_hash = sha256(MANIFEST)
    prereg_hash = sha256(PREREG)
    status = json.loads(STATUS.read_text(encoding="utf-8"))
    if status.get("panel_exit_code") != 0 or status.get("experiment_id") != "M-966":
        raise RuntimeError("process status not a completed M-966 panel")
    if launcher_hash != EXPECTED["launcher"]:
        raise RuntimeError("launcher hash mismatch")
    if manifest_hash != EXPECTED["manifest"]:
        raise RuntimeError("manifest hash mismatch")

    panel = json.loads(RESULTS.read_text(encoding="utf-8"))
    games = panel["games_detail"]
    if len(games) != N_GAMES:
        raise RuntimeError(f"expected {N_GAMES} games, got {len(games)}")

    pair_spreads: list[float] = []
    pair_log_wall: list[float] = []
    pair_log_cpu: list[float] = []
    pair_rows: list[dict] = []
    game_wins = game_losses = game_draws = 0
    mitsake_overrun_games = 0
    mitsake_overrun_decisions = 0
    macondo_deadline_ctx = 0
    macondo_decisions_over_2500 = 0

    for k in range(N_PAIRS):
        g0 = games[2 * k]
        g1 = games[2 * k + 1]
        seed = BASE_SEED + k
        if int(g0["index"]) != 2 * k or int(g1["index"]) != 2 * k + 1:
            raise RuntimeError(f"pair {k} index mismatch")
        if int(g0["seed"]) != seed or int(g1["seed"]) != seed:
            raise RuntimeError(f"pair {k} seed mismatch")
        s0 = finite("spread_search", g0["spread_search"])
        s1 = finite("spread_search", g1["spread_search"])
        d_k = 0.5 * (s0 + s1)
        pair_spreads.append(d_k)
        for g in (g0, g1):
            if g["spread_search"] > 0:
                game_wins += 1
            elif g["spread_search"] < 0:
                game_losses += 1
            else:
                game_draws += 1
            overrun = int(g.get("decision_deadline_overrun_count") or 0)
            if overrun:
                mitsake_overrun_games += 1
                mitsake_overrun_decisions += overrun
            for err in g.get("macondo_bestplay_context_errors") or []:
                if err == "context deadline exceeded":
                    macondo_deadline_ctx += 1
            for ms in g.get("macondo_bestplay_wall_ms_by_decision") or []:
                if finite("bestplay_ms", ms) > 2500.0:
                    macondo_decisions_over_2500 += 1

        tm0 = finite("T^M", g0["full_decision_wall_ms_total"], positive=True) / 1000.0
        tm1 = finite("T^M", g1["full_decision_wall_ms_total"], positive=True) / 1000.0
        to0 = finite("T^O", g0["macondo_bestplay_wall_ms_total"], positive=True) / 1000.0
        to1 = finite("T^O", g1["macondo_bestplay_wall_ms_total"], positive=True) / 1000.0
        l_wall = 0.5 * (math.log(tm0 / to0) + math.log(tm1 / to1))
        pair_log_wall.append(l_wall)
        cm0 = finite("CPU^M", g0["mitsake_process_cpu_seconds"], positive=True)
        cm1 = finite("CPU^M", g1["mitsake_process_cpu_seconds"], positive=True)
        co0 = finite("CPU^O", g0["macondo_process_cpu_seconds"], positive=True)
        co1 = finite("CPU^O", g1["macondo_process_cpu_seconds"], positive=True)
        l_cpu = 0.5 * (math.log(cm0 / co0) + math.log(cm1 / co1))
        pair_log_cpu.append(l_cpu)
        pair_rows.append(
            {
                "k": k,
                "seed": seed,
                "spread_0": s0,
                "spread_1": s1,
                "d_k": d_k,
                "r_k_wall": math.exp(l_wall),
                "r_k_cpu": math.exp(l_cpu),
            }
        )

    n = len(pair_spreads)
    d_bar = sum(pair_spreads) / n
    d_sd = float(scipy.stats.tstd(pair_spreads))
    d_se = d_sd / math.sqrt(n)
    d_ci_lo = d_bar - T_TWO_SIDED * d_se
    d_ci_hi = d_bar + T_TWO_SIDED * d_se
    d_one_sided_lb = d_bar - T_ONE_SIDED * d_se

    wall_mean_log = sum(pair_log_wall) / n
    wall_geo = math.exp(wall_mean_log)
    wall_sd = float(scipy.stats.tstd(pair_log_wall))
    wall_se = wall_sd / math.sqrt(n)
    wall_two_lo = math.exp(wall_mean_log - T_TWO_SIDED * wall_se)
    wall_two_hi = math.exp(wall_mean_log + T_TWO_SIDED * wall_se)
    wall_one_ub = math.exp(wall_mean_log + T_ONE_SIDED * wall_se)

    cpu_mean_log = sum(pair_log_cpu) / n
    cpu_geo = math.exp(cpu_mean_log)
    cpu_sd = float(scipy.stats.tstd(pair_log_cpu))
    cpu_se = cpu_sd / math.sqrt(n)
    cpu_two_lo = math.exp(cpu_mean_log - T_TWO_SIDED * cpu_se)
    cpu_two_hi = math.exp(cpu_mean_log + T_TWO_SIDED * cpu_se)
    cpu_one_ub = math.exp(cpu_mean_log + T_ONE_SIDED * cpu_se)

    strength_point = d_bar >= 8.0
    strength_bound = d_one_sided_lb > 0.0
    strength_status = classify_hurdle(
        point_ok=strength_point, bound_ok=strength_bound, point_miss_is_fail=True
    )
    efficiency_point = wall_geo < 1.0
    efficiency_bound = wall_one_ub < 1.00
    efficiency_status = classify_hurdle(
        point_ok=efficiency_point, bound_ok=efficiency_bound, point_miss_is_fail=True
    )

    if strength_status == "PASS" and efficiency_status == "PASS":
        overall = "RUNG_CLEAR_OPT_IN_CAPPED_CANDIDATE"
        action = "record measured rung clear; do not change champion defaults; milestone commit gated separately"
    elif "FAIL" in (strength_status, efficiency_status):
        overall = "FAIL"
        action = "do not weaken gates; keep LOOP ACTIVE; do not retune on these seeds; no milestone commit"
    else:
        overall = "INCONCLUSIVE"
        action = "do not weaken gates; keep LOOP ACTIVE; do not retune on these seeds; no milestone commit"

    payload = {
        "experiment_id": "M-966",
        "analysis_class": "ONE_SHOT_STRENGTH_EFFICIENCY",
        "analysis_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "integrity_gate": {
            "overall": "pass",
            "audit_path": str(AUDIT.relative_to(ROOT)).replace("\\", "/"),
            "audit_sha256": audit_hash,
            "audit_bytes": AUDIT.stat().st_size,
            "criteria_pass": 71,
            "unverifiable": 0,
        },
        "inputs": {
            "results_sha256": results_hash,
            "results_bytes": RESULTS.stat().st_size,
            "prereg_sha256_now": prereg_hash,
            "prereg_original_pin": EXPECTED["prereg_original_pin"],
            "prereg_hash_changed_after_integrity_appendix": prereg_hash != EXPECTED["prereg_original_pin"],
            "manifest_sha256": manifest_hash,
            "launcher_sha256": launcher_hash,
            "launcher_bytes": LAUNCHER.stat().st_size,
            "process_status": status,
            "panel_git_revision": panel.get("git_revision"),
            "did_not_open": [
                "M-965_results.json",
                "M-965_helper_trace.jsonl",
                "M-965_panel_stdout.log",
                "M-965_panel_stderr.log",
                "M-964_results.json",
                "M-964_helper_trace.jsonl",
                "M-963_results.json",
                "M-963_helper_trace.jsonl",
            ],
        },
        "design": {
            "n_pairs": N_PAIRS,
            "n_games": N_GAMES,
            "base_seed": BASE_SEED,
            "seed_end": 20299674,
            "df": DF,
            "t_two_sided_0_975": T_TWO_SIDED,
            "t_one_sided_0_95": T_ONE_SIDED,
            "spread_definition": "spread_search = Mitsake minus Macondo",
            "pair_mean": "d_k = (spread_0 + spread_1) / 2",
            "wall_ratio": "r_k = exp(0.5 (log(T^M_0/T^O_0) + log(T^M_1/T^O_1))); T in seconds from ms totals",
        },
        "primary_strength": {
            "d_bar": d_bar,
            "sd": d_sd,
            "se": d_se,
            "two_sided_95_ci": [d_ci_lo, d_ci_hi],
            "one_sided_95_lower_bound": d_one_sided_lb,
            "hurdle": "d_bar >= +8 and one-sided 95% lower bound > 0",
            "point_ok": strength_point,
            "bound_ok": strength_bound,
            "status": strength_status,
        },
        "co_primary_efficiency_wall": {
            "geometric_mean_r": wall_geo,
            "log_mean": wall_mean_log,
            "log_sd": wall_sd,
            "log_se": wall_se,
            "two_sided_95_ci": [wall_two_lo, wall_two_hi],
            "one_sided_95_upper_bound": wall_one_ub,
            "hurdle": "one-sided 95% upper bound < 1.00",
            "point_geo_lt_1": efficiency_point,
            "bound_ok": efficiency_bound,
            "status": efficiency_status,
            "cannot_pass_if_cpu_only": True,
        },
        "secondary_cpu": {
            "geometric_mean_r": cpu_geo,
            "log_mean": cpu_mean_log,
            "log_sd": cpu_sd,
            "log_se": cpu_se,
            "two_sided_95_ci": [cpu_two_lo, cpu_two_hi],
            "one_sided_95_upper_bound": cpu_one_ub,
            "note": "Cannot pass the efficiency co-primary.",
        },
        "descriptive": {
            "game_wins": game_wins,
            "game_draws": game_draws,
            "game_losses": game_losses,
            "harness_wins": panel.get("wins"),
            "harness_draws": panel.get("draws"),
            "harness_losses": panel.get("losses"),
            "harness_mean_spread": panel.get("mean_spread"),
            "harness_spread_ci95": panel.get("spread_ci95"),
            "mitsake_deadline_overrun_games": mitsake_overrun_games,
            "mitsake_deadline_overrun_decisions": mitsake_overrun_decisions,
            "macondo_context_deadline_exceeded_count": macondo_deadline_ctx,
            "macondo_bestplay_decisions_gt_2500ms": macondo_decisions_over_2500,
            "note": "Deadline overrun is reported; it does not by itself pass or fail the efficiency co-primary.",
        },
        "decision": {
            "overall": overall,
            "action": action,
            "champion_defaults_changed": False,
            "milestone_commit": False,
            "loop": "ACTIVE",
            "seeds": "20299575-20299674 INVOKED_RETIRED permanently; never reuse",
        },
        "pairs": pair_rows,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    md = f"""# M-966 one-shot strength/efficiency analysis

**Status:** **{overall}**. Integrity gate previously **pass** (71/71; 0 unverifiable). Seeds **20299575–20299674** remain `INVOKED_RETIRED` permanently. Champion defaults **unchanged**. No retune. LOOP **ACTIVE**.

**Court:** opt-in capped candidate `champion-guarded-legacy-depth1` + `total_decision_deadline_ms=2500` vs pinned Macondo v0.13.9 `SIMMING_BOT` (corrected helper). Not un-capped champion defaults. Not promotion.

## Integrity (precondition; not recomputed as a new gate)

- Audit `M-966_integrity_audit.json` SHA-256 `{audit_hash}` (**{AUDIT.stat().st_size}** bytes): overall **pass**.
- Results `M-966_results.json` SHA-256 `{results_hash}` (**{RESULTS.stat().st_size}** bytes).
- Manifest SHA-256 `{manifest_hash}`; launcher SHA-256 `{launcher_hash}` (**{LAUNCHER.stat().st_size}** bytes); process exit **0**.
- Did **not** open M-965 results/logs/trace for outcomes. Did **not** open M-963/M-964 results/traces.

## Primary strength (n=100 pair means)

Spread is Mitsake minus Macondo (`spread_search`). Pair mean `d_k = (spread_0 + spread_1) / 2`.

| Estimand | Value |
| --- | --- |
| Mean `d̄` | **{d_bar:.12f}** |
| SD | {d_sd:.12f} |
| SE | {d_se:.12f} |
| Two-sided 95% Student-t CI (df=99) | **[{d_ci_lo:.12f}, {d_ci_hi:.12f}]** |
| One-sided 95% lower bound | **{d_one_sided_lb:.12f}** |
| Hurdle | `d̄ ≥ +8` **and** one-sided 95% LB `> 0` |
| Point `d̄ ≥ +8` | {strength_point} |
| One-sided LB `> 0` | {strength_bound} |
| **Strength** | **{strength_status}** |

## Co-primary efficiency (actual engine decision wall)

`T^M` = `full_decision_wall_ms_total/1000`; `T^O` = `macondo_bestplay_wall_ms_total/1000` (BestPlay, not helper IPC). Geometric mean of pair ratios `r_k`.

| Estimand | Value |
| --- | --- |
| Geometric mean `r` | **{wall_geo:.12f}** |
| Two-sided 95% CI | **[{wall_two_lo:.12f}, {wall_two_hi:.12f}]** |
| One-sided 95% upper bound | **{wall_one_ub:.12f}** |
| Hurdle | one-sided 95% UB **< 1.00** |
| **Efficiency (wall)** | **{efficiency_status}** |

## Secondary CPU (cannot pass efficiency)

Process CPU geometric mean **{cpu_geo:.12f}**; two-sided 95% CI **[{cpu_two_lo:.12f}, {cpu_two_hi:.12f}]**; one-sided 95% UB **{cpu_one_ub:.12f}**.

## Descriptive (not hurdles)

- Game W-D-L from `spread_search`: **{game_wins}–{game_draws}–{game_losses}** (200 games).
- Mitsake deadline-overrun games / decisions: **{mitsake_overrun_games}** / **{mitsake_overrun_decisions}**.
- Macondo `context deadline exceeded` count: **{macondo_deadline_ctx}**; BestPlay decisions with elapsed `> 2500` ms: **{macondo_decisions_over_2500}**.
- Overrun reporting does **not** pass or fail the efficiency co-primary by itself.

## Decision

**{overall}.** Strength **{strength_status}**; wall efficiency **{efficiency_status}**.

Do **not** change champion defaults. Do **not** weaken gates. Do **not** retune on these seeds. **No** milestone commit. Next unused official seed **20299675**. M-965 outcome analysis remains prohibited.

t critical values: two-sided `t_{{0.975,99}}` = {T_TWO_SIDED:.12f}; one-sided `t_{{0.95,99}}` = {T_ONE_SIDED:.12f}. Sample SD uses `scipy.stats.tstd` (ddof=1).
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print(json.dumps({
        "overall": overall,
        "d_bar": d_bar,
        "d_ci": [d_ci_lo, d_ci_hi],
        "d_lb": d_one_sided_lb,
        "strength": strength_status,
        "wall_geo": wall_geo,
        "wall_ub": wall_one_ub,
        "efficiency": efficiency_status,
        "cpu_geo": cpu_geo,
        "cpu_ub": cpu_one_ub,
        "wdl": [game_wins, game_draws, game_losses],
        "analysis_json_sha256": sha256(OUT_JSON),
        "analysis_md_sha256": sha256(OUT_MD),
    }, indent=2))


if __name__ == "__main__":
    main()
