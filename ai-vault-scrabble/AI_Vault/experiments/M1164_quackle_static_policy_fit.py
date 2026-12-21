"""M1164: test Quackle observed move ranks under Mitsake's KLV2 static policy."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

OUT = EXP / "M1164_quackle_static_policy_fit_results.json"


def cluster_boot(rows: list[dict], metric: str, reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(row)
    clusters = sorted(grouped)
    rng_seed = 1164 + sum(map(ord, metric))
    import random
    rng = random.Random(rng_seed)
    estimates = []
    for _ in range(reps):
        sampled = [rng.choice(clusters) for _ in clusters]
        values = [float(row[metric]) for cluster in sampled for row in grouped[cluster]]
        estimates.append(statistics.mean(values))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def summarize(rows: list[dict]) -> dict:
    return {"plays": len(rows),
        "static_score_leave_top1_rate": statistics.mean(float(row["static_rank"] == 1) for row in rows),
        "static_score_leave_top1_ci": cluster_boot(rows, "static_top1"),
        "static_score_leave_top5_rate": statistics.mean(float(row["static_rank"] <= 5) for row in rows),
        "static_score_leave_top5_ci": cluster_boot(rows, "static_top5"),
        "static_score_leave_top23_rate": statistics.mean(float(row["static_rank"] <= 23) for row in rows),
        "static_score_leave_top23_ci": cluster_boot(rows, "static_top23"),
        "mean_rank": statistics.mean(row["static_rank"] for row in rows),
        "median_rank": statistics.median(row["static_rank"] for row in rows),
        "mean_best_static_minus_observed": statistics.mean(row["static_regret"] for row in rows),
        "score_only_top1_rate": statistics.mean(float(row["score_rank"] == 1) for row in rows),
        "score_only_top23_rate": statistics.mean(float(row["score_rank"] <= 23) for row in rows),
        "max_score_rate": statistics.mean(float(row["actual_max_score"]) for row in rows)}


def main() -> int:
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1164 results")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for cluster in range(1, 41):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            spread = float(game["game_summary"]["mitsake_spread"])
            outcome = "win" if spread > 0 else "loss" if spread < 0 else "draw"
            events = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                    continue
                if event.get("event") != "decision_complete" or pending is None:
                    continue
                if event.get("engine") != "Quackle Toronto":
                    pending = None
                    continue
                raw = pending["view"]
                bag = int(raw["bag_count"])
                action = event.get("action", {})
                if bag < 20 or action.get("kind") != "play":
                    pending = None
                    continue
                view = parse_view(raw, lexicon)
                plays = generate_plays(view.board, view.rack, lexicon)
                observed = next((move for move in plays if move.placement_key() == action_key(action)), None)
                if observed is None:
                    raise RuntimeError(f"illegal Quackle play c{cluster}g{game_index}")
                evaluated = []
                for move in plays:
                    leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(view.rack), move.placements)],
                                        lexicon_name=lexicon.name)
                    evaluated.append((float(move.score) + float(leave), move.score, tie_key(move), move))
                static_order = sorted(evaluated, key=lambda item: (item[0], item[1], item[2]), reverse=True)
                score_order = sorted(evaluated, key=lambda item: (item[1], item[2]), reverse=True)
                static_rank = next(i + 1 for i, item in enumerate(static_order)
                                   if item[3].placement_key() == observed.placement_key())
                score_rank = next(i + 1 for i, item in enumerate(score_order)
                                  if item[3].placement_key() == observed.placement_key())
                row = {"cluster": cluster, "game": game_index, "outcome": outcome,
                    "phase": "early" if bag >= 45 else "middle", "bag_count": bag,
                    "legal_plays": len(plays), "static_rank": static_rank, "score_rank": score_rank,
                    "static_top1": int(static_rank == 1), "static_top5": int(static_rank <= 5),
                    "static_top23": int(static_rank <= 23),
                    "static_regret": static_order[0][0] - next(item[0] for item in evaluated
                        if item[3].placement_key() == observed.placement_key()),
                    "actual_max_score": int(observed.score == max(item[1] for item in evaluated)),
                    "observed_move_key": [list(item) for item in observed.placement_key()],
                    "observed_score": observed.score,
                    "observed_leave": next(item[0] - item[1] for item in evaluated
                        if item[3].placement_key() == observed.placement_key())}
                rows.append(row)
                pending = None

    strata = {"all": summarize(rows)}
    for outcome in ("win", "loss"):
        subset = [row for row in rows if row["outcome"] == outcome]
        if subset:
            strata[outcome] = summarize(subset)
    for phase in ("early", "middle"):
        subset = [row for row in rows if row["phase"] == phase]
        if subset:
            strata[phase] = summarize(subset)
    result = {"experiment": "M1164", "status": "COMPLETE_RETROSPECTIVE_POLICY_FIT_DIAGNOSTIC",
        "clusters": len({row["cluster"] for row in rows}), "strata": strata, "records": rows,
        "limitations": ["KLV2 may differ from Quackle's internal leave evaluator",
                         "Quackle's full simulator can intentionally reject the static top move",
                         "outcome-stratified comparisons are confounded",
                         "predictive policy calibration does not prove improved root or game outcomes"],
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in (Path(__file__), Path(default_lexicon_path()),
                                ROOT / "mitsake/scrabble_engine/evaluate.py",
                                ROOT / "mitsake/scrabble_engine/moves.py")}}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment": "M1164", "strata": strata, "output": str(OUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
