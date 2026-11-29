"""Seedless mechanism check for M785 game-time transfer on NWL23 roots."""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ["SCRABBLE_ENGINE"] = "rust"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402
from scrabble_engine.tiles import DISTRIBUTION, Tile  # noqa: E402


def _opening_view(lexicon, rack_text: str) -> PublicView:
    rack = tuple(Tile(letter) for letter in rack_text)
    unseen = Counter(DISTRIBUTION)
    for tile in rack:
        unseen[tile.letter] -= 1
    unseen += Counter()
    return PublicView(
        board=Board(),
        rack=rack,
        unseen=unseen,
        opponent_rack_size=7,
        bag_count=86,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def run() -> dict:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)  # Keep one-time lexicon setup outside decision timing.
    views = [
        _opening_view(lexicon, "QZJXKFV"),  # No NWL23 play; legal exchange fallback.
        _opening_view(lexicon, "HAAELRN"),  # Larger legal root for transferred work.
    ]
    result = {
        "experiment": "M785",
        "tier": "seedless mechanism isolation; not strength evidence",
        "lexicon": "NWL23",
        "official_seeds_reserved_or_used": [],
        "arms": {},
    }
    for policy in ("game_time_fixed", "game_time_bank"):
        agent = SearchAgent(
            seed=785,
            candidates=12,
            trials=64,
            rollout_depth=2,
            rollout_depth_ms_cap=6_000,
            candidate_pool="equity_score_union",
            search_clock_policy=policy,
            exact_endgame=False,
        )
        decisions = []
        for fixture_index, view in enumerate(views):
            move = agent.choose(view)
            stats = agent.last_stats
            decisions.append(
                {
                    "fixture_index": fixture_index,
                    "rack": "QZJXKFV" if fixture_index == 0 else "HAAELRN",
                    "action_kind": getattr(move, "kind", None),
                    "legal_action_returned": move is not None,
                    "assigned_cap_ms": agent.game_time_bank.assigned_caps_ms[-1],
                    "assigned_trials": agent.game_time_bank.assigned_trial_budgets[-1],
                    "completed_trials": stats.depth2_trials_full if stats else 0,
                    "stability_early_stop": stats.move_stability_early_stop if stats else False,
                    "decision_wall_ms": stats.full_decision_wall_ms if stats else None,
                    "decision_deadline_overrun_ms": (
                        stats.decision_deadline_overrun_ms if stats else None
                    ),
                    "game_bank_overrun_ms": agent.game_time_bank.overrun_ms,
                    "remaining_bank_ms": agent.game_time_bank.remaining_ms,
                    "transfer_credit_ms": agent.game_time_bank.transfer_credit_ms,
                }
            )
        result["arms"][policy] = decisions

    fixed_later = result["arms"]["game_time_fixed"][1]
    bank_later = result["arms"]["game_time_bank"][1]
    result["mechanism_checks"] = {
        "both_first_roots_use_legal_no_play_fallback": all(
            arm[0]["action_kind"] == "exchange" and arm[0]["completed_trials"] == 0
            for arm in result["arms"].values()
        ),
        "bank_later_cap_exceeds_fixed": (
            bank_later["assigned_cap_ms"] > fixed_later["assigned_cap_ms"]
        ),
        "bank_later_trial_budget_exceeds_fixed": (
            bank_later["assigned_trials"] > fixed_later["assigned_trials"]
        ),
        "bank_later_completed_trials_exceed_fixed": (
            bank_later["completed_trials"] > fixed_later["completed_trials"]
        ),
        "all_actions_returned": all(
            row["legal_action_returned"]
            for arm in result["arms"].values()
            for row in arm
        ),
        "no_deadline_or_game_overrun": all(
            (row["decision_deadline_overrun_ms"] or 0.0) <= 0.0
            and row["game_bank_overrun_ms"] <= 0.0
            for arm in result["arms"].values()
            for row in arm
        ),
        "all_caps_and_trial_budgets_within_registered_maxima": all(
            row["assigned_cap_ms"] <= 12_000
            and row["assigned_trials"] <= 128
            and row["remaining_bank_ms"] >= 0
            for arm in result["arms"].values()
            for row in arm
        ),
    }
    result["mechanism_checks"]["pass"] = all(result["mechanism_checks"].values())
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
