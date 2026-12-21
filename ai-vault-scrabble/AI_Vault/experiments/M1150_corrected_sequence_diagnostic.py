"""M1150 integrity repair: keep score lead in Mitsake's fixed seat."""
from __future__ import annotations

import hashlib
import json
import time
from collections import Counter
from pathlib import Path

EXP = Path(__file__).resolve().parent
FIX = EXP / "M1150_frozen_positive_lead_losses.json"
OUT = EXP / "M1150_corrected_sequence_results.json"


def main():
    if OUT.exists():
        raise RuntimeError("corrected M1150 result already exists; refusing overwrite")
    started = time.perf_counter()
    fixture = json.loads(FIX.read_text(encoding="utf-8"))
    rows = []
    for frozen in fixture["games"]:
        events = [json.loads(line) for line in (EXP / frozen["trace"]).read_text(encoding="utf-8").splitlines()]
        pairs, pending = [], None
        for event in events:
            if event.get("event") == "decision_start":
                pending = event
            elif event.get("event") == "decision_complete" and pending is not None:
                if event.get("engine") != pending.get("engine") or event.get("valid") is False:
                    raise RuntimeError(f"invalid decision pair in {frozen['trace']}")
                pairs.append((pending, event))
                pending = None
        start_index = next((i for i, (start, _) in enumerate(pairs)
                            if start.get("engine") == "Mitsake" and int(start["view"]["bag_count"]) <= 7), None)
        if start_index is None:
            raise RuntimeError("frozen entry view missing")
        mitsake_seat = int(pairs[start_index][0]["actor_seat"])
        initial = pairs[start_index][0]["view"]["scores"]
        entry_lead = int(initial[mitsake_seat]) - int(initial[1 - mitsake_seat])
        if entry_lead != frozen["entry_lead"]:
            raise RuntimeError("frozen entry lead mismatch")
        transitions, first_cross = [], None
        post_bingos = {"Mitsake": [], "Quackle Toronto": []}
        post_points = {"Mitsake": 0, "Quackle Toronto": 0}
        terminal_seen = False
        lead_after_last = entry_lead
        for start, complete in pairs[start_index:]:
            actor = complete["engine"]
            view = start["view"]
            scores = view["scores"]
            lead = int(scores[mitsake_seat]) - int(scores[1 - mitsake_seat])
            action = complete.get("action", {})
            score = int(complete.get("score", 0) or 0)
            if actor == "Mitsake":
                if int(start["actor_seat"]) != mitsake_seat:
                    raise RuntimeError("Mitsake seat changed within game")
                after = lead + score
            else:
                if int(start["actor_seat"]) != 1 - mitsake_seat:
                    raise RuntimeError("opponent seat changed within game")
                after = lead - score
            bingo = action.get("kind") == "play" and len(action.get("placements", [])) == 7
            transitions.append({"actor": actor, "bag_count": int(view["bag_count"]), "lead_before": lead,
                                "action": complete.get("notation"), "kind": action.get("kind"),
                                "score": score, "bingo": bingo, "lead_after_move_points": after,
                                "game_over": bool(complete.get("game_over"))})
            post_points[actor] += score
            if bingo:
                post_bingos[actor].append(score)
            if first_cross is None and lead > 0 and after <= 0:
                first_cross = {"actor": actor, "action": complete.get("notation"), "score": score,
                               "bingo": bingo, "bag_count": int(view["bag_count"])}
            lead_after_last = after
            terminal_seen = terminal_seen or bool(complete.get("game_over"))
        if not terminal_seen:
            raise RuntimeError("trace did not reach terminal action")
        adjustment = int(frozen["terminal_spread"]) - lead_after_last
        if first_cross and first_cross["actor"] == "Quackle Toronto" and first_cross["bingo"]:
            classification = "first_crossover_quackle_bingo"
        elif first_cross and first_cross["actor"] == "Quackle Toronto":
            classification = "first_crossover_quackle_nonbingo"
        elif first_cross:
            classification = "first_crossover_mitsake_action"
        elif adjustment < 0:
            classification = "no_move_crossover_terminal_adjustment"
        else:
            classification = "other"
        rows.append({**frozen, "first_crossover": first_cross, "classification": classification,
                     "lead_after_last_move_points": lead_after_last, "terminal_adjustment": adjustment,
                     "large_losing_terminal_adjustment": adjustment <= -20,
                     "post_entry_bingos": post_bingos, "post_entry_play_points": post_points,
                     "transitions": transitions})
    result = {"experiment": "M1150", "status": "CORRECTED_AFTER_INTEGRITY_STOP",
              "correction": "Mitsake fixed-seat score perspective on every transition; original criteria unchanged",
              "summary": {"games": len(rows), "classifications": dict(Counter(r["classification"] for r in rows)),
                          "large_losing_terminal_adjustments": sum(r["large_losing_terminal_adjustment"] for r in rows),
                          "quackle_bingo_games": sum(bool(r["post_entry_bingos"]["Quackle Toronto"]) for r in rows),
                          "mitsake_bingo_games": sum(bool(r["post_entry_bingos"]["Mitsake"]) for r in rows),
                          "total_quackle_bingos": sum(len(r["post_entry_bingos"]["Quackle Toronto"]) for r in rows),
                          "total_mitsake_bingos": sum(len(r["post_entry_bingos"]["Mitsake"]) for r in rows)},
              "runtime_seconds": time.perf_counter() - started, "rows": rows,
              "sha256": {str(Path(__file__)): hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                         str(FIX): hashlib.sha256(FIX.read_bytes()).hexdigest()},
              "limitations": ["retrospective sequence, not counterfactual policy value",
                              "terminal rack adjustment is residual after logged move scores",
                              "no exact hidden rack was read"]}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
