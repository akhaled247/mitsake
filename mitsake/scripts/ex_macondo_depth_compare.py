"""Paired Macondo panel: depth-1 control vs depth-2 treatment on identical seeds."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.ex071_trials8 import paired_delta_summary

DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"

DEPTH1_KWARGS = {
    "search_rollout_depth": 1,
    "search_rollout_depth_ms_cap": 2500.0,
}
DEPTH2_KWARGS = {
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 1200.0,
}

# MITSAKE-STRONGEST depth compare gates (prefix 10 games)
BREAKOUT_DELTA_UPPER = 0.0
CONTINUE_DELTA_LOWER = 5.0


def _panel_cmd(
    *,
    base_seed: int,
    games: int,
    experiment_id: str,
    opponent: str,
    json_out: Path,
    macondo_dir: Path,
    depth_kwargs: dict[str, float | int],
    overwrite: bool,
) -> list[str]:
    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed",
        str(base_seed),
        "--games",
        str(games),
        "--experiment-id",
        experiment_id,
        "--macondo-opponent",
        opponent,
        "--json-out",
        str(json_out),
        "--macondo-dir",
        str(macondo_dir),
        "--search-rollout-depth",
        str(depth_kwargs["search_rollout_depth"]),
        "--search-rollout-depth-ms-cap",
        str(depth_kwargs["search_rollout_depth_ms_cap"]),
    ]
    if overwrite:
        cmd.append("--overwrite")
    return cmd


def classify_depth_compare(paired: dict) -> str:
    mean = float(paired["mean_delta_spread"])
    ci = paired.get("delta_ci95")
    ci_lower = ci[0] if ci else None
    ci_upper = ci[1] if ci else None
    if mean <= BREAKOUT_DELTA_UPPER or (ci_upper is not None and ci_upper <= 0):
        return "BREAKOUT"
    if mean >= CONTINUE_DELTA_LOWER and ci_lower is not None and ci_lower > 0:
        return "CONTINUE"
    return "ambiguous"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Paired d1 vs d2 Macondo prefix")
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--macondo-opponent", required=True)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    control_out = args.json_out.with_name(args.json_out.stem + "_depth1.json")
    treatment_out = args.json_out.with_name(args.json_out.stem + "_depth2.json")

    if args.dry_run:
        print(
            json.dumps(
                {
                    "control": _panel_cmd(
                        base_seed=args.base_seed,
                        games=args.games,
                        experiment_id=args.experiment_id + "-d1",
                        opponent=args.macondo_opponent,
                        json_out=control_out,
                        macondo_dir=args.macondo_dir,
                        depth_kwargs=DEPTH1_KWARGS,
                        overwrite=args.overwrite,
                    ),
                    "treatment": _panel_cmd(
                        base_seed=args.base_seed,
                        games=args.games,
                        experiment_id=args.experiment_id + "-d2",
                        opponent=args.macondo_opponent,
                        json_out=treatment_out,
                        macondo_dir=args.macondo_dir,
                        depth_kwargs=DEPTH2_KWARGS,
                        overwrite=args.overwrite,
                    ),
                },
                indent=2,
            )
        )
        return 0

    started = time.perf_counter()
    for label, out, kwargs in (
        ("depth1", control_out, DEPTH1_KWARGS),
        ("depth2", treatment_out, DEPTH2_KWARGS),
    ):
        cmd = _panel_cmd(
            base_seed=args.base_seed,
            games=args.games,
            experiment_id=f"{args.experiment_id}-{label}",
            opponent=args.macondo_opponent,
            json_out=out,
            macondo_dir=args.macondo_dir,
            depth_kwargs=kwargs,
            overwrite=args.overwrite,
        )
        proc = subprocess.run(cmd, cwd=ROOT)
        if proc.returncode != 0:
            return proc.returncode

    control = json.loads(control_out.read_text(encoding="utf-8"))
    treatment = json.loads(treatment_out.read_text(encoding="utf-8"))
    paired = paired_delta_summary(control, treatment)
    gate = classify_depth_compare(paired)
    wall = time.perf_counter() - started
    bundle = {
        "experiment_id": args.experiment_id,
        "macondo_opponent": args.macondo_opponent,
        "base_seed": args.base_seed,
        "games": args.games,
        "depth1_json": str(control_out),
        "depth2_json": str(treatment_out),
        "paired": paired,
        "depth_compare_gate": gate,
        "wall_seconds": wall,
        "depth1_kwargs": DEPTH1_KWARGS,
        "depth2_kwargs": DEPTH2_KWARGS,
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    print(json.dumps({"depth_compare_gate": gate, "paired": paired}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
