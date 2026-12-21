"""M1177: outcome-blind score-opportunity replay for every M1126 Mitsake turn."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
PROGRESS = EXP / "M1177_progress.jsonl"
OUT = EXP / "M1177_full_trace_score_opportunity_results.json"


def jobs(with_outcomes: bool = False):
    for arm in ("M1126_control", "M1126_depth2"):
        for cluster in range(1, 41):
            summary = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in summary["games"]:
                yield (arm, cluster, game["trace"], float(game["game_summary"]["mitsake_spread"])) if with_outcomes \
                    else (arm, cluster, game["trace"])


def phase(bag_count: int) -> str:
    return "early" if bag_count >= 45 else "middle" if bag_count >= 20 else "late" if bag_count >= 7 else "endgame"


def measure_game(arm: str, cluster: int, trace_path: str, lexicon: object) -> dict:
    events = [json.loads(line) for line in (EXP / trace_path).read_text(encoding="utf-8").splitlines()]
    rows, pending = [], None
    for event in events:
        if event.get("event") == "decision_start" and event.get("engine") == "Mitsake":
            pending = event["view"]
        elif event.get("event") == "decision_complete" and pending is not None and event.get("engine") == "Mitsake":
            view = parse_view(pending, lexicon)
            plays = generate_plays(view.board, view.rack, lexicon)
            max_score = max((int(move.score) for move in plays), default=0)
            action = event["action"]
            chosen_score = 0
            if action.get("kind") == "play":
                key = tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                                   for p in action["placements"]))
                chosen = next((m for m in plays if m.placement_key() == key), None)
                if chosen is None:
                    raise RuntimeError(f"recorded play not generated as legal: {trace_path}")
                chosen_score = int(chosen.score)
            regret = max_score - chosen_score
            if regret < 0:
                raise RuntimeError("chosen score exceeds generated legal maximum")
            rows.append({"bag_count": int(view.bag_count), "phase": phase(int(view.bag_count)),
                         "kind": str(action.get("kind")), "chosen_score": chosen_score,
                         "max_legal_score": max_score, "score_regret": regret,
                         "ties_max_score": action.get("kind") == "play" and chosen_score == max_score,
                         "legal_play_count": len(plays)})
            pending = None
    return {"trace": trace_path, "arm": arm, "cluster": cluster, "rows": rows}


def counter_for(rows: list[dict]) -> Counter:
    c = Counter()
    c["turns"] = len(rows)
    for row in rows:
        if row["kind"] == "play":
            c["plays"] += 1
            c["play_regret_sum"] += row["score_regret"]
            c["max_ties"] += row["ties_max_score"]
        else:
            c["nonplays"] += 1
            c["nonplay_regret_sum"] += row["score_regret"]
        c["all_regret_sum"] += row["score_regret"]
        c[f"kind_{row['kind']}"] += 1
    return c


def main() -> int:
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1177 results")
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lex_path))
    lex_hash = hashlib.sha256(Path(lex_path).read_bytes()).hexdigest()
    done = {}
    if PROGRESS.exists():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            if item["lexicon_sha256"] != lex_hash:
                raise RuntimeError("M1177 progress lexicon mismatch")
            done[item["trace"]] = item
    started = time.perf_counter()
    all_jobs = list(jobs())
    with PROGRESS.open("a", encoding="utf-8") as stream:
        for i, (arm, cluster, trace_path) in enumerate(all_jobs, 1):
            if trace_path in done:
                continue
            row = measure_game(arm, cluster, trace_path, lexicon)
            row["lexicon_sha256"] = lex_hash
            done[trace_path] = row
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            if i % 10 == 0 or i == len(all_jobs):
                print(f"trace progress={i}/{len(all_jobs)}", flush=True)
    if len(done) != len(all_jobs):
        raise RuntimeError("M1177 trace cohort incomplete")

    # Outcomes are joined only after all public decision rows have been measured.
    by_outcome = {}
    for arm, cluster, trace_path, spread in jobs(with_outcomes=True):
        by_outcome[trace_path] = "win" if spread > 0 else "draw" if spread == 0 else "loss"
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    phase_groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    cluster_counts: dict[tuple[str, int, str], Counter] = defaultdict(Counter)
    for trace_path, record in done.items():
        outcome = by_outcome[trace_path]
        arm, cluster = record["arm"], int(record["cluster"])
        if record["lexicon_sha256"] != lex_hash:
            raise RuntimeError("M1177 record provenance mismatch")
        grouped[(arm, outcome)].extend(record["rows"])
        for row in record["rows"]:
            phase_groups[(arm, outcome, row["phase"])].append(row)
        cluster_counts[(arm, cluster, outcome)].update(counter_for(record["rows"]))

    def summarize(rows: list[dict]) -> dict:
        c = counter_for(rows)
        plays = c["plays"]
        return {"turns": c["turns"], "play_turns": plays, "nonplay_turns": c["nonplays"],
                "exchanges": c["kind_exchange"], "passes": c["kind_pass"],
                "mean_play_score_regret": c["play_regret_sum"] / plays if plays else None,
                "median_play_score_regret": float(np.median([r["score_regret"] for r in rows if r["kind"] == "play"])) if plays else None,
                "mean_all_turn_score_regret": c["all_regret_sum"] / c["turns"] if c["turns"] else None,
                "max_score_tie_rate_among_plays": c["max_ties"] / plays if plays else None,
                "mean_max_legal_score": float(np.mean([r["max_legal_score"] for r in rows])) if rows else None,
                "mean_chosen_score": float(np.mean([r["chosen_score"] for r in rows])) if rows else None}

    outcome_summary = {arm: {outcome: summarize(grouped[(arm, outcome)]) for outcome in ("win", "loss")}
                       for arm in ("M1126_control", "M1126_depth2")}
    phase_summary = {arm: {outcome: {ph: summarize(phase_groups[(arm, outcome, ph)])
                                     for ph in ("early", "middle", "late", "endgame")}
                           for outcome in ("win", "loss")}
                     for arm in ("M1126_control", "M1126_depth2")}

    rng = np.random.default_rng(1177)
    boots = {arm: {metric: [] for metric in ("mean_play_score_regret", "max_score_tie_rate_among_plays")}
             for arm in outcome_summary}
    for _ in range(10000):
        sampled = rng.integers(1, 41, 40)
        for arm in outcome_summary:
            values = {}
            for outcome in ("win", "loss"):
                c = Counter()
                for cluster in sampled:
                    c.update(cluster_counts[(arm, int(cluster), outcome)])
                values[outcome] = (c["play_regret_sum"] / c["plays"] if c["plays"] else 0.0,
                                   c["max_ties"] / c["plays"] if c["plays"] else 0.0)
            for i, metric in enumerate(boots[arm]):
                boots[arm][metric].append(values["win"][i] - values["loss"][i])
    differences = {arm: {metric: {"win_minus_loss": outcome_summary[arm]["win"][metric] - outcome_summary[arm]["loss"][metric],
                                  "cluster_bootstrap_95_ci": np.quantile(values, [.025, .975]).tolist()}
                         for metric, values in metrics.items()} for arm, metrics in boots.items()}

    report = {"experiment": "M1177", "status": "RETROSPECTIVE_DESCRIPTIVE_ONLY",
              "traces": len(done), "decision_rows": sum(len(r["rows"]) for r in done.values()),
              "runtime_seconds": time.perf_counter() - started, "lexicon_sha256": lex_hash,
              "outcome_summary": outcome_summary, "phase_summary": phase_summary,
              "win_loss_differences": differences,
              "bootstrap": {"unit": "M1126 seed cluster", "resamples": 10000, "seed": 1177},
              "limitations": ["outcome conditioning is retrospective and noncausal",
                              "immediate score regret ignores leave value and subsequent replies"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("traces", "decision_rows", "runtime_seconds", "outcome_summary", "win_loss_differences")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
