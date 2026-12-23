from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1346_scoreless_termination_exposure_preregistration.md"
RESULT = EXP / "M1346_scoreless_termination_exposure_census.json"


def state_id(view: dict) -> str:
    public = {
        "board": view.get("board"),
        "bag_count": view.get("bag_count"),
        "consecutive_zeros": view.get("consecutive_zeros"),
        "scores": view.get("scores"),
        "player": view.get("actor_seat"),
        "own_rack": view.get("rack"),
    }
    raw = json.dumps(public, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def main() -> None:
    if not PREREG.is_file() or RESULT.exists():
        raise RuntimeError("preregistration missing or result already exists")
    eligible: dict[int, list[dict]] = {4: [], 5: []}
    trace_count = 0
    decisions = 0
    for cluster in range(1, 41):
        summary_path = EXP / f"M1126_control_cluster{cluster:02d}.summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
        for game_index, game in enumerate(summary["games"]):
            trace = (EXP / game["trace"]).resolve()
            trace_count += 1
            with trace.open(encoding="utf-8") as stream:
                for event_index, line in enumerate(stream):
                    event = json.loads(line)
                    if event.get("engine") != "Mitsake" or event.get("event") != "decision_start":
                        continue
                    view = event.get("view") or {}
                    zeros = int(view.get("consecutive_zeros", 0))
                    decisions += 1
                    if zeros not in eligible:
                        continue
                    eligible[zeros].append({
                        "cluster": cluster,
                        "game_index": game_index,
                        "event_index": event_index,
                        "bag_empty": int(view.get("bag_count", -1)) == 0,
                        "bag_count": int(view.get("bag_count", -1)),
                        "state_sha256": state_id(view),
                    })
    counts = Counter()
    for zeros, records in eligible.items():
        for row in records:
            counts[(zeros, row["bag_empty"])] += 1
    five_clusters = sorted({r["cluster"] for r in eligible[5]})
    result = {
        "experiment": "M1346",
        "stage": "public_scoreless_termination_exposure_census",
        "strength_inference_permitted": False,
        "outcomes_read": False,
        "trace_scope": "M1126 control public decision_start.view only; 40 clusters",
        "trace_files": trace_count,
        "decision_views_scanned": decisions,
        "streak_4": {
            "n": len(eligible[4]),
            "empty_bag": counts[(4, True)],
            "nonempty_bag": counts[(4, False)],
            "clusters": len({r["cluster"] for r in eligible[4]}),
        },
        "streak_5": {
            "n": len(eligible[5]),
            "empty_bag": counts[(5, True)],
            "nonempty_bag": counts[(5, False)],
            "clusters": len(five_clusters),
            "advance_gate_passed": len(eligible[5]) >= 10 and len(five_clusters) >= 5,
        },
        "records": eligible,
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    main()
