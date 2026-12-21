"""M1146: common-world public opponent-bingo availability screen."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.agents import _board_after, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import selection_preflight, action_key

EXP = Path(__file__).resolve().parent
FIX = EXP / "M1146_frozen_fixtures.json"
OUT = EXP / "M1146_public_bingo_exposure_results.json"
PROGRESS = EXP / "M1146_public_bingo_exposure_progress.jsonl"


def seed_for(key: str) -> int:
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


def sampled_rack(view, key: str):
    rng = random.Random(seed_for(key))
    pool = list(view.unseen.elements())
    rng.shuffle(pool)
    return [Tile("?", True) if x == "?" else Tile(x, False) for x in pool[:view.opponent_rack_size]]


def move_id(move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]


def bingo_available(board, rack, lex):
    return any(len(move.placements) == 7 for move in generate_plays(board, rack, lex))


def hier_ci(rows, seed=1146, reps=10000):
    rng = random.Random(seed)
    by_view = [r["heldout_deltas"] for r in rows]
    estimates = []
    for _ in range(reps):
        sampled = []
        for _ in by_view:
            worlds = rng.choice(by_view)
            sampled.extend(rng.choice(worlds) for _ in worlds)
        estimates.append(sum(sampled) / len(sampled))
    estimates.sort()
    return [estimates[int(.025 * reps)], estimates[int(.975 * reps) - 1]]


def main():
    started = time.perf_counter()
    lex = get_cached_lexicon(str(default_lexicon_path()))
    selected = selection_preflight(lex)
    fixtures = []
    data = []
    for row in selected:
        phase = row["phase"]
        view = parse_view(row["view"], lex)
        if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or
                view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
            raise RuntimeError(f"public inventory failed for cluster {row['cluster']}")
        legal = generate_plays(view.board, view.rack, lex)
        baseline = next((m for m in legal if m.placement_key() == action_key(row["action"])), None)
        if baseline is None or len(view.rack) != 7:
            raise RuntimeError(f"recorded move/rack preflight failed for cluster {row['cluster']}")
        roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
        if len(roots) != 6:
            raise RuntimeError("six-root preflight failed")
        if all(m.placement_key() != baseline.placement_key() for m in roots):
            roots.append(baseline)
        hash_value = row["view_action_sha256"]
        fixtures.append({"phase": phase, "cluster": row["cluster"], "view_action_sha256": hash_value,
                         "bag_count": view.bag_count, "candidate_count": len(roots),
                         "baseline_id": move_id(baseline)})
        data.append((phase, row["cluster"], hash_value, view, baseline, roots))
    FIX.write_text(json.dumps({"experiment": "M1146", "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
    PROGRESS.write_text("", encoding="utf-8")
    results = []
    for vi, (phase, cluster, view_hash, view, baseline, roots) in enumerate(data):
        worlds = [sampled_rack(view, f"M1146|{view_hash}|{wi}") for wi in range(64)]
        for rack in worlds:
            from collections import Counter
            if len(rack) != view.opponent_rack_size or Counter(t.token() for t in rack) - view.unseen:
                raise RuntimeError(f"sampled rack inventory failed, cluster {cluster}")
        discover = [[] for _ in roots]
        boards = [_board_after(view.board, move) for move in roots]
        for ri, board in enumerate(boards):
            discover[ri] = [bingo_available(board, rack, lex) for rack in worlds[:32]]
        eligible = [i for i, move in enumerate(roots) if move.score >= baseline.score - 5]
        if not eligible:
            raise RuntimeError("baseline absent from eligible roots")
        base_index = next(i for i, m in enumerate(roots) if m.placement_key() == baseline.placement_key())
        candidate_index = min(eligible, key=lambda i: (sum(discover[i]) / 32,
                                                        i != base_index, -roots[i].score, move_id(roots[i])))
        held_base = [bingo_available(boards[base_index], rack, lex) for rack in worlds[32:]]
        held_candidate = [bingo_available(boards[candidate_index], rack, lex) for rack in worlds[32:]]
        deltas = [int(c) - int(b) for b, c in zip(held_base, held_candidate)]
        results.append({"phase": phase, "cluster": cluster, "view_hash": view_hash,
                        "baseline_id": move_id(baseline), "candidate_id": move_id(roots[candidate_index]),
                        "changed": candidate_index != base_index, "baseline_score": baseline.score,
                        "candidate_score": roots[candidate_index].score,
                        "score_delta": roots[candidate_index].score - baseline.score,
                        "discovery_bingo_rate_baseline": sum(discover[base_index]) / 32,
                        "discovery_bingo_rate_candidate": sum(discover[candidate_index]) / 32,
                        "heldout_bingo_rate_baseline": sum(held_base) / 32,
                        "heldout_bingo_rate_candidate": sum(held_candidate) / 32,
                        "heldout_delta": sum(deltas) / 32, "heldout_deltas": deltas})
        PROGRESS.write_text(json.dumps({"completed_views": vi + 1, "total_views": len(data),
                                        "elapsed_seconds": time.perf_counter() - started}) + "\n", encoding="utf-8")
    mean_delta = sum(r["heldout_delta"] for r in results) / len(results)
    ci = hier_ci(results)
    phase_summary = {}
    for phase in ("early", "middle", "late"):
        subset = [r for r in results if r["phase"] == phase]
        phase_summary[phase] = {"n": len(subset), "changed": sum(r["changed"] for r in subset),
                                "mean_bingo_delta": sum(r["heldout_delta"] for r in subset) / len(subset),
                                "mean_score_delta": sum(r["score_delta"] for r in subset) / len(subset)}
    report = {"experiment": "M1146", "status": "COMPLETE_PUBLIC_WORLD_PROXY_SCREEN",
              "runtime_seconds": time.perf_counter() - started, "view_count": len(results),
              "changed_views": sum(r["changed"] for r in results), "mean_heldout_bingo_delta": mean_delta,
              "hierarchical_95_ci": ci,
              "mean_score_delta": sum(r["score_delta"] for r in results) / len(results),
              "phase_summary": phase_summary, "results": results,
              "lexicon_path": str(default_lexicon_path()),
              "limitations": ["proxy measures bingo availability, not chosen opponent play or game outcome",
                              "candidate roots are limited to six KLV-equity roots plus the recorded action",
                              "M1126 views are development data; no fresh strength inference"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))


if __name__ == "__main__":
    main()
