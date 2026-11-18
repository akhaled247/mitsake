"""Analyze frozen M639 paired panel artifacts without tuning or reruns."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PANEL_DIR = EXP / "bench-external"
MANIFEST = EXP / "M-639_collection_manifest.json"
OUT = EXP / "M-639_phase_aware_posterior_search_results.json"
REPS = 20_000


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paths(arm: str) -> tuple[Path, Path]:
    stem = f"M-639_{arm}_20270963_20games"
    return PANEL_DIR / f"{stem}.json", PANEL_DIR / f"{stem}_turns.jsonl"


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M639 analysis output")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    freeze = json.loads((EXP / "M-639_implementation_freeze.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or manifest.get("freeze_sha256") != sha(EXP / "M-639_implementation_freeze.json"):
        raise SystemExit("M639 collection/freeze hash is incomplete")
    arms = {}
    turns = {}
    for arm in ("control", "treatment"):
        panel_path, turn_path = paths(arm)
        frozen_arm = manifest["arms"][arm]
        for label, path in (("panel", panel_path), ("turns", turn_path)):
            item = frozen_arm[label]
            if sha(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
                raise SystemExit(f"M639 {arm} {label} hash mismatch")
        panel = json.loads(panel_path.read_text(encoding="utf-8"))
        if len(panel.get("games_detail", [])) != 20 or panel.get("truncated_games") != 0:
            raise AssertionError((arm, "incomplete game detail"))
        expected = list(range(20270963, 20270983))
        games = {int(row["seed"]): row for row in panel["games_detail"]}
        if sorted(games) != expected:
            raise AssertionError((arm, sorted(games)))
        arms[arm] = {"panel": panel, "games": games}
        parsed_turns = [json.loads(line) for line in turn_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not parsed_turns:
            raise AssertionError((arm, "empty turn stream"))
        turns[arm] = parsed_turns
    control = arms["control"]["games"]
    treatment = arms["treatment"]["games"]
    for seed in range(20270963, 20270983):
        if (control[seed]["agent_a_starts"] != treatment[seed]["agent_a_starts"]
                or control[seed]["seed"] != treatment[seed]["seed"]):
            raise AssertionError((seed, "paired seat/seed mismatch"))
    diffs = np.array([treatment[s]["spread_search"] - control[s]["spread_search"]
                      for s in range(20270963, 20270983)], dtype=float)
    mean = float(diffs.mean())
    sem = float(stats.sem(diffs))
    critical = float(stats.t.ppf(0.975, df=len(diffs) - 1))
    ci = [mean - critical * sem, mean + critical * sem]
    rng = np.random.default_rng(639)
    boot = diffs[rng.integers(0, len(diffs), size=(REPS, len(diffs)))].mean(axis=1)
    bootstrap_ci = [float(x) for x in np.quantile(boot, [0.025, 0.975])]

    decision_ms = {}
    for arm in ("control", "treatment"):
        decision_ms[arm] = np.array([
            float(row["decision_elapsed_ms"])
            for row in turns[arm]
            if row.get("agent_id") == "search"
        ], dtype=float)
        if decision_ms[arm].size == 0:
            raise AssertionError((arm, "no search decision timings"))
    median_ratio = float(np.median(decision_ms["treatment"]) / np.median(decision_ms["control"]))
    timing = {
        arm: {"decisions": int(values.size), "median_ms": float(np.median(values)),
              "p95_ms": float(np.quantile(values, 0.95)), "max_ms": float(values.max())}
        for arm, values in decision_ms.items()
    }
    t6_games = [s for s, row in treatment.items() if row.get("phase_posterior_t6_calls", 0) > 0]
    t3_games = [s for s, row in treatment.items() if row.get("phase_posterior_t3_calls", 0) > 0]
    exposure_pass = len(t6_games) >= 10 and len(t3_games) >= 10
    compute_pass = (
        median_ratio <= 1.05
        and all(timing[a]["p95_ms"] <= 3000.0 and timing[a]["max_ms"] <= 3500.0
                for a in ("control", "treatment"))
    )
    advancement = mean >= 8.0 and ci[0] > 0.0
    harm = mean <= 0.0 and ci[1] < 0.0
    integrity_pass = all(len(arms[a]["games"]) == 20 for a in arms) and len(diffs) == 20
    output = {
        "experiment_id": "M-639", "status": "ANALYZED_INTEGRITY_PASS",
        "primary_family": "Belief state, rack inference, and hidden-information modeling",
        "interpretation": "paired EX-182-derived strength screen; not an official rung or promotion result",
        "freeze_sha256": sha(EXP / "M-639_implementation_freeze.json"),
        "collection_manifest_sha256": sha(MANIFEST),
        "panel_sha256": {a: manifest["arms"][a]["panel"]["sha256"] for a in arms},
        "paired_games": 20, "seed_range": [20270963, 20270982],
        "spread_differences_treatment_minus_control": [float(x) for x in diffs],
        "primary": {"mean_paired_spread_delta": mean, "paired_t_ci95_df19": ci,
                    "bootstrap_ci95_sensitivity": bootstrap_ci,
                    "advancement_signal": advancement, "harm_signal": harm,
                    "compute_timing": timing, "treatment_control_median_decision_ratio": median_ratio,
                    "compute_gate_pass": compute_pass,
                    "treatment_t6_exposed_games": t6_games,
                    "treatment_t3_exposed_games": t3_games,
                    "phase_exposure_gate_pass": exposure_pass,
                    "integrity_gate_pass": integrity_pass,
                    "screen_pass": advancement and compute_pass and exposure_pass and integrity_pass},
        "arm_summary": {a: {"mean_spread": float(v["panel"]["mean_spread"]),
                             "score_rate": float(v["panel"]["score_rate"]),
                             "wins": int(v["panel"]["wins"]), "draws": int(v["panel"]["draws"]),
                             "losses": int(v["panel"]["losses"])} for a, v in arms.items()},
        "analysis_seed": 639, "bootstrap_replicates": REPS,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "primary": output["primary"],
                      "arm_summary": output["arm_summary"]}, indent=2))


if __name__ == "__main__":
    main()
