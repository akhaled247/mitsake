"""M1127: evaluate the existing static exchange override on M1126 public views."""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
sys.path.insert(0, str(MITSAKE))
from scrabble_engine.agents import _exchange_if_strictly_better, _rank_search_candidates
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.rules import Placement

EXP = Path(__file__).resolve().parent


def parse_view(raw: dict, lexicon) -> PublicView:
    view = {
        "board": [[None if cell == "." else cell for cell in row] for row in raw["board"]],
        "rack": list(raw["rack"]), "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]), "scores": list(raw["scores"]),
        "player": 0, "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }
    return deserialize_view(view, lexicon)


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    result = {"experiment": "M1127", "status": "RETROSPECTIVE_STATIC_OVERRIDE_DIAGNOSTIC_ONLY", "arms": {}}
    quackle_exchange_contexts = Counter()
    for arm in ("M1126_control", "M1126_depth2"):
        stats = Counter()
        triggers_by_outcome = Counter()
        trigger_sizes = Counter()
        for cluster in range(1, 41):
            pair = json.loads((EXP / f"{arm}_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
            for game in pair["games"]:
                trace = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
                pending = None
                for event in trace:
                    if event.get("event") == "decision_start":
                        pending = event
                    elif event.get("event") == "decision_complete":
                        if event.get("engine") == "Quackle Toronto" and event["action"]["kind"] == "exchange":
                            view = parse_view(pending["view"], lexicon)
                            quackle_exchange_contexts["observed_exchange_turns"] += 1
                            if view.bag_count >= 7:
                                legal = generate_plays(view.board, view.rack, view.lexicon)
                                if legal:
                                    best_play = _rank_search_candidates(
                                        legal, view, candidates=1, candidate_pool="equity"
                                    )[0]
                                    override = _exchange_if_strictly_better(view, best_play)
                                    quackle_exchange_contexts["eligible_exchange_turns"] += 1
                                    quackle_exchange_contexts["static_override_would_exchange"] += override is not None
                                    quackle_exchange_contexts["static_override_matches_exchange_count"] += (
                                        override is not None and len(override.exchange) == len(event["action"].get("exchange", []))
                                    )
                        if event.get("engine") != "Mitsake":
                            continue
                        view = parse_view(pending["view"], lexicon)
                        outcome = "win" if game["game_summary"]["mitsake_spread"] > 0 else "loss"
                        stats["mitsake_decisions"] += 1
                        stats["eligible_bag_ge_7"] += view.bag_count >= 7
                        stats["current_exchange"] += event["action"]["kind"] == "exchange"
                        if view.bag_count >= 7 and event["action"]["kind"] == "play":
                            action = event["action"]
                            chosen = Move(
                                kind="play",
                                placements=tuple(Placement(int(p["row"]), int(p["col"]),
                                                           str(p["letter"]).upper(), bool(p["is_blank"]))
                                                 for p in action["placements"]),
                                score=int(event.get("score", 0)), direction=action["direction"],
                                row=int(action["row"]), col=int(action["col"]),
                            )
                            stats["eligible_play_decisions"] += 1
                            exchange = _exchange_if_strictly_better(view, chosen)
                            if exchange is not None:
                                stats["static_override_triggers"] += 1
                                triggers_by_outcome[outcome] += 1
                                trigger_sizes[len(exchange.exchange)] += 1
                        pending = None
        result["arms"][arm] = {
            "mitsake_decisions": stats["mitsake_decisions"],
            "eligible_bag_ge_7": stats["eligible_bag_ge_7"],
            "eligible_play_decisions": stats["eligible_play_decisions"],
            "recorded_forced_or_fallback_exchanges": stats["current_exchange"],
            "static_override_triggers": stats["static_override_triggers"],
            "trigger_rate_per_eligible_play": stats["static_override_triggers"] / max(1, stats["eligible_play_decisions"]),
            "triggers_by_final_game_outcome": dict(triggers_by_outcome),
            "proposed_exchange_sizes": dict(trigger_sizes),
        }
    result["quackle_exchange_turns"] = dict(quackle_exchange_contexts)
    out = EXP / "M1127_static_exchange_opportunity_expanded_results.json"
    with out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
