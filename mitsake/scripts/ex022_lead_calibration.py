"""EX-022: freeze T as the median override lead. Floor stays off."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import os
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import HeuristicAgent, SearchAgent
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import ENDGAME_DOUBLE, TURN_GUARD, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation


def _top_note(view) -> str | None:
    plays = generate_plays(view.board, view.rack, view.lexicon)
    if not plays:
        return None
    top = max(plays, key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)))
    return notation(view.board, top)


def collect(lexicon, seed: int) -> list[float]:
    leads: list[float] = []
    for index in range(4):
        game_seed = seed + index
        search_starts = index % 2 == 0
        game = Game.new(lexicon, seed=game_seed, endgame_mode=ENDGAME_DOUBLE)
        heuristic = HeuristicAgent()
        playing = SearchAgent(seed=game_seed, candidates=6, trials=4, exact_endgame=True)
        ply = 0
        while game.end_reason is None and ply < TURN_GUARD:
            view = game.public_view()
            search_to_move = (game.turn == 0) if search_starts else (game.turn == 1)
            top = _top_note(view)
            if search_to_move:
                move = playing.choose(view)
                lead = playing.last_rollout_lead
                agent_move = move
            else:
                shadow = SearchAgent(seed=game_seed * 1000 + ply, candidates=6, trials=4, exact_endgame=True)
                agent_move = shadow.choose(view)
                lead = shadow.last_rollout_lead
                move = heuristic.choose(view)
            if top is not None and lead is not None and notation(view.board, agent_move) != top:
                leads.append(lead)
            game.apply(move if not search_to_move else agent_move)
            ply += 1
    return leads


def main() -> None:
    out = AI_VAULT_ROOT / "experiments" / "EX-022_lead_calibration_2026-10-13.json"
    if out.exists():
        print(f"refusing to overwrite {out}", file=sys.stderr)
        raise SystemExit(2)
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    leads = collect(lexicon, 20261130)
    report = {
        "seed": 20261130,
        "games": 4,
        "override_leads": len(leads),
        "T": statistics.median(leads) if leads else None,
        "movegen_backend": "native" if os.environ.get("SCRABBLE_NATIVE") == "1" else "python",
    }
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
