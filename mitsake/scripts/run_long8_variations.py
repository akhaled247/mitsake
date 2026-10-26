"""Run long-session V1–V8 panels (EX-163–170) per tasks/plan.md. Preregs must exist."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scrabble_engine.s4_ladder_gates import classify_prefix_panel, paired_spread_ci95
BENCH = AI_VAULT_ROOT / "experiments" / "bench-external"
CRUSHED = -40.0

EXPERIMENTS: list[dict] = [
    {
        "ex": "EX-163",
        "scrun_seed": 20263211,
        "prefix_out": "EX-163_nwl23_simming_confirm_20263211_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1200",
            "--search-candidates",
            "8",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
    {
        "ex": "EX-164",
        "scrun_seed": 20263221,
        "prefix_out": "EX-164_nwl23_simming_level5_mix_20263221_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "1",
            "--search-candidates",
            "8",
            "--search-reply-eval",
            "level5_mix",
        ],
    },
    {
        "ex": "EX-165",
        "scrun_seed": 20263231,
        "prefix_out": "EX-165_nwl23_simming_union_ms1800_20263231_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1800",
            "--search-candidates",
            "8",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
    {
        "ex": "EX-166",
        "scrun_seed": 20263241,
        "prefix_out": "EX-166_nwl23_simming_union_trials8_20263241_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1200",
            "--search-candidates",
            "8",
            "--search-trials",
            "8",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
    {
        "ex": "EX-167",
        "scrun_seed": 20263251,
        "prefix_out": "EX-167_nwl23_simming_union_cand12_20263251_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1200",
            "--search-candidates",
            "12",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
    {
        "ex": "EX-168",
        "scrun_seed": 20263261,
        "prefix_only_if_scrun_pass": False,
        "scrun_only": True,
        "kwargs": [
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1500",
            "--search-candidates",
            "8",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
    {
        "ex": "EX-169",
        "scrun_seed": 20263271,
        "prefix_out": "EX-169_nwl23_simming_union_depth1_20263271_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "1",
            "--search-candidates",
            "8",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
    {
        "ex": "EX-170",
        "scrun_seed": 20263281,
        "prefix_out": "EX-170_nwl23_simming_union_trials6_20263281_10games.json",
        "prefix_only_if_scrun_pass": True,
        "kwargs": [
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1200",
            "--search-candidates",
            "8",
            "--search-trials",
            "6",
            "--search-candidate-pool",
            "equity_score_union",
        ],
    },
]


def _spreads(report: dict) -> list[float]:
    out: list[float] = []
    for g in report.get("games_detail", []):
        if "spread_search" in g:
            out.append(float(g["spread_search"]))
        else:
            out.append(float(g["spread_a"]))
    return out


def summarize(path: Path) -> dict:
    report = json.loads(path.read_text(encoding="utf-8"))
    spreads = _spreads(report)
    mean = float(report.get("mean_spread", sum(spreads) / len(spreads)))
    lo, hi = paired_spread_ci95(spreads)
    gate = classify_prefix_panel(report) if len(spreads) >= 10 else (
        "crushed" if mean <= CRUSHED else "scrun_pass"
    )
    return {"mean": mean, "ci_lo": lo, "ci_hi": hi, "gate": gate, "n": len(spreads)}


def run_panel(ex_id: str, seed: int, games: int, out: Path, extra: list[str]) -> None:
    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--experiment-id",
        ex_id,
        "--base-seed",
        str(seed),
        "--games",
        str(games),
        "--macondo-opponent",
        "macondo-simming",
        *extra,
        "--json-out",
        str(out),
        "--overwrite",
    ]
    print("RUN", " ".join(cmd), flush=True)
    env = {**os.environ, "SCRABBLE_ENGINE": "rust"}
    subprocess.run(cmd, cwd=ROOT, check=True, env=env)


def main() -> None:
    start = sys.argv[1] if len(sys.argv) > 1 else "EX-163"
    idx = next(i for i, e in enumerate(EXPERIMENTS) if e["ex"] == start)
    for spec in EXPERIMENTS[idx:]:
        ex = spec["ex"]
        seed = spec["scrun_seed"]
        kw = spec["kwargs"]
        scrun_out = BENCH / f"{ex}_scrun_{seed}_4games.json"
        if scrun_out.is_file():
            sc = summarize(scrun_out)
            print(f"{ex} SC-RUN reuse mean={sc['mean']:.1f}", flush=True)
        else:
            run_panel(f"{ex}-SCRUN", seed, 4, scrun_out, kw)
            sc = summarize(scrun_out)
        print(f"{ex} SC-RUN mean={sc['mean']:.1f} CI [{sc['ci_lo']:.1f},{sc['ci_hi']:.1f}]", flush=True)
        if spec.get("scrun_only"):
            continue
        if spec.get("prefix_only_if_scrun_pass") and sc["mean"] <= CRUSHED:
            print(f"{ex} STOP prefix (crushed SC-RUN)", flush=True)
            continue
        prefix_name = spec.get("prefix_out") or f"{ex}_nwl23_{seed}_10games.json"
        prefix_out = BENCH / prefix_name
        if prefix_out.is_file():
            pf = summarize(prefix_out)
            print(f"{ex} prefix reuse mean={pf['mean']:.1f} gate={pf['gate']}", flush=True)
            continue
        try:
            run_panel(ex, seed, 10, prefix_out, kw)
        except subprocess.CalledProcessError as err:
            print(f"{ex} prefix FAILED exit={err.returncode}", flush=True)
            continue
        pf = summarize(prefix_out)
        print(f"{ex} prefix mean={pf['mean']:.1f} gate={pf['gate']}", flush=True)


if __name__ == "__main__":
    main()
