"""M1147 common-world board-conditioned next-turn bingo diagnostic."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.agents import _board_after, _draw_tiles, _rank_search_candidates, _subtract_keys, _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, generate_plays_best
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key, selection_preflight

EXP = Path(__file__).resolve().parent
FIX = EXP / "M1147_frozen_fixtures.json"
OUT = EXP / "M1147_board_conditioned_bingo_results.json"
PROGRESS = EXP / "M1147_board_conditioned_bingo_progress.jsonl"
SAMPLES = 128


def seed_for(key: str) -> int:
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


def root_id(move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]


def sampled_world(view, key):
    rng = random.Random(seed_for(key + "|opponent-rack"))
    pool = list(view.unseen.elements())
    rng.shuffle(pool)
    opponent = pool[:view.opponent_rack_size]
    bag = pool[view.opponent_rack_size:]
    draw_rng = random.Random(seed_for(key + "|refill-order"))
    draw_rng.shuffle(bag)
    return (["?" if x == "?" else x for x in opponent], ["?" if x == "?" else x for x in bag])


def as_tiles(keys):
    from scrabble_engine.tiles import Tile
    return [Tile("?", True) if x == "?" else Tile(x, False) for x in keys]


def simulate(view, move, opp_keys, bag_keys):
    opponent = as_tiles(opp_keys)
    bag = {}
    from collections import Counter
    bag = Counter(bag_keys)
    board = _board_after(view.board, move)
    our_rack = _tiles_after_play(list(view.rack), move.placements)
    need = min(max(0, 7 - len(our_rack)), sum(bag.values()))
    draw_keys = bag_keys[:need]
    if draw_keys:
        _subtract_keys(bag, draw_keys)
        our_rack.extend(as_tiles(draw_keys))
    reply = generate_plays_best(board, opponent, view.lexicon).best
    if reply is not None:
        board = _board_after(board, reply)
        opponent = _tiles_after_play(opponent, reply.placements)
    legal_bingo = len(our_rack) == 7 and any(
        len(candidate.placements) == 7 for candidate in generate_plays(board, our_rack, view.lexicon))
    if board.tile_count() + len(our_rack) + len(opponent) + sum(bag.values()) != 100:
        raise RuntimeError("post-reply tile conservation failed")
    return legal_bingo, (reply.score if reply else 0), len(our_rack), sum(bag.values())


def spearman(xs, ys):
    def ranks(values):
        order = sorted(range(len(values)), key=lambda i: values[i])
        out = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i + 1
            while j < len(order) and values[order[j]] == values[order[i]]:
                j += 1
            rank = (i + 1 + j) / 2
            for k in order[i:j]:
                out[k] = rank
            i = j
        return out
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    vx = sum((x - mx) ** 2 for x in rx)
    vy = sum((y - my) ** 2 for y in ry)
    return sum((x - mx) * (y - my) for x, y in zip(rx, ry)) / (vx * vy) ** 0.5 if vx and vy else None


def bootstrap_ci(rows, reps=10000):
    rng = random.Random(1147)
    values = [r["spearman"] for r in rows if r["spearman"] is not None]
    clusters = [r["spearman"] for r in rows if r["spearman"] is not None]
    if not values:
        return None
    means = []
    for _ in range(reps):
        sample = [rng.choice(clusters) for _ in clusters]
        means.append(sum(sample) / len(sample))
    means.sort()
    return [means[int(.025 * reps)], means[int(.975 * reps) - 1]]


def preflight(lex):
    if not lexicon_uses_klv2(lex.name):
        raise RuntimeError("local NWL23 KLV2 unavailable")
    selected = selection_preflight(lex)
    frozen = []
    for row in selected:
        view = parse_view(row["view"], lex)
        if (len(view.rack) != 7 or view.bag_count < 7 or
                sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or
                view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
            raise RuntimeError(f"public tile inventory failed at cluster {row['cluster']}")
        legal = generate_plays(view.board, view.rack, lex)
        actual = next((m for m in legal if m.placement_key() == action_key(row["action"])), None)
        roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
        if actual is None or len(roots) != 6:
            raise RuntimeError(f"legal root preflight failed at cluster {row['cluster']}")
        leaves = []
        for move in roots:
            leave = remaining_letters(list(view.rack), move.placements)
            leaves.append({"id": root_id(move), "leave": leave_value(leave, lexicon_name=lex.name),
                           "placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
                           "score": move.score})
        frozen.append({"phase": row["phase"], "cluster": row["cluster"],
                       "view_action_sha256": row["view_action_sha256"], "view": row["view"],
                       "action": row["action"], "roots": leaves})
    return frozen


def execute(lex):
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    progress = []
    results = []
    started = time.perf_counter()
    for fi, fixture in enumerate(manifest["fixtures"]):
        view = parse_view(fixture["view"], lex)
        legal = generate_plays(view.board, view.rack, lex)
        root_map = {root_id(m): m for m in _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")}
        if set(root_map) != {r["id"] for r in fixture["roots"]}:
            raise RuntimeError(f"root IDs changed at cluster {fixture['cluster']}")
        root_moves = [root_map[r["id"]] for r in fixture["roots"]]
        bingo_counts = [0] * len(root_moves)
        reply_scores = [0] * len(root_moves)
        world_outcomes = [[] for _ in root_moves]
        reply_by_world = [[] for _ in root_moves]
        for wi in range(SAMPLES):
            key = f"M1147|{fixture['view_action_sha256']}|{wi}"
            opp_keys, bag_keys = sampled_world(view, key)
            if len(opp_keys) != view.opponent_rack_size or len(bag_keys) != view.bag_count:
                raise RuntimeError("sampled tile partition has wrong size")
            for ri, move in enumerate(root_moves):
                bingo, reply_score, our_rack_n, bag_left = simulate(view, move, opp_keys, bag_keys)
                if our_rack_n != 7:
                    raise RuntimeError(f"refill left rack size {our_rack_n}")
                bingo_counts[ri] += int(bingo)
                reply_scores[ri] += reply_score
                world_outcomes[ri].append(bingo)
                reply_by_world[ri].append(reply_score)
            if wi % 16 == 15:
                progress.append({"cluster": fixture["cluster"], "worlds": wi + 1,
                                 "elapsed_seconds": time.perf_counter() - started})
                PROGRESS.write_text("\n".join(json.dumps(x) for x in progress) + "\n", encoding="utf-8")
        rates = [n / SAMPLES for n in bingo_counts]
        klv = [r["leave"] for r in fixture["roots"]]
        corr = spearman(klv, rates)
        results.append({"phase": fixture["phase"], "cluster": fixture["cluster"],
                        "view_hash": fixture["view_action_sha256"], "spearman": corr,
                        "roots": [{**root, "bingo_count": bingo_counts[i], "bingo_rate": rates[i],
                                   "mean_opponent_reply_score": reply_scores[i] / SAMPLES,
                                   "bingo_by_world": world_outcomes[i], "reply_score_by_world": reply_by_world[i]}
                                  for i, root in enumerate(fixture["roots"])]})
    valid = [r["spearman"] for r in results if r["spearman"] is not None]
    ci = bootstrap_ci(results)
    top_match = sum(max(r["roots"], key=lambda x: (x["leave"], x["id"]))["id"] ==
                    max(r["roots"], key=lambda x: (x["bingo_rate"], x["id"]))["id"] for r in results)
    repo = Path(__file__).resolve().parents[3]
    paths = [Path(__file__), Path(default_lexicon_path()), Path(configured_klv2_path()),
             repo / "mitsake/scrabble_engine/agents.py", repo / "mitsake/scrabble_engine/moves.py",
             repo / "mitsake/scrabble_engine/rules.py"]
    hashes = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    out = {"experiment": "M1147", "status": "COMPLETE_BOARD_CONDITIONED_DIAGNOSTIC",
           "samples_per_root": SAMPLES, "view_count": len(results),
           "valid_correlations": len(valid), "undefined_constant_views": len(results) - len(valid),
           "mean_within_view_spearman": sum(valid) / len(valid) if valid else None,
           "cluster_bootstrap_95_ci": ci, "highest_leave_matches_highest_bingo_rate": top_match,
           "runtime_seconds": time.perf_counter() - started, "results": results,
           "lexicon_path": str(default_lexicon_path()), "klv2_path": str(configured_klv2_path()),
           "sha256": hashes}
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "preflight":
        if any(p.exists() for p in (FIX, OUT, PROGRESS)):
            raise RuntimeError("M1147 artifacts already exist; refusing overwrite")
        fixtures = preflight(lex)
        FIX.write_text(json.dumps({"experiment": "M1147", "status": "PREFLIGHT_PASS_BEFORE_SAMPLING",
                                   "sample_count_per_root": SAMPLES, "fixtures": fixtures}, indent=2) + "\n",
                       encoding="utf-8")
        print(json.dumps({"preflight": "PASS", "views": len(fixtures),
                          "clusters": [r["cluster"] for r in fixtures],
                          "phase_counts": {p: sum(r["phase"] == p for r in fixtures)
                                           for p in ("early", "middle", "late")}}, indent=2))
    else:
        if not FIX.exists() or OUT.exists():
            raise RuntimeError("M1147 requires preflight fixture and no existing result")
        execute(lex)


if __name__ == "__main__":
    main()
