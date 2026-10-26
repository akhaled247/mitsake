"""Owner diagnostic: EX-178 court @ raised ms cap — panel + timeline JSONL + inflection + phase cap-hit."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT

import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(cmd: list[str], *, env: dict[str, str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def _phase_cap_stats(jsonl: Path) -> dict:
    by_phase: dict[str, list[bool]] = defaultdict(list)
    for line in jsonl.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        diag = row.get("search_diagnostics")
        if not diag:
            continue
        by_phase[str(row.get("phase", "unknown"))].append(bool(diag.get("depth2_cap_hit")))
    out: dict[str, dict] = {}
    for phase, hits in sorted(by_phase.items()):
        n = len(hits)
        c = sum(1 for h in hits if h)
        out[phase] = {
            "search_decisions": n,
            "depth2_cap_hits": c,
            "depth2_cap_hit_fraction": round(c / n, 4) if n else None,
        }
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ms-cap", type=float, required=True)
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--label", required=True, help="short id e.g. ms2500")
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--games", type=int, default=10)
    args = parser.parse_args(argv)

    py = sys.executable
    bench = (
        AI_VAULT_ROOT / "experiments/bench-external"
        / f"EX-178-{args.label}_{args.base_seed}_{args.games}games.json"
    )
    timeline_id = f"EX-178-{args.label}"
    jsonl = AI_VAULT_ROOT / "experiments/traces" / f"{timeline_id}.jsonl"
    diag_json = AI_VAULT_ROOT / "experiments/diagnostics" / f"EX-178-{args.label}_phase_cap_hit.json"
    inflection_json = AI_VAULT_ROOT / "experiments" / f"EX-178-{args.label}_inflection_summary.json"

    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(int(args.ms_cap))

    _run(
        [
            py,
            "scripts/ex043_macondo_panel.py",
            "--experiment-id",
            args.experiment_id,
            "--base-seed",
            str(args.base_seed),
            "--games",
            str(args.games),
            "--macondo-opponent",
            "macondo-simming",
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            str(args.ms_cap),
            "--search-candidates",
            "8",
            "--search-trials",
            "8",
            "--search-candidate-pool",
            "equity_score_union",
            "--json-out",
            str(bench.relative_to(ROOT)),
            "--overwrite",
        ],
        env=env,
    )

    _run(
        [
            py,
            "scripts/game_timeline_replay.py",
            "--panel-json",
            str(bench.relative_to(ROOT)),
            "--timeline-id",
            timeline_id,
            "--max-games",
            str(args.games),
            "--overwrite",
        ],
        env=env,
    )

    inflection_json.write_text(
        subprocess.check_output(
            [py, "scripts/analyze_game_timeline_inflection.py", str(jsonl.relative_to(ROOT))],
            cwd=ROOT,
            text=True,
        ),
        encoding="utf-8",
    )

    panel = json.loads(bench.read_text(encoding="utf-8"))
    bundle = {
        "label": args.label,
        "ms_cap": args.ms_cap,
        "base_seed": args.base_seed,
        "bench_json": str(bench.relative_to(ROOT)),
        "timeline_jsonl": str(jsonl.relative_to(ROOT)),
        "panel_search_diagnostics": panel.get("search_diagnostics"),
        "phase_cap_hit_from_timeline": _phase_cap_stats(jsonl),
    }
    diag_json.parent.mkdir(parents=True, exist_ok=True)
    diag_json.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    print(json.dumps(bundle, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
