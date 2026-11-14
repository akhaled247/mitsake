"""M-411 phase-interaction diagnostic on public M-386 observation states."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.search_sampling import stable_candidate_id
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m377_paired_sequential_move_identification import _root_context
from scripts.m410_early_phase_paired_racing_transfer import analyze_root

EXPERIMENT_ID = "M-411"
SEEDS = tuple(range(20266819, 20266829))
PHASES = (("early", 46, 200), ("middle", 21, 45), ("late", 1, 10))
ROOT_CAP_SECONDS = 180.0
WHOLE_CAP_SECONDS = 1800.0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select_roots(trace: Path, audit_path: Path, lexicon):
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if (audit.get("experiment_id") != "M-386-observation" or not audit.get("integrity_pass")
            or summary.get("scheduled_games") != 40 or summary.get("completed_valid_games") != 40
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-386 M-310 audit failed its frozen cohort checks")
    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if row.get("experiment_id") != "M-386-observation":
                    raise ValueError("M-386 trace identity mismatch")
                by_game[(int(row["seed"]), int(row["game_index"]))].append(row)
    expected = {(seed, seed - SEEDS[0]) for seed in SEEDS}
    roots = []
    for key in sorted(expected):
        if key not in by_game:
            raise ValueError(f"missing frozen M-411 game {key}")
        rows = _with_zero_streaks(sorted(by_game[key], key=lambda r: int(r["turn_index"])))
        for phase, low, high in PHASES:
            eligible = [r for r in rows if r.get("agent_id") == "search"
                        and low <= int(r["bag_count_before"]) <= high]
            if not eligible:
                raise ValueError(f"no {phase} root for frozen game {key}; no substitutions")
            row = min(eligible, key=lambda r: int(r["turn_index"]))
            view, candidates, unseen, opponent_size = _root_context(row, lexicon)
            if len(candidates) != 12:
                raise ValueError(f"expected 12 legal candidates in {phase} root {key}")
            ids_payload = ",".join(str(stable_candidate_id(move)) for move in candidates).encode("ascii")
            roots.append({
                "row": row, "phase": phase, "seed": int(row["seed"]),
                "game_index": int(row["game_index"]), "turn_index": int(row["turn_index"]),
                "bag_count": int(row["bag_count_before"]), "view": view,
                "candidates": candidates, "unseen": unseen, "opponent_size": opponent_size,
                "candidate_hash": hashlib.sha256(ids_payload).hexdigest(),
            })
    if len(roots) != 30:
        raise ValueError(f"expected 30 roots (10 per phase), found {len(roots)}")
    return roots


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(4110001)
    n = len(values)
    draws = sorted(statistics.fmean(rng.choices(values, k=n)) for _ in range(10_000))
    return [draws[249], draws[9749]]


def run(trace: Path, audit: Path, output: Path):
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite {progress}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots = select_roots(trace, audit, lexicon)
    started = time.perf_counter()
    root_rows = []
    with progress.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": EXPERIMENT_ID,
            "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
            "phases": [{"name": n, "min_bag": lo, "max_bag": hi} for n, lo, hi in PHASES],
            "roots": [{k: r[k] for k in ("phase", "seed", "game_index", "turn_index", "bag_count", "candidate_hash")} for r in roots],
            "methods": ["independent_uniform", "paired_uniform", "paired_sequential"],
            "discovery_evaluations": 96, "holdout_worlds": 128,
        }) + "\n")
        stream.flush()
        for index, root in enumerate(roots):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-411 exceeded its 1,800-second whole-run cap")
            result = analyze_root(root, holdout_worlds=128)
            result["phase"] = root["phase"]
            root_rows.append(result)
            stream.write(json.dumps({"kind": "root", "root_index": index, **result}) + "\n")
            stream.flush()

    by_game: dict[int, dict[str, dict]] = defaultdict(dict)
    for r in root_rows:
        by_game[r["seed"]][r["phase"]] = r
    if len(by_game) != 10 or any(set(v) != {"early", "middle", "late"} for v in by_game.values()):
        raise ValueError("paired phase table incomplete")
    deltas = {
        phase: [game[phase]["methods"]["paired_sequential"]["holdout_regret"]
                - game[phase]["methods"]["independent_uniform"]["holdout_regret"]
                for game in by_game.values()]
        for phase in ("early", "middle", "late")
    }
    interactions = [game["late"]["methods"]["paired_sequential"]["holdout_regret"]
                    - game["late"]["methods"]["independent_uniform"]["holdout_regret"]
                    - game["early"]["methods"]["paired_sequential"]["holdout_regret"]
                    + game["early"]["methods"]["independent_uniform"]["holdout_regret"]
                    for game in by_game.values()]
    phase_summary = {}
    for phase, values in deltas.items():
        phase_summary[phase] = {
            "mean_regret_by_method": {
                method: statistics.fmean(game[phase]["methods"][method]["holdout_regret"]
                                         for game in by_game.values())
                for method in ("independent_uniform", "paired_uniform", "paired_sequential")
            },
            "mean_paired_sequential_minus_independent_uniform": statistics.fmean(values),
            "median": statistics.median(values), "values": values,
        }
    interaction_mean = statistics.fmean(interactions)
    interaction_ci = bootstrap(interactions)
    result = {
        "experiment_id": EXPERIMENT_ID, "status": "complete",
        "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
        "roots": root_rows, "phase_summary": phase_summary,
        "paired_game_late_minus_early_interaction": interactions,
        "interaction_mean": interaction_mean,
        "interaction_descriptive_game_bootstrap_95": interaction_ci,
        "interaction_mechanism_gate_pass": interaction_mean <= -2.0 and interaction_ci[1] < 0,
        "all_methods_exact_96_evaluations": all(
            r["methods"][m]["evaluations"] == 96 for r in root_rows
            for m in ("independent_uniform", "paired_uniform", "paired_sequential")
        ),
        "interpretation_limit": "Reused M-386 public observation games; move-identification interaction only, no strength inference.",
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    print(json.dumps({k: v for k, v in result.items() if k != "roots"}, indent=2))


if __name__ == "__main__":
    main()
