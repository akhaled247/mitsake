"""Fresh paired Macondo screen comparing 1.2s and 3s Mitsake clocks."""

from __future__ import annotations

import hashlib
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
BASE_SEED = 20_269_668
PAIRS = 10
MACONDO_CONTEXT_SECONDS = 3.0
MASTER_SEED = "4d35323700000000000000000000000000000000000000000000000000000000"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
MACONDO_VERSION = "v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M527"


def run() -> int:
    artifacts = [EXP / f"M-527_{arm}.{ext}" for arm in ("control", "treatment")
                 for ext in ("json", "jsonl", "log")]
    artifacts += [EXP / "M-527_supervisor.json", EXP / "M-527_results.json",
                  EXP / "M-527_results.md"]
    existing = [path for path in artifacts if path.exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M527 artifacts: {existing}")
    if not HELPER.is_file() or not (MACONDO_DIR / "macondo.exe").is_file():
        raise FileNotFoundError("pinned Macondo v0.13.9 helper/executable is missing")

    common = [
        sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(BASE_SEED), "--games", str(PAIRS),
        "--macondo-dir", str(MACONDO_DIR), "--macondo-opponent", "macondo-simming",
        "--search-trials", "8", "--search-candidates", "12", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "PLACEHOLDER_CAP", "--search-total-decision-deadline-ms", "PLACEHOLDER",
        "--search-decision-deadline-reserve-ms", "PLACEHOLDER", "--search-warmup-native",
        "--search-exact-endgame-tile-threshold", "6", "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-exact-endgame-keep-completed-action", "--search-exact-endgame-root-order", "0",
    ]
    started = time.monotonic()
    records = []
    status = "COMPLETE"
    for arm, deadline_ms, reserve_ms in (("control", 1200.0, 300.0), ("treatment", 3000.0, 750.0)):
        remaining = 7200.0 - (time.monotonic() - started)
        if remaining <= 0:
            status = "WALL_CAP_EXPIRED"
            break
        args = common.copy()
        cap_index = args.index("PLACEHOLDER_CAP")
        args[cap_index] = str(deadline_ms)
        deadline_index = args.index("PLACEHOLDER")
        args[deadline_index] = str(deadline_ms)
        reserve_index = args.index("PLACEHOLDER")
        args[reserve_index] = str(reserve_ms)
        env = os.environ.copy()
        env.update({
            "SCRABBLE_ENGINE": "rust",
            "MACONDO_CGP_BOT_EXE": str(HELPER.resolve()),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "15",
            "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
            "MACONDO_BOT_DECISION_TIMEOUT_SEC": str(MACONDO_CONTEXT_SECONDS),
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
            "EX043_OPPONENT_VERSION": MACONDO_VERSION,
        })
        env.pop("MACONDO_BOT_SEED", None)
        panel = EXP / f"M-527_{arm}.json"
        turns = EXP / f"M-527_{arm}.jsonl"
        log_path = EXP / f"M-527_{arm}.log"
        args += ["--experiment-id", f"M-527-{arm}", "--json-out", str(panel),
                 "--turn-jsonl-out", str(turns), "--include-search-rack-in-turns"]
        call_started = time.monotonic()
        with log_path.open("w", encoding="utf-8") as log:
            proc = subprocess.Popen(args, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            try:
                code = proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                proc.wait()
                status = "WALL_CAP_EXPIRED"
                records.append({"arm": arm, "deadline_ms": deadline_ms, "returncode": None,
                                "elapsed_seconds": time.monotonic() - call_started})
                break
        records.append({"arm": arm, "deadline_ms": deadline_ms, "reserve_ms": reserve_ms,
                        "returncode": code, "elapsed_seconds": time.monotonic() - call_started,
                        "panel": str(panel), "turns": str(turns), "log": str(log_path)})
        if code != 0:
            status = "PANEL_FAILED"
            break

    supervisor = {
        "experiment_id": "M-527", "status": status, "base_seed": BASE_SEED,
        "pairs": PAIRS, "macondo_context_seconds": MACONDO_CONTEXT_SECONDS,
        "combined_wall_cap_seconds": 7200, "elapsed_seconds": time.monotonic() - started,
        "master_seed": MASTER_SEED, "helper": str(HELPER),
        "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
        "sim_threads": 1, "runs": records,
    }
    (EXP / "M-527_supervisor.json").write_text(json.dumps(supervisor, indent=2) + "\n", encoding="utf-8")
    if status != "COMPLETE":
        print(json.dumps(supervisor, indent=2))
        return 1

    control = json.loads((EXP / "M-527_control.json").read_text(encoding="utf-8"))
    treatment = json.loads((EXP / "M-527_treatment.json").read_text(encoding="utf-8"))
    if len(control["games_detail"]) != PAIRS or len(treatment["games_detail"]) != PAIRS:
        status = "INVALID_GAME_COUNT"
    elif control["opponent_version"] != MACONDO_VERSION or treatment["opponent_version"] != MACONDO_VERSION:
        status = "INVALID_OPPONENT_VERSION"
    else:
        cg = {int(row["seed"]): row for row in control["games_detail"]}
        tg = {int(row["seed"]): row for row in treatment["games_detail"]}
        expected = list(range(BASE_SEED, BASE_SEED + PAIRS))
        if sorted(cg) != expected or sorted(tg) != expected:
            status = "INVALID_SEED_SET"
        elif any(cg[seed]["agent_a_starts"] != tg[seed]["agent_a_starts"] for seed in expected):
            status = "INVALID_PAIR_ASSIGNMENT"
        elif any(row["truncated"] or row["end_reason"] != "playout"
                 for panel in (control, treatment) for row in panel["games_detail"]):
            status = "INVALID_GAME_TERMINATION"

    paired = [float(tg[seed]["spread_search"]) - float(cg[seed]["spread_search"])
              for seed in sorted(cg)] if status == "COMPLETE" else []
    def arm_metrics(name: str, panel: dict, budget: float) -> dict:
        turns = [json.loads(line) for line in (EXP / f"M-527_{name}.jsonl").read_text(encoding="utf-8").splitlines() if line]
        macondo = [float(row["decision_elapsed_ms"]) for row in turns if row["agent_id"] == "macondo-simming"]
        search = [float(row["decision_elapsed_ms"]) for row in turns if row["agent_id"] == "search"]
        overruns = int(panel["search_diagnostics"]["decision_deadline_overrun_count"])
        expected_budget = 1200 if name == "control" else 3000
        if budget != expected_budget or overruns or panel["truncated_games"] or len(panel["games_detail"]) != PAIRS:
            return {"valid": False, "deadline_overruns": overruns,
                    "truncated_games": int(panel["truncated_games"])}
        return {
            "valid": True, "mean_spread": statistics.mean(float(row["spread_search"]) for row in panel["games_detail"]),
            "wins_draws_losses": [int(panel["wins"]), int(panel["draws"]), int(panel["losses"])],
            "search_decision_median_ms": statistics.median(search), "search_decision_p90_ms": stats.scoreatpercentile(search, 90),
            "search_decision_max_ms": max(search), "macondo_decision_median_ms": statistics.median(macondo),
            "macondo_decision_p90_ms": stats.scoreatpercentile(macondo, 90), "macondo_decision_max_ms": max(macondo),
            "depth2_full_trials": int(panel["search_diagnostics"]["depth2_trials_full_total"]),
            "deadline_overruns": overruns, "truncated_games": int(panel["truncated_games"]),
        }
    arms = {
        "control": arm_metrics("control", control, 1200),
        "treatment": arm_metrics("treatment", treatment, 3000),
    }
    if not all(item.get("valid", False) for item in arms.values()):
        status = "INVALID_CLOCK_OR_GAME_INTEGRITY"
    if any(item.get("macondo_decision_median_ms", 0) < 2500 for item in arms.values()):
        status = "INVALID_MACONDO_CLOCK"
    if status != "COMPLETE":
        paired = []
    paired_mean = statistics.mean(paired) if paired else None
    half = stats.t.ppf(0.975, PAIRS - 1) * stats.sem(paired) if paired else None
    results = {
        "experiment_id": "M-527", "status": status, "base_seed": BASE_SEED,
        "pairs": PAIRS, "paired_treatment_minus_control": paired,
        "paired_mean": paired_mean,
        "paired_t95_df9": [paired_mean - half, paired_mean + half] if paired else None,
        "paired_signs": [sum(value > 0 for value in paired), sum(value < 0 for value in paired), sum(value == 0 for value in paired)],
        "arms": arms, "supervisor_elapsed_seconds": supervisor["elapsed_seconds"],
        "integrity_valid": status == "COMPLETE",
    }
    (EXP / "M-527_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    ci = results["paired_t95_df9"]
    primary_line = (
        f"- Paired 3s-minus-1.2s Mitsake spread: {paired_mean:+.1f} (95% t CI "
        f"[{ci[0]:+.1f}, {ci[1]:+.1f}]).\n"
    ) if paired else "- Paired estimate unavailable because the integrity gate failed.\n"
    results_md = "".join([
        "# M527 equal-3s Macondo clock characterization results\n\n",
        f"**Status:** `{status}`. This is a budget sensitivity screen, not a promotion test.\n\n",
        f"- Seeds: {BASE_SEED}-{BASE_SEED + PAIRS - 1}; {PAIRS} common pairs, no replacements.\n",
        primary_line,
        f"- Search decision median / maximum: control {arms['control'].get('search_decision_median_ms', float('nan')):.1f}/"
        f"{arms['control'].get('search_decision_max_ms', float('nan')):.1f}ms; treatment "
        f"{arms['treatment'].get('search_decision_median_ms', float('nan')):.1f}/"
        f"{arms['treatment'].get('search_decision_max_ms', float('nan')):.1f}ms.\n",
        f"- Macondo 3s-context median: control {arms['control'].get('macondo_decision_median_ms', float('nan')):.1f}ms; "
        f"treatment {arms['treatment'].get('macondo_decision_median_ms', float('nan')):.1f}ms.\n",
        f"- Integrity: {results['integrity_valid']}; full trials {arms['control'].get('depth2_full_trials', 'NA')} / "
        f"{arms['treatment'].get('depth2_full_trials', 'NA')}; wall {supervisor['elapsed_seconds']:.1f}s.\n\n",
        "No inference of equal actual compute follows from equal clock contexts; report actual decision times and trial counts. "
        "No promotion or defaults change. See `M-527_results.json` and per-turn traces.\n",
    ])
    (EXP / "M-527_results.md").write_text(results_md, encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0 if status == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(run())
