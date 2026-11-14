"""Run/analyze M524 equal-Mitsake-clock Macondo budget characterization."""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BASE_SEED = 20269648
GAMES = 20
MASTER_SEED = "4d35323400000000000000000000000000000000000000000000000000000000"
MACONDO_VERSION = "v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M524"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"


def run(cap_seconds: float) -> int:
    output_names = [f"M-524_{arm}.{ext}" for arm in ("control", "treatment")
                    for ext in ("json", "jsonl", "log")] + ["M-524_supervisor.json"]
    existing = [name for name in output_names if (EXP / name).exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M524 outputs: {existing}")
    if not HELPER.is_file() or not (MACONDO_DIR / "macondo.exe").is_file():
        raise FileNotFoundError("pinned Macondo v0.13.9 helper/executable is missing")
    common = [
        sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(BASE_SEED), "--games", str(GAMES),
        "--macondo-dir", str(MACONDO_DIR), "--macondo-opponent", "macondo-simming",
        "--search-trials", "8", "--search-candidates", "12", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "1200", "--search-total-decision-deadline-ms", "1200",
        "--search-decision-deadline-reserve-ms", "300", "--search-warmup-native",
        "--search-exact-endgame-tile-threshold", "6", "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-exact-endgame-keep-completed-action", "--search-exact-endgame-root-order", "0",
    ]
    began = time.monotonic()
    records = []
    status = "COMPLETE"
    for arm, decision_seconds in (("control", 3.0), ("treatment", 1.2)):
        remaining = cap_seconds - (time.monotonic() - began)
        if remaining <= 0:
            status = "COMBINED_CAP_EXPIRED"
            break
        env = os.environ.copy()
        env.update({
            "SCRABBLE_ENGINE": "rust",
            "MACONDO_CGP_BOT_EXE": str(HELPER.resolve()),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "15",
            "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
            "MACONDO_BOT_DECISION_TIMEOUT_SEC": str(decision_seconds),
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
            "EX043_OPPONENT_VERSION": MACONDO_VERSION,
        })
        env.pop("MACONDO_BOT_SEED", None)
        panel, turns, log_path = [EXP / f"M-524_{arm}.{ext}" for ext in ("json", "jsonl", "log")]
        command = common + ["--experiment-id", f"M-524-{arm}",
                            "--json-out", str(panel), "--turn-jsonl-out", str(turns),
                            "--include-search-rack-in-turns"]
        start = time.monotonic()
        with log_path.open("w", encoding="utf-8") as log:
            proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            try:
                code = proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                proc.wait()
                status = "COMBINED_CAP_EXPIRED"
                records.append({"arm": arm, "decision_seconds": decision_seconds,
                                "returncode": None, "elapsed_seconds": time.monotonic() - start})
                break
        records.append({"arm": arm, "decision_seconds": decision_seconds,
                        "returncode": code, "elapsed_seconds": time.monotonic() - start,
                        "panel": str(panel), "turns": str(turns), "log": str(log_path)})
        if code != 0:
            status = "PANEL_FAILED"
            break
    supervisor = {"experiment_id": "M-524", "status": status, "base_seed": BASE_SEED,
                  "games_per_arm": GAMES, "combined_wall_cap_seconds": cap_seconds,
                  "elapsed_seconds": time.monotonic() - began, "master_seed": MASTER_SEED,
                  "helper": str(HELPER), "helper_sha256": __import__("hashlib").sha256(HELPER.read_bytes()).hexdigest(),
                  "sim_threads": 1, "runs": records}
    (EXP / "M-524_supervisor.json").write_text(json.dumps(supervisor, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(supervisor, indent=2))
    return 0 if status == "COMPLETE" else 1


def analyze() -> dict:
    control = json.loads((EXP / "M-524_control.json").read_text(encoding="utf-8"))
    treatment = json.loads((EXP / "M-524_treatment.json").read_text(encoding="utf-8"))
    supervisor = json.loads((EXP / "M-524_supervisor.json").read_text(encoding="utf-8"))
    seeds = list(range(BASE_SEED, BASE_SEED + GAMES))
    assert supervisor["status"] == "COMPLETE"
    assert len(control["games_detail"]) == len(treatment["games_detail"]) == GAMES
    assert control["opponent_version"] == treatment["opponent_version"] == MACONDO_VERSION

    def by_seed(panel: dict) -> dict[int, dict]:
        games = {int(g["seed"]): g for g in panel["games_detail"]}
        assert sorted(games) == seeds
        assert all(not g["truncated"] and g["end_reason"] == "playout" for g in games.values())
        return games

    cg, tg = by_seed(control), by_seed(treatment)
    assert all(cg[s]["agent_a_starts"] == tg[s]["agent_a_starts"] for s in seeds)
    differences = [float(tg[s]["spread_search"]) - float(cg[s]["spread_search"]) for s in seeds]
    mean = statistics.mean(differences)
    half = stats.t.ppf(0.975, GAMES - 1) * stats.sem(differences)
    arms = {}
    valid = True
    for arm, panel, budget in (("control", control, 3.0), ("treatment", treatment, 1.2)):
        turns = [json.loads(line) for line in (EXP / f"M-524_{arm}.jsonl").read_text(encoding="utf-8").splitlines() if line]
        macondo = [float(r["decision_elapsed_ms"]) for r in turns if r["agent_id"] == "macondo-simming"]
        search = [float(r["decision_elapsed_ms"]) for r in turns if r["agent_id"] == "search"]
        overruns = int(panel["search_diagnostics"]["decision_deadline_overrun_count"])
        games = panel["games_detail"]
        median_macondo = statistics.median(macondo)
        if budget == 1.2 and median_macondo > 1500 or budget == 3.0 and median_macondo < 2500:
            valid = False
        if overruns or panel["truncated_games"] or len(games) != GAMES:
            valid = False
        arms[arm] = {
            "mean_spread": statistics.mean(float(g["spread_search"]) for g in games),
            "wins_draws_losses": [int(panel["wins"]), int(panel["draws"]), int(panel["losses"])],
            "macondo_decision_median_ms": median_macondo,
            "macondo_decision_p90_ms": stats.scoreatpercentile(macondo, 90),
            "macondo_decision_max_ms": max(macondo),
            "search_decision_median_ms": statistics.median(search),
            "search_decision_max_ms": max(search),
            "depth2_full_trials": int(panel["search_diagnostics"]["depth2_trials_full_total"]),
            "deadline_overruns": overruns,
            "truncated_games": int(panel["truncated_games"]),
        }
    return {
        "experiment_id": "M-524",
        "status": "VALID_BUDGET_CHARACTERIZATION" if valid else "INVALID_CLOCK_OR_GAME_INTEGRITY",
        "paired_budget_effect_treatment_minus_control": differences,
        "paired_mean": mean,
        "paired_t95_df19": [mean - half, mean + half],
        "paired_signs": [sum(x > 0 for x in differences), sum(x < 0 for x in differences), sum(x == 0 for x in differences)],
        "arms": arms,
        "integrity_valid": valid,
        "supervisor_elapsed_seconds": supervisor["elapsed_seconds"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--analyze", action="store_true")
    parser.add_argument("--cap-seconds", type=float, default=14400)
    args = parser.parse_args()
    if args.analyze:
        result = analyze()
        out = EXP / "M-524_paired_analysis.json"
        out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0
    if args.cap_seconds != 14400:
        parser.error("M524 combined cap is preregistered at 14,400 seconds")
    return run(args.cap_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
