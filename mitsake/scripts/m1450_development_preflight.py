"""M1450 outcome-blind public-view timing/activation preflight.

Reads only public_view_before fields from 60 distinct M1372 game clusters; no
terminal score, spread, W/D/L, or opponent hidden field is read.  Installs the
explicit M1450 runtime accelerator for candidate timing and verifies legacy
reproduction/parity on the same views.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.game import Game, PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m1450_opponent_leave import (  # noqa: E402
    install_fast_opponent_leave,
    restore_original_opponent_leave,
)
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PANEL = EXP / "M1372_main.panel.json"
TURNS = EXP / "M1372_main.turns.jsonl"
OUT = EXP / "M1450_development_preflight.json"
N_ROOTS = 60


def board_from(rows):
    from scrabble_engine.board import Board

    board = Board()
    for row_index, row in enumerate(rows):
        for col_index, token in enumerate(row):
            if token is not None:
                text = str(token)
                board.place(
                    row_index,
                    col_index,
                    Tile(text.upper(), text.islower()),
                )
    return board


def load_views():
    panel = json.loads(PANEL.read_text(encoding="utf-8-sig"))
    clusters = {int(g["index"]): int(g["pairing_key"]) for g in panel["games_detail"]}
    rows = []
    seen = set()
    with TURNS.open(encoding="utf-8-sig") as stream:
        for line in stream:
            row = json.loads(line)
            if row.get("agent_id") != "search" or row.get("move_kind") != "play":
                continue
            cluster = clusters[int(row["game_index"])]
            if cluster in seen:
                continue
            seen.add(cluster)
            rows.append(row)
            if len(rows) == N_ROOTS:
                break
    return rows


def view_from(row, lexicon):
    v = row["public_view_before"]
    board = board_from(v["board"])
    rack = tuple(Tile(str(t).upper(), str(t) == "?") for t in v["rack"])
    unseen = Counter({str(k): int(val) for k, val in v["unseen"].items()})
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=int(v["opponent_rack_size"]),
        bag_count=int(v["bag_count"]),
        scores=tuple(int(x) for x in v["scores"]),
        player=int(v["player"]),
        lexicon=lexicon,
        endgame_mode=str(v.get("endgame_mode", "wespa_double")),
        consecutive_zeros=int(v["consecutive_zeros"]),
    )


def action_key(move):
    from scrabble_engine.moves import notation

    return (move.kind, move.score, move.placements, move.exchange)


def main() -> int:
    if not PANEL.is_file() or not TURNS.is_file():
        raise SystemExit("M1450 preflight inputs missing")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = load_views()
    if len(rows) != N_ROOTS:
        raise SystemExit(f"wanted {N_ROOTS} roots, found {len(rows)}")
    control_times, candidate_times = [], []
    changed = 0
    double_changed = 0
    legacy_repro = 0
    trial_counts = []
    for index, row in enumerate(rows):
        view = view_from(row, lexicon)
        seed = 1450001 + index
        control = SearchAgent(
            seed=seed, candidates=6, trials=4, rollout_depth=1,
            exact_endgame=True, exact_endgame_tile_threshold=6,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
            rollout_utility="legacy",
        )
        t0 = time.perf_counter()
        base_move = control.choose(view)
        control_times.append((time.perf_counter() - t0) * 1000.0)
        restore_original_opponent_leave()
        candidate = SearchAgent(
            seed=seed, candidates=6, trials=4, rollout_depth=1,
            exact_endgame=True, exact_endgame_tile_threshold=6,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
            rollout_utility="legacy_minus_opponent_leave",
        )
        install_fast_opponent_leave()
        t0 = time.perf_counter()
        candidate_move = candidate.choose(view)
        candidate_times.append((time.perf_counter() - t0) * 1000.0)
        trial_counts.append(int(getattr(candidate.last_stats, "simulations", -1)))
        candidate_key = (candidate_move.kind, candidate_move.placements, candidate_move.exchange)
        base_key = (base_move.kind, base_move.placements, base_move.exchange)
        changed += candidate_key != base_key
        # Patched legacy parity: compare patched legacy with the native legacy action.
        patched_legacy = SearchAgent(
            seed=seed, candidates=6, trials=4, rollout_depth=1,
            exact_endgame=True, exact_endgame_tile_threshold=6,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
            rollout_utility="legacy",
        ).choose(view)
        patched_key = (
            patched_legacy.kind,
            patched_legacy.placements,
            patched_legacy.exchange,
        )
        legacy_repro += patched_key == base_key
        restore_original_opponent_leave()
    if any(count != 24 for count in trial_counts):
        raise SystemExit(f"candidate incomplete trials: {sorted(set(trial_counts))}")
    result = {
        "experiment": "M1450",
        "stage": "development_preflight_complete",
        "roots": len(rows),
        "source_panel_sha256": hashlib.sha256(PANEL.read_bytes()).hexdigest(),
        "source_turns_sha256": hashlib.sha256(TURNS.read_bytes()).hexdigest(),
        "action_changed_roots": changed,
        "legacy_patched_reproduction": legacy_repro,
        "candidate_trials_all_24": True,
        "control_ms": {
            "mean": statistics.fmean(control_times),
            "median": statistics.median(control_times),
            "p95": sorted(control_times)[int(0.95 * (len(control_times) - 1))],
            "max": max(control_times),
        },
        "candidate_ms": {
            "mean": statistics.fmean(candidate_times),
            "median": statistics.median(candidate_times),
            "p95": sorted(candidate_times)[int(0.95 * (len(candidate_times) - 1))],
            "max": max(candidate_times),
            "over_1000": sum(value > 1000 for value in candidate_times),
            "over_2000": sum(value > 2000 for value in candidate_times),
        },
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
