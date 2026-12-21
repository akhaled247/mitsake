"""M1174: outcome-blind rack-vs-board bingo opportunity diagnostic."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
PROGRESS = EXP / "M1174_progress.jsonl"
OUT = EXP / "M1174_empty_board_bingoability_results.json"
INITIAL_SUMMARY = EXP / "M1174_initial_summary_without_board_created.json"


def trace_jobs():
    for arm in ("M1126_control", "M1126_depth2"):
        for cluster in range(1, 41):
            pair = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in pair["games"]:
                yield arm, cluster, game


def measure_game(arm: str, cluster: int, game: dict, lexicon, empty_cache: dict):
    events = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
    rows, pending = [], None
    for event in events:
        if event.get("event") == "decision_start" and event.get("engine") == "Mitsake":
            pending = event["view"]
        elif event.get("event") == "decision_complete" and pending is not None:
            if event.get("engine") == "Mitsake":
                view = parse_view(pending, lexicon)
                board_plays = generate_plays(view.board, view.rack, lexicon)
                actual_count = sum(len(move.placements) == 7 for move in board_plays)
                rack_key = "".join(sorted("?" if tile.is_blank else tile.letter for tile in view.rack))
                if rack_key not in empty_cache:
                    empty_cache[rack_key] = sum(
                        len(move.placements) == 7 for move in generate_plays(Board(), view.rack, lexicon)
                    )
                empty_count = int(empty_cache[rack_key])
                rows.append({"bag_count": int(view.bag_count), "actual_bingo_count": int(actual_count),
                             "empty_board_bingo_count": empty_count,
                             "actual_bingo": actual_count > 0, "rack_intrinsic_bingoable": empty_count > 0,
                             "board_suppressed": empty_count > 0 and actual_count == 0})
            pending = None
    return {"game_id": game["trace"], "arm": arm, "cluster": cluster, "rows": rows}


def rate(counts, denominator_key="n"):
    return counts["numerator"] / counts[denominator_key] if counts[denominator_key] else None


def main() -> int:
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1174 result")
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lex_path))
    lex_hash = hashlib.sha256(Path(lex_path).read_bytes()).hexdigest()
    done = {}
    if PROGRESS.exists():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            done[row["game_id"]] = row
    started = time.perf_counter()
    empty_cache = {}
    # Compute public-position measures without reading any terminal game outcomes.
    with PROGRESS.open("a", encoding="utf-8") as stream:
        jobs = list(trace_jobs())
        for i, (arm, cluster, game) in enumerate(jobs, 1):
            if game["trace"] in done:
                continue
            row = measure_game(arm, cluster, game, lexicon, empty_cache)
            row["lexicon_sha256"] = lex_hash
            done[row["game_id"]] = row
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            if i % 10 == 0 or i == len(jobs):
                print(f"public traces measured={i}/{len(jobs)} empty-rack-cache={len(empty_cache)}", flush=True)

    rows_by_game = {key: row for key, row in done.items()}
    # Outcome is joined only after all public decision metrics have been frozen.
    grouped: dict[tuple[str, int, str], Counter] = defaultdict(Counter)
    for arm, cluster, game in trace_jobs():
        result = float(game["game_summary"]["mitsake_spread"])
        outcome = "win" if result > 0 else "draw" if result == 0 else "loss"
        record = rows_by_game[game["trace"]]
        if record["arm"] != arm or record["cluster"] != cluster or record["lexicon_sha256"] != lex_hash:
            raise RuntimeError("progress provenance mismatch")
        for view in record["rows"]:
            c = grouped[(arm, cluster, outcome)]
            c["n"] += 1
            c["empty"] += view["rack_intrinsic_bingoable"]
            c["actual"] += view["actual_bingo"]
            c["suppressed"] += view["board_suppressed"]
            c["board_created"] += view["actual_bingo"] and not view["rack_intrinsic_bingoable"]

    arm_summary = {}
    for arm in ("M1126_control", "M1126_depth2"):
        arm_summary[arm] = {}
        for outcome in ("win", "draw", "loss"):
            c = Counter()
            for (a, _, o), cluster_counts in grouped.items():
                if a == arm and o == outcome:
                    c.update(cluster_counts)
            arm_summary[arm][outcome] = {
                "decisions": c["n"], "empty_board_bingo_positions": c["empty"],
                "actual_board_bingo_positions": c["actual"], "board_suppressed_positions": c["suppressed"],
                "board_created_bingo_positions": c["board_created"],
                "empty_board_bingo_rate": c["empty"] / c["n"] if c["n"] else None,
                "actual_board_bingo_rate": c["actual"] / c["n"] if c["n"] else None,
                "board_suppression_given_empty_bingo": c["suppressed"] / c["empty"] if c["empty"] else None,
                "board_created_bingo_rate": c["board_created"] / c["n"] if c["n"] else None,
            }

    cluster_data = {}
    for arm in ("M1126_control", "M1126_depth2"):
        cluster_data[arm] = {}
        for cluster in range(1, 41):
            cluster_data[arm][cluster] = {}
            for outcome in ("win", "loss"):
                c = grouped.get((arm, cluster, outcome), Counter())
                cluster_data[arm][cluster][outcome] = [c["n"], c["empty"], c["actual"], c["suppressed"], c["board_created"]]

    rng = np.random.default_rng(1174)
    bootstrap = {arm: {metric: [] for metric in ("empty_board_bingo_rate", "actual_board_bingo_rate", "board_suppression_given_empty_bingo", "board_created_bingo_rate")}
                 for arm in cluster_data}
    for _ in range(10000):
        sampled = rng.integers(1, 41, 40)
        for arm in cluster_data:
            totals = {}
            for outcome in ("win", "loss"):
                arr = np.array([cluster_data[arm][int(k)][outcome] for k in sampled], dtype=float).sum(axis=0)
                n, empty, actual, suppressed, board_created = arr
                totals[outcome] = (empty / n if n else 0.0, actual / n if n else 0.0,
                                   suppressed / empty if empty else 0.0, board_created / n if n else 0.0)
            for j, metric in enumerate(bootstrap[arm]):
                bootstrap[arm][metric].append(float(totals["win"][j] - totals["loss"][j]))

    differences = {}
    for arm in cluster_data:
        differences[arm] = {}
        for j, metric in enumerate(bootstrap[arm]):
            wins = arm_summary[arm]["win"]
            losses = arm_summary[arm]["loss"]
            names = ("empty_board_bingo_rate", "actual_board_bingo_rate", "board_suppression_given_empty_bingo", "board_created_bingo_rate")
            vals = (wins["empty_board_bingo_rate"] - losses["empty_board_bingo_rate"],
                    wins["actual_board_bingo_rate"] - losses["actual_board_bingo_rate"],
                    (wins["board_suppression_given_empty_bingo"] or 0) - (losses["board_suppression_given_empty_bingo"] or 0),
                    wins["board_created_bingo_rate"] - losses["board_created_bingo_rate"])
            differences[arm][metric] = {"win_minus_loss": vals[j],
                                        "cluster_bootstrap_95_ci": np.quantile(bootstrap[arm][metric], [.025, .975]).tolist()}

    aggregate_runtime = time.perf_counter() - started
    initial = json.loads(INITIAL_SUMMARY.read_text(encoding="utf-8")) if INITIAL_SUMMARY.exists() else None
    report = {"experiment": "M1174", "status": "RETROSPECTIVE_DESCRIPTIVE_ONLY",
              "runtime_seconds": initial["runtime_seconds"] if initial else aggregate_runtime,
              "summary_rebuild_runtime_seconds": aggregate_runtime if initial else None,
              "traces": len(rows_by_game),
              "decision_rows": sum(len(row["rows"]) for row in rows_by_game.values()),
              "distinct_racks_empty_board_cached": initial["distinct_racks_empty_board_cached"] if initial else len(empty_cache),
              "lexicon_sha256": lex_hash,
              "arms_by_outcome": arm_summary, "win_loss_differences": differences,
              "bootstrap": {"unit": "M1126 seed cluster", "resamples": 10000, "seed": 1174},
              "limitations": ["retrospective outcome grouping is descriptive, not causal",
                              "empty-board bingoability is rack potential, not future draw or win probability"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"runtime_seconds": report["runtime_seconds"], "decision_rows": report["decision_rows"],
                      "arms_by_outcome": arm_summary, "win_loss_differences": differences}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
