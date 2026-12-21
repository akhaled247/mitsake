"""Descriptive action mix on completed M1126 games; not a strength test."""
from __future__ import annotations

import json
import os
import statistics
from pathlib import Path

EXP = Path(__file__).resolve().parent


def main() -> int:
    report = {"experiment": "M1126", "status": "POSTHOC_DESCRIPTIVE_ONLY", "arms": {}}
    for prefix in ("M1126_control", "M1126_depth2"):
        games = []
        for i in range(1, 41):
            pair = json.loads((EXP / f"{prefix}_cluster{i:02d}.summary.json").read_text(encoding="utf-8"))
            for result in pair["games"]:
                trace = [json.loads(line) for line in (EXP / result["trace"]).read_text(encoding="utf-8").splitlines()]
                actors = {}
                moves = {"Mitsake": [], "Quackle Toronto": []}
                for event in trace:
                    if event.get("event") == "decision_start":
                        actors[int(event["actor_seat"])] = event["engine"]
                    elif event.get("event") == "decision_complete":
                        engine = event["engine"]
                        action = event["action"]
                        moves[engine].append({
                            "score": float(event.get("score", 0)),
                            "bingo": action.get("kind") == "play" and len(action.get("placements", [])) == 7,
                            "exchange": action.get("kind") == "exchange",
                        })
                # Terminal spread is Mitsake's; winner/loser actor mix stays explicit.
                spread = result["game_summary"]["mitsake_spread"]
                games.append({"spread": spread, "moves": moves})
        arm = {}
        for engine in ("Mitsake", "Quackle Toronto"):
            all_moves = [move for game in games for move in game["moves"][engine]]
            by_result = {}
            for label, predicate in (("Mitsake_win", lambda g: g["spread"] > 0),
                                     ("draw", lambda g: g["spread"] == 0),
                                     ("Mitsake_loss", lambda g: g["spread"] < 0)):
                selected = [move for game in games if predicate(game) for move in game["moves"][engine]]
                by_result[label] = {
                    "games": sum(predicate(g) for g in games),
                    "moves": len(selected),
                    "bingos": sum(m["bingo"] for m in selected),
                    "bingos_per_100_moves": 100 * sum(m["bingo"] for m in selected) / max(1, len(selected)),
                    "exchanges": sum(m["exchange"] for m in selected),
                    "mean_score_per_turn": statistics.fmean(m["score"] for m in selected) if selected else None,
                }
            arm[engine] = by_result
        report["arms"][prefix] = arm
    target = EXP / "M1126_posthoc_diagnostic.json"
    with target.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
