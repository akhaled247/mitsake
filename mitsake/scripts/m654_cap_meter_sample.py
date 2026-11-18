"""Small descriptive M654 timing sample on the frozen telemetry fixture."""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile


OUTPUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-654_cap_meter_timing_samples.json"
WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE"])


def make_view() -> PublicView:
    return PublicView(
        board=Board(),
        rack=tuple(Tile(letter) for letter in "ATESRIN"),
        unseen=Counter({"E": 7, "S": 3, "R": 2, "A": 5, "T": 4}),
        opponent_rack_size=7,
        bag_count=40,
        scores=(0, 0),
        player=0,
        lexicon=WORDS,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def main() -> None:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    rows = []
    for cap in (0.0, 1e9):
        for repetition in range(10):
            agent = SearchAgent(
                seed=9,
                candidates=2,
                trials=2,
                exact_endgame=False,
                rollout_depth=2,
                rollout_depth_ms_cap=cap,
                candidate_pool="equity_score_union",
            )
            move = agent.choose(make_view())
            stats = agent.last_stats
            if stats is None:
                raise RuntimeError("missing search stats")
            rows.append({
                "cap_ms": cap,
                "repetition": repetition,
                "move": str(move),
                "effective_cap_ms": stats.depth2_effective_cap_ms,
                "cap_meter_elapsed_ms": stats.depth2_cap_meter_elapsed_ms,
                "depth2_cap_hit": stats.depth2_cap_hit,
                "depth2_trials_full": stats.depth2_trials_full,
                "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
                "native_search_call_ms": stats.native_search_call_ms,
                "root_movegen_ms": stats.root_movegen_ms,
            })
    OUTPUT.write_text(json.dumps({
        "experiment_id": "M-654",
        "scope": "descriptive deterministic-fixture runtime sample only",
        "fixture": "empty board; rack ATESRIN; seed 9; 2 candidates x 2 trials",
        "rows": rows,
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(ROOT)),
        "rows": len(rows),
        "all_moves_match_prechange_baseline": all(
            row["move"] == (
                "Move(kind='play', placements=(Placement(row=7, col=7, letter='T', is_blank=False), Placement(row=8, col=7, letter='E', is_blank=False), Placement(row=9, col=7, letter='A', is_blank=False)), score=6, words=('TEA',), main_word='TEA', direction='V', row=7, col=7, exchange=())"
                if row["cap_ms"] == 0.0 else
                "Move(kind='play', placements=(Placement(row=7, col=7, letter='T', is_blank=False), Placement(row=7, col=8, letter='E', is_blank=False), Placement(row=7, col=9, letter='A', is_blank=False)), score=6, words=('TEA',), main_word='TEA', direction='H', row=7, col=7, exchange=())"
            ) for row in rows
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
