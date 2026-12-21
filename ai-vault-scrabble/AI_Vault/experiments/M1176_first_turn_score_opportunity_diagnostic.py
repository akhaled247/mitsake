"""M1176: descriptive first-turn score opportunity cost on archived M1126 games."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1176_first_turn_score_opportunity_results.json"


def jobs():
    for arm in ("M1126_control", "M1126_depth2"):
        for cluster in range(1, 41):
            summary = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in summary["games"]:
                yield arm, cluster, game["trace"]


def outcome_jobs():
    for arm in ("M1126_control", "M1126_depth2"):
        for cluster in range(1, 41):
            summary = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in summary["games"]:
                yield arm, cluster, game["trace"], float(game["game_summary"]["mitsake_spread"])


def first_decision(trace_path: str, lexicon):
    events = [json.loads(line) for line in (EXP / trace_path).read_text(encoding="utf-8").splitlines()]
    view_raw, chosen_action = None, None
    for event in events:
        if event.get("event") == "decision_start" and event.get("engine") == "Mitsake" and view_raw is None:
            view_raw = event["view"]
        elif event.get("event") == "decision_complete" and view_raw is not None and event.get("engine") == "Mitsake":
            chosen_action = event["action"]
            break
    if view_raw is None or chosen_action is None:
        raise RuntimeError(f"no first Mitsake decision in {trace_path}")
    view = parse_view(view_raw, lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    max_score = max((int(move.score) for move in legal), default=0)
    if chosen_action.get("kind") == "play":
        chosen_placements = tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                                         for p in chosen_action["placements"]))
        chosen = next((move for move in legal if move.placement_key() == chosen_placements), None)
        if chosen is None:
            raise RuntimeError(f"recorded first play is not legal: {trace_path}")
        chosen_score = int(chosen.score)
    else:
        chosen_score = 0
    return {"trace": trace_path, "chosen_kind": chosen_action.get("kind"),
            "chosen_score": chosen_score, "max_legal_score": max_score,
            "score_regret": max_score - chosen_score, "ties_max_score": chosen_action.get("kind") == "play" and chosen_score == max_score,
            "legal_play_available": bool(legal), "legal_play_count": len(legal), "bag_count": view.bag_count}


def main() -> int:
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1176 results")
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lex_path))
    frozen = []
    for arm, cluster, trace_path in jobs():
        row = first_decision(trace_path, lexicon)
        row.update({"arm": arm, "cluster": cluster})
        frozen.append(row)
    outcome_lookup = {trace_path: spread for _, _, trace_path, spread in outcome_jobs()}
    records = []
    # Join outcomes only after public legal scores and chosen-action scores are frozen.
    for row in frozen:
        spread = outcome_lookup[row["trace"]]
        records.append({**row, "outcome": "win" if spread > 0 else "draw" if spread == 0 else "loss"})
    if len(records) != 160 or len({r["trace"] for r in records}) != 160:
        raise RuntimeError("expected one unique first decision per game")

    grouped = defaultdict(list)
    for row in records:
        grouped[(row["arm"], row["outcome"])].append(row)
    rates = {}
    for arm in ("M1126_control", "M1126_depth2"):
        rates[arm] = {}
        for outcome in ("win", "loss"):
            rows = grouped[(arm, outcome)]
            rates[arm][outcome] = {"games": len(rows),
                "mean_score_regret": float(np.mean([r["score_regret"] for r in rows])),
                "median_score_regret": float(np.median([r["score_regret"] for r in rows])),
                "total_score_regret": int(sum(r["score_regret"] for r in rows)),
                "max_score_selected_games": sum(r["ties_max_score"] for r in rows),
                "max_score_selection_rate": float(np.mean([r["ties_max_score"] for r in rows])),
                "no_legal_play_games": sum(not r["legal_play_available"] for r in rows),
                "chosen_play_games": sum(r["chosen_kind"] == "play" for r in rows),
                "mean_max_legal_score": float(np.mean([r["max_legal_score"] for r in rows])),
                "mean_chosen_score": float(np.mean([r["chosen_score"] for r in rows]))}

    cluster_rows = defaultdict(lambda: defaultdict(list))
    for row in records:
        cluster_rows[(row["arm"], row["cluster"])][row["outcome"]].append(row)
    rng = np.random.default_rng(1176)
    boot = {arm: {metric: [] for metric in ("mean_score_regret", "max_score_selection_rate")}
            for arm in rates}
    for _ in range(10000):
        sampled = rng.integers(1, 41, 40)
        for arm in rates:
            per_outcome = {}
            for outcome in ("win", "loss"):
                selected = [r for cluster in sampled for r in cluster_rows[(arm, int(cluster))][outcome]]
                per_outcome[outcome] = (float(np.mean([r["score_regret"] for r in selected])) if selected else 0.0,
                                        float(np.mean([r["ties_max_score"] for r in selected])) if selected else 0.0)
            for i, metric in enumerate(boot[arm]):
                boot[arm][metric].append(per_outcome["win"][i] - per_outcome["loss"][i])
    differences = {}
    for arm in rates:
        differences[arm] = {}
        for i, metric in enumerate(boot[arm]):
            difference = rates[arm]["win"][metric] - rates[arm]["loss"][metric]
            differences[arm][metric] = {"win_minus_loss": difference,
                                        "cluster_bootstrap_95_ci": np.quantile(boot[arm][metric], [.025, .975]).tolist()}
    report = {"experiment": "M1176", "status": "RETROSPECTIVE_DESCRIPTIVE_ONLY",
              "records": len(records), "lexicon_sha256": __import__("hashlib").sha256(Path(lex_path).read_bytes()).hexdigest(),
              "outcome_rates": rates, "win_loss_differences": differences,
              "bootstrap": {"unit": "M1126 seed cluster", "resamples": 10000, "seed": 1176},
              "raw_first_turn_rows": records,
              "limitations": ["outcome conditioning is retrospective and noncausal",
                              "score regret ignores leave value, opponent replies, and long-run equity"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "raw_first_turn_rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
