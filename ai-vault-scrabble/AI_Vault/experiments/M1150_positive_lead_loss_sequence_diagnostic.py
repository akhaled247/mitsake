"""M1150 classify score reversals after positive late-entry leads."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

EXP = Path(__file__).resolve().parent
SOURCE = EXP / "M1149_loss_endgame_entry_results.json"
FIX = EXP / "M1150_frozen_positive_lead_losses.json"
OUT = EXP / "M1150_positive_lead_loss_sequence_results.json"
PROGRESS = EXP / "M1150_positive_lead_loss_sequence_progress.jsonl"


def main():
    if any(path.exists() for path in (FIX, OUT)):
        raise RuntimeError("M1150 artifacts already exist; refusing overwrite")
    started = time.perf_counter()
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    cohort = [r for r in source["rows"] if r["outcome"] == "loss" and
              r["entry_lead_bag_le_7"] is not None and r["entry_lead_bag_le_7"] > 0]
    fixture = [{"cluster": r["cluster"], "trace": r["trace"], "entry_lead": r["entry_lead_bag_le_7"],
                "entry_bag": r["entry_bag_le_7"], "terminal_spread": r["spread"]} for r in cohort]
    FIX.write_text(json.dumps({"experiment": "M1150", "status": "FROZEN_BEFORE_POST_ENTRY_ANALYSIS",
                               "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                               "games": fixture}, indent=2) + "\n", encoding="utf-8")
    PROGRESS.write_text("", encoding="utf-8")
    rows = []
    for index, frozen in enumerate(fixture, 1):
        events = [json.loads(line) for line in (EXP / frozen["trace"]).read_text(encoding="utf-8").splitlines()]
        pairs = []
        pending = None
        for event in events:
            if event.get("event") == "decision_start":
                pending = event
            elif event.get("event") == "decision_complete" and pending is not None:
                if event.get("engine") != pending.get("engine") or event.get("valid") is False:
                    raise RuntimeError(f"invalid actor/action pair in {frozen['trace']}")
                pairs.append((pending, event))
                pending = None
        start_index = next((i for i, (start, _) in enumerate(pairs)
                            if start.get("engine") == "Mitsake" and int(start["view"]["bag_count"]) <= 7), None)
        if start_index is None:
            raise RuntimeError(f"frozen loss lacks bag<=7 decision: {frozen['trace']}")
        start, _ = pairs[start_index]
        seat = int(start["actor_seat"])
        initial_lead = int(start["view"]["scores"][seat]) - int(start["view"]["scores"][1 - seat])
        if initial_lead != frozen["entry_lead"]:
            raise RuntimeError(f"entry lead changed for {frozen['trace']}")
        transitions = []
        first_cross = None
        lead_after_last = initial_lead
        post_bingos = {"Mitsake": [], "Quackle Toronto": []}
        post_points = {"Mitsake": 0, "Quackle Toronto": 0}
        terminal_seen = False
        for decision_start, complete in pairs[start_index:]:
            actor = complete["engine"]
            view = decision_start["view"]
            actor_seat = int(decision_start["actor_seat"])
            lead = int(view["scores"][actor_seat]) - int(view["scores"][1 - actor_seat])
            if actor == "Mitsake" and not transitions and lead != initial_lead:
                raise RuntimeError("first post-entry score state mismatched frozen lead")
            action = complete.get("action", {})
            score = int(complete.get("score", 0) or 0)
            after = lead + score if actor == "Mitsake" else lead - score
            bingo = action.get("kind") == "play" and len(action.get("placements", [])) == 7
            transition = {"actor": actor, "bag_count": int(view["bag_count"]), "lead_before": lead,
                          "action": complete.get("notation"), "kind": action.get("kind"),
                          "score": score, "bingo": bingo, "lead_after_move_points": after,
                          "game_over": bool(complete.get("game_over"))}
            transitions.append(transition)
            if actor in post_points:
                post_points[actor] += score
                if bingo:
                    post_bingos[actor].append(score)
            if first_cross is None and lead > 0 and after <= 0:
                first_cross = {"actor": actor, "action": complete.get("notation"), "score": score,
                               "bingo": bingo, "bag_count": int(view["bag_count"])}
            lead_after_last = after
            terminal_seen = terminal_seen or bool(complete.get("game_over"))
        if not terminal_seen:
            raise RuntimeError(f"sequence did not reach terminal action: {frozen['trace']}")
        terminal_adjustment = frozen["terminal_spread"] - lead_after_last
        if lead_after_last != frozen["terminal_spread"] and terminal_adjustment == 0:
            raise RuntimeError("terminal spread inconsistency")
        if first_cross and first_cross["actor"] == "Quackle Toronto" and first_cross["bingo"]:
            classification = "first_crossover_quackle_bingo"
        elif first_cross and first_cross["actor"] == "Quackle Toronto":
            classification = "first_crossover_quackle_nonbingo"
        elif first_cross:
            classification = "first_crossover_mitsake_action"
        elif terminal_adjustment < 0:
            classification = "no_move_crossover_terminal_adjustment"
        else:
            classification = "other"
        rows.append({**frozen, "first_crossover": first_cross, "classification": classification,
                     "lead_after_last_move_points": lead_after_last, "terminal_adjustment": terminal_adjustment,
                     "large_losing_terminal_adjustment": terminal_adjustment <= -20,
                     "post_entry_bingos": post_bingos, "post_entry_play_points": post_points,
                     "transitions": transitions})
        PROGRESS.write_text(json.dumps({"completed_games": index, "total_games": len(fixture),
                                        "elapsed_seconds": time.perf_counter() - started}) + "\n", encoding="utf-8")
    from collections import Counter
    summary = {"games": len(rows), "classifications": dict(Counter(r["classification"] for r in rows)),
               "large_losing_terminal_adjustments": sum(r["large_losing_terminal_adjustment"] for r in rows),
               "quackle_bingo_games": sum(bool(r["post_entry_bingos"]["Quackle Toronto"]) for r in rows),
               "mitsake_bingo_games": sum(bool(r["post_entry_bingos"]["Mitsake"]) for r in rows),
               "total_quackle_bingos": sum(len(r["post_entry_bingos"]["Quackle Toronto"]) for r in rows),
               "total_mitsake_bingos": sum(len(r["post_entry_bingos"]["Mitsake"]) for r in rows)}
    script = Path(__file__)
    result = {"experiment": "M1150", "status": "COMPLETE_RETROSPECTIVE_SEQUENCE_DIAGNOSTIC",
              "summary": summary, "rows": rows, "runtime_seconds": time.perf_counter() - started,
              "sha256": {str(script): hashlib.sha256(script.read_bytes()).hexdigest(),
                         str(SOURCE): hashlib.sha256(SOURCE.read_bytes()).hexdigest()},
              "limitations": ["retrospective sequence, not counterfactual policy value",
                              "played action score omits terminal rack adjustment",
                              "cannot attribute lead reversal to a move alternative"]}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
