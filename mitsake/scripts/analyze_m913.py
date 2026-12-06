"""One-shot integrity-gated cluster analysis for the M913 six-ply screen."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import scipy.stats

REPO = Path(__file__).resolve().parents[2]
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
EXPERIMENT = EXPERIMENTS / "M-913"
DATA = EXPERIMENT / "data"
PROGRESS = EXPERIMENT / "progress.jsonl"
RESERVATION = EXPERIMENTS / "M-913_seed_reservation.json"
SEEDS = list(range(20297672, 20297684))
CONTROL = "fixed_depth2_parallel12x8"
TREATMENT = "adaptive6_parallel12x8"
ARMS = (CONTROL, TREATMENT)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def interval(values: list[float], *, one_sided: bool = False) -> dict:
    n = len(values)
    mean = sum(values) / n
    sd = float(scipy.stats.tstd(values))
    se = sd / math.sqrt(n)
    q = float(scipy.stats.t.ppf(0.95 if one_sided else 0.975, n - 1))
    return {"n": n, "mean": mean, "sd": sd, "se": se,
            "lower": mean - q * se, "upper": mean + q * se,
            "confidence": 0.95, "one_sided": one_sided, "df": n - 1}


def main() -> None:
    if (EXPERIMENT / "analysis.json").exists() or (EXPERIMENT / "results.md").exists():
        raise FileExistsError("refusing to overwrite M913 one-shot analysis")
    reservation = json.loads(RESERVATION.read_text())
    progress = [json.loads(line) for line in PROGRESS.read_text().splitlines() if line]
    if (reservation.get("status") != "COMPLETE_UNANALYZED"
            or reservation.get("outcome_analysis_performed") is not False
            or reservation.get("cluster_seeds") != SEEDS
            or reservation.get("invoked_seeds") != SEEDS
            or [row.get("seed") for row in progress] != SEEDS
            or any(row.get("status") != "INTEGRITY_PASS" or not row.get("integrity_only")
                   or not row.get("initial_state_pairing_valid")
                   or not row.get("initial_root_lists_match")
                   or row.get("common_initial_root_states", 0) < 1 for row in progress)):
        raise RuntimeError("M913 integrity closure incomplete; outcome analysis prohibited")

    per_arm = {arm: [] for arm in ARMS}
    clusters = []
    raw_hashes = {}
    dispatch = {arm: {"depth2": 0, "depth6": 0, "eligible": 0} for arm in ARMS}
    for seed in SEEDS:
        rows = {}
        for arm in ARMS:
            folder = DATA / str(seed) / arm
            panel = json.loads((folder / "panel.json").read_text())
            turns = [json.loads(line) for line in (folder / "turns.jsonl").read_text().splitlines() if line]
            games = panel.get("games_detail", [])
            assert len(games) == 2 and all(not g.get("truncated") for g in games)
            assert sorted(g["agent_a_starts"] for g in games) == [False, True]
            assert all(g["seed"] == seed for g in games)
            search_turns = [row for row in turns if row.get("agent_id") == "search"]
            for row in search_turns:
                trace = row.get("search_decision_diagnostics") or {}
                if trace.get("schema") != "native-depth2-root-work-v1":
                    continue
                unseen = trace.get("tiles_unseen")
                depth = trace.get("rollout_depth_used")
                if unseen is not None and depth in (2, 6):
                    dispatch[arm][f"depth{depth}"] += 1
                    if 9 <= unseen <= 14:
                        dispatch[arm]["eligible"] += 1
            game_rows = []
            for game in games:
                thought_ms = sum(game.get("full_decision_wall_ms_by_decision", []))
                game_rows.append({"spread": game["spread_search"],
                                  "outcome": "win" if game["spread_search"] > 0 else
                                             "loss" if game["spread_search"] < 0 else "draw",
                                  "thinking_wall_ms": thought_ms,
                                  "game_wall_seconds": game["wall_seconds"],
                                  "search_decisions": game["search_decisions"],
                                  "depth2_trials_full": game["depth2_trials_full"],
                                  "depth2_trials_fallback_depth1": game["depth2_trials_fallback_depth1"],
                                  "depth2_cap_hits": game["depth2_cap_hits"]})
            rows[arm] = {"seed": seed, "arm": arm, "games": game_rows,
                         "mean_spread": sum(g["spread"] for g in game_rows) / 2,
                         "mean_thinking_wall_ms": sum(g["thinking_wall_ms"] for g in game_rows) / 2,
                         "mean_game_wall_seconds": sum(g["game_wall_seconds"] for g in game_rows) / 2}
            per_arm[arm].append(rows[arm])
            for name in ("panel.json", "turns.jsonl", "helper_trace.jsonl", "process_record.json",
                         "command.json", "stdout.log", "stderr.log"):
                raw_hashes[str((folder / name).relative_to(EXPERIMENT))] = sha256(folder / name)
        clusters.append({"seed": seed,
                         "paired_spread_delta": rows[TREATMENT]["mean_spread"] - rows[CONTROL]["mean_spread"],
                         "treatment_control_thinking_ratio": rows[TREATMENT]["mean_thinking_wall_ms"] /
                             rows[CONTROL]["mean_thinking_wall_ms"]})

    paired = interval([c["paired_spread_delta"] for c in clusters])
    abs_control = interval([r["mean_spread"] for r in per_arm[CONTROL]])
    abs_treatment = interval([r["mean_spread"] for r in per_arm[TREATMENT]])
    time_logs = [math.log(c["treatment_control_thinking_ratio"]) for c in clusters]
    time_ratio_upper = math.exp(interval(time_logs, one_sided=True)["upper"])
    gates = {
        "paired_spread_mean_at_least_plus8_and_95ci_lower_above_zero":
            paired["mean"] >= 8 and paired["lower"] > 0,
        "treatment_absolute_mean_at_least_plus10_and_95ci_lower_above_zero":
            abs_treatment["mean"] >= 10 and abs_treatment["lower"] > 0,
        "thinking_time_ratio_one_sided95_upper_at_most_1_10": time_ratio_upper <= 1.10,
        "all_12_clusters_integrity_pass": True,
        "promotion_allowed": False,
    }
    result = {"experiment_id": "M-913", "clusters": clusters,
              "paired_spread_delta": paired, "absolute_spread": {CONTROL: abs_control, TREATMENT: abs_treatment},
              "treatment_control_thinking_time_ratio_geomean": math.exp(sum(time_logs) / len(time_logs)),
              "treatment_control_thinking_time_ratio_one_sided95_upper": time_ratio_upper,
              "arm_summaries": {arm: {"mean_spread_per_game": sum(r["mean_spread"] for r in per_arm[arm]) / len(SEEDS),
                                        "mean_thinking_wall_ms_per_game": sum(r["mean_thinking_wall_ms"] for r in per_arm[arm]) / len(SEEDS),
                                        "mean_game_wall_seconds": sum(r["mean_game_wall_seconds"] for r in per_arm[arm]) / len(SEEDS),
                                        "wins": sum(g["outcome"] == "win" for r in per_arm[arm] for g in r["games"]),
                                        "draws": sum(g["outcome"] == "draw" for r in per_arm[arm] for g in r["games"]),
                                        "losses": sum(g["outcome"] == "loss" for r in per_arm[arm] for g in r["games"]),
                                        "depth2_trials_full": sum(g["depth2_trials_full"] for r in per_arm[arm] for g in r["games"]),
                                        "depth2_trials_fallback": sum(g["depth2_trials_fallback_depth1"] for r in per_arm[arm] for g in r["games"]),
                                        "depth2_cap_hits": sum(g["depth2_cap_hits"] for r in per_arm[arm] for g in r["games"])} for arm in ARMS},
              "depth_dispatch": dispatch, "gates": gates, "raw_sha256": raw_hashes}
    (EXPERIMENT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    report = ["# M913 results", "", "Fresh 12-cluster exploratory fixed depth-two vs adaptive six-ply screen.", "",
              f"Paired spread delta: {paired['mean']:.2f} points/game (95% CI {paired['lower']:.2f}, {paired['upper']:.2f}).",
              f"Treatment absolute spread: {abs_treatment['mean']:.2f} (95% CI {abs_treatment['lower']:.2f}, {abs_treatment['upper']:.2f}).",
              f"Treatment/control thinking-time ratio: {math.exp(sum(time_logs)/len(time_logs)):.3f}; one-sided 95% upper {time_ratio_upper:.3f}.",
              "", "## Gates", ""]
    report += [f"- {name}: {'PASS' if passed else 'FAIL'}" for name, passed in gates.items()]
    report += ["", "This exploratory screen cannot promote the default or champion. Any positive signal requires independent confirmation."]
    (EXPERIMENT / "results.md").write_text("\n".join(report) + "\n")
    reservation.update({"status": "COMPLETE_ANALYZED", "valid_clusters": len(SEEDS),
                        "outcome_analysis_performed": True, "closed_at_utc": __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),
                        "analysis_disposition": "Exploratory only; no promotion authorized."})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    print(json.dumps({"experiment_id": "M-913", "paired_spread_delta": paired,
                      "treatment_control_thinking_time_ratio_one_sided95_upper": time_ratio_upper,
                      "gates": gates}, indent=2))


if __name__ == "__main__":
    main()
