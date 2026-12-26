"""M1461 outcome-blind diagnostic: champion dependence on unseen Counter order.

Reads only M1372 public_view_before fields (no outcomes/hidden fields). Builds
equivalent PublicViews with identical board/rack/unseen counts but different
Counter key insertion orders and runs the unchanged default SearchAgent with
the same seed, recording whether selected actions differ.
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
from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PANEL = EXP / "M1372_main.panel.json"
TURNS = EXP / "M1372_main.turns.jsonl"
OUT = EXP / "M1461_unseen_order_diagnostic.json"
N_ROOTS = 60


def load_rows():
    panel = json.loads(PANEL.read_text(encoding="utf-8-sig"))
    clusters = {int(g["index"]): int(g["pairing_key"]) for g in panel["games_detail"]}
    rows, seen = [], set()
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


def make_view(row, lexicon, order):
    v = row["public_view_before"]
    board = Board()
    for r, board_row in enumerate(v["board"]):
        for c, token in enumerate(board_row):
            if token is not None:
                text = str(token)
                board.place(r, c, Tile(text.upper(), text.islower()))
    rack = tuple(Tile(str(t).upper(), str(t) == "?") for t in v["rack"])
    base = {str(k): int(val) for k, val in v["unseen"].items()}
    if order == "original":
        items = list(base.items())
    elif order == "sorted":
        items = sorted(base.items())
    elif order == "reversed":
        items = list(reversed(list(base.items())))
    elif order == "descending":
        items = sorted(base.items(), reverse=True)
    else:
        raise ValueError(order)
    unseen = Counter()
    for key, value in items:
        unseen[key] = value
    return PublicView(
        board=board, rack=rack, unseen=unseen,
        opponent_rack_size=int(v["opponent_rack_size"]),
        bag_count=int(v["bag_count"]),
        scores=tuple(int(x) for x in v["scores"]),
        player=int(v["player"]), lexicon=lexicon,
        endgame_mode=str(v.get("endgame_mode", "wespa_double")),
        consecutive_zeros=int(v["consecutive_zeros"]),
    )


def move_key(move):
    return (move.kind, move.placements, move.exchange)


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = load_rows()
    if len(rows) != N_ROOTS:
        raise SystemExit(f"wanted {N_ROOTS} roots, found {len(rows)}")
    orders = ("original", "reversed", "descending")
    counts = {order: 0 for order in orders}
    times = {order: [] for order in orders}
    for index, row in enumerate(rows):
        seed = 1461001 + index
        canonical_view = make_view(row, lexicon, "sorted")
        canonical = SearchAgent(
            seed=seed, candidates=6, trials=4, rollout_depth=1,
            exact_endgame=True, exact_endgame_tile_threshold=6,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        ).choose(canonical_view)
        canonical_key = move_key(canonical)
        for order in orders:
            view = make_view(row, lexicon, order)
            t0 = time.perf_counter()
            move = SearchAgent(
                seed=seed, candidates=6, trials=4, rollout_depth=1,
                exact_endgame=True, exact_endgame_tile_threshold=6,
                total_decision_deadline_ms=2000.0,
                search_decision_deadline_reserve_ms=20.0,
                search_cooperative_movegen_deadline=True,
            ).choose(view)
            times[order].append((time.perf_counter() - t0) * 1000.0)
            counts[order] += int(move_key(move) != canonical_key)
    # Fresh local games: live Game.public_view Counter insertion order (derived
    # from hidden rack/bag order) vs canonical sorted Counter order.
    from scrabble_engine.game import Game

    fresh_differences = 0
    fresh_examples = []
    for offset in range(N_ROOTS):
        seed = 914610001 + offset
        game = Game.new(lexicon, seed=seed)
        greedy = GreedyAgent()
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        live_view = game.public_view()
        canonical = Counter({k: live_view.unseen[k] for k in sorted(live_view.unseen)})
        canonical_view = PublicView(
            board=live_view.board, rack=live_view.rack, unseen=canonical,
            opponent_rack_size=live_view.opponent_rack_size,
            bag_count=live_view.bag_count, scores=live_view.scores,
            player=live_view.player, lexicon=live_view.lexicon,
            endgame_mode=live_view.endgame_mode,
            consecutive_zeros=live_view.consecutive_zeros,
        )
        kwargs = dict(
            seed=seed ^ 0xA1461, candidates=6, trials=4, rollout_depth=1,
            exact_endgame=True, exact_endgame_tile_threshold=6,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
        live_move = SearchAgent(**kwargs).choose(live_view)
        canonical_move = SearchAgent(**kwargs).choose(canonical_view)
        if move_key(live_move) != move_key(canonical_move):
            fresh_differences += 1
            if len(fresh_examples) < 5:
                fresh_examples.append(seed)
    result = {
        "experiment": "M1461",
        "stage": "outcome_blind_unseen_order_diagnostic",
        "roots": len(rows),
        "orders": orders,
        "action_difference_vs_sorted": counts,
        "difference_rates_vs_sorted": {k: v / len(rows) for k, v in counts.items()},
        "timing_ms": {
            order: {
                "mean": statistics.fmean(values),
                "median": statistics.median(values),
                "max": max(values),
            }
            for order, values in times.items()
        },
        "fresh_game_live_vs_sorted": {
            "games": N_ROOTS,
            "action_differences": fresh_differences,
            "difference_rate": fresh_differences / N_ROOTS,
            "example_seeds_capped": fresh_examples,
        },
        "source": {
            "panel_sha256": hashlib.sha256(PANEL.read_bytes()).hexdigest(),
            "turns_sha256": hashlib.sha256(TURNS.read_bytes()).hexdigest(),
        },
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
