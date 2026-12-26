"""M1312 bounded depth-one score/leave/reply coefficient response diagnostic."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = tuple(range(13112001, 13112009))
WEIGHTS = (0.8, 1.0, 1.2)
TRIALS = 4

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import (  # noqa: E402
    GreedyAgent,
    SearchAgent,
    _apply_score_sacrifice_guard,
    diagnostic_shared_trial_racks,
    evaluate_candidates_on_racks,
)
from scrabble_engine.evaluate import leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_max_play_score_batch,
    native_rank_search_candidates,
)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def guarded_index(moves, index: int) -> int:
    selected = _apply_score_sacrifice_guard(moves[index], moves[0], True)
    return next(i for i, move in enumerate(moves) if move.placement_key() == selected.placement_key())


def collect_root(lexicon, seed: int) -> tuple[dict, float] | None:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = {
        0: SearchAgent(seed=seed * 31, candidates=6, trials=4, rollout_depth=1,
                       candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
                       exact_endgame=True, exact_endgame_tile_threshold=6,
                       reject_score_sacrifice_override=True,
                       total_decision_deadline_ms=2000.0,
                       search_cooperative_movegen_deadline=True,
                       search_decision_deadline_reserve_ms=20.0),
        1: GreedyAgent(),
    }
    for ply in range(100):
        if game.over:
            return None
        view = game.public_view()
        if (view.player == 0 and 20 <= view.bag_count <= 45
                and view.board.tile_count() >= 10):
            moves = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
            if len(moves) == 6:
                diagnostic_seed = 13122000 + seed - SEEDS[0]
                racks = diagnostic_shared_trial_racks(
                    view.unseen, view.opponent_rack_size, TRIALS, diagnostic_seed
                )
                leave = [leave_value(remaining_letters(view.rack, move.placements),
                                     lexicon_name=view.lexicon.name) for move in moves]
                replies = []
                for move in moves:
                    after = view.board.copy()
                    for placement in move.placements:
                        from scrabble_engine.tiles import Tile
                        after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
                    replies.append([row.max_score for row in native_max_play_score_batch(
                        after, racks, view.lexicon
                    )])
                mean_reply = [sum(values) / TRIALS for values in replies]
                score = [float(move.score) for move in moves]
                base_values = [score[i] - mean_reply[i] + leave[i] for i in range(6)]
                reference = evaluate_candidates_on_racks(view, moves, racks)
                parity = all(math.isclose(a, b, rel_tol=0.0, abs_tol=1e-9)
                             for a, b in zip(base_values, reference))
                selected = {}
                for wl in WEIGHTS:
                    for wr in WEIGHTS:
                        raw = max(range(6), key=lambda i: (
                            score[i] - wr * mean_reply[i] + wl * leave[i], -i
                        ))
                        selected[f"leave={wl:.1f},reply={wr:.1f}"] = {
                            "raw_index": raw,
                            "guarded_index": guarded_index(moves, raw),
                        }
                chosen = agents[0].choose(view)
                game.apply(chosen)
                return ({
                    "game_seed": seed, "ply": ply, "bag_count": view.bag_count,
                    "board_tiles": view.board.tile_count(), "candidate_scores": score,
                    "candidate_leaves": leave, "mean_reply_scores": mean_reply,
                    "baseline_values": base_values, "baseline_reference_values": reference,
                    "baseline_parity": parity, "selected": selected,
                }, time.perf_counter())
        move = agents[view.player].choose(view)
        game.apply(move)
    return None


def main() -> int:
    out = EXP / "M1312_component_response.json"
    if out.exists():
        raise SystemExit(f"refusing output overwrite: {out}")
    started = time.perf_counter()
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lex_path)
    roots = []
    for seed in SEEDS:
        result = collect_root(lexicon, seed)
        if result is not None:
            roots.append(result[0])
    if len(roots) != len(SEEDS) or len({row["game_seed"] for row in roots}) != len(SEEDS):
        raise SystemExit(f"only collected {len(roots)}/{len(SEEDS)} distinct eligible roots")
    if not all(root["baseline_parity"] for root in roots):
        raise SystemExit("baseline component parity failed")

    baseline_key = "leave=1.0,reply=1.0"
    baseline = [root["selected"][baseline_key]["guarded_index"] for root in roots]
    cells = {}
    for wl in WEIGHTS:
        for wr in WEIGHTS:
            key = f"leave={wl:.1f},reply={wr:.1f}"
            raw_changes = sum(root["selected"][key]["raw_index"] != root["selected"][baseline_key]["raw_index"]
                              for root in roots)
            guarded_changes = sum(root["selected"][key]["guarded_index"] != baseline[i]
                                  for i, root in enumerate(roots))
            vetoes = sum(root["selected"][key]["raw_index"] != root["selected"][key]["guarded_index"]
                         for root in roots)
            cells[key] = {"raw_changes_from_baseline": raw_changes,
                          "guarded_changes_from_baseline": guarded_changes,
                          "guard_vetoes": vetoes}
    leave_only = max(cells["leave=0.8,reply=1.0"]["guarded_changes_from_baseline"],
                     cells["leave=1.2,reply=1.0"]["guarded_changes_from_baseline"])
    reply_only = max(cells["leave=1.0,reply=0.8"]["guarded_changes_from_baseline"],
                     cells["leave=1.0,reply=1.2"]["guarded_changes_from_baseline"])
    stage = "ADVANCE_TO_FRESH_TERMINAL_CONTINUATIONS" if max(leave_only, reply_only) >= 2 else "STOP_NO_USEFUL_POST_GUARD_ACTIVATION"
    payload = {
        "experiment": "M1312", "stage": stage,
        "question": "bounded leave/reply coefficient response on fixed native equity-six support and four shared public-distribution racks",
        "roots": len(roots), "game_seeds": list(SEEDS), "trial_racks_per_root": TRIALS,
        "weights": list(WEIGHTS), "score_weight": 1.0,
        "baseline_component_parity_all_roots": True,
        "leave_only_max_guarded_changes": leave_only,
        "reply_only_max_guarded_changes": reply_only,
        "cells": cells, "root_diagnostics": roots,
        "elapsed_seconds": time.perf_counter() - started,
        "source_sha256": {"runner": sha(Path(__file__).resolve()), "lexicon": sha(lex_path)},
        "strength_inference": False,
    }
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in payload.items() if k != "root_diagnostics"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
