"""Rule-corrected M1129 frozen-view exchange screen; no strength claims."""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import (
    _board_after, _draw_tiles, _opponent_reply_after_our_move,
    _subtract_keys, _tile_key, _tiles_after_play,
)
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, generate_plays_best, tie_key
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1173_draw_exchange_rules_correction_results.json"


def parse_view(raw: dict, lexicon) -> PublicView:
    board = [[None if c == "." else c for c in row] for row in raw["board"]]
    from scrabble_engine.board import Board
    b = Board()
    for r, row in enumerate(board):
        for c, token in enumerate(row):
            if token is not None:
                b.grid[r][c] = Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
    b.sync_placed_count()
    rack = tuple(Tile("?", True) if c == "?" else Tile(c.upper(), c.islower()) for c in raw["rack"])
    return PublicView(b, rack, Counter(raw["unseen"]), int(raw["opponent_rack_size"]),
                      int(raw["bag_count"]), tuple(raw["scores"]), 0, lexicon,
                      "wespa_double", int(raw["consecutive_zeros"]))


def seed_for(key: str) -> int:
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


def frozen_cohort(lexicon):
    strata = {"early": [], "middle": [], "late": []}
    for cluster in range(1, 41):
        path = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        pending = None
        for event in events:
            if event.get("event") == "decision_start" and event.get("engine") == "Mitsake":
                pending = event
            elif event.get("event") == "decision_complete" and pending:
                if event.get("engine") != "Mitsake":
                    continue
                raw = pending["view"]
                bag = int(raw["bag_count"])
                name = "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else None
                if name and cluster not in {item["cluster"] for item in strata[name]} and event["action"].get("kind") == "play" and len(raw["rack"]) == 7:
                    view = parse_view(raw, lexicon)
                    action = event["action"]
                    placements = tuple(Placement(int(p["row"]), int(p["col"]),
                                                  str(p["letter"]).upper(), bool(p["is_blank"]))
                                       for p in action["placements"])
                    legal = next((m for m in generate_plays(view.board, view.rack, lexicon)
                                  if m.placement_key() == tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in placements))), None)
                    if legal:
                        raw_canonical = json.dumps({"view": raw, "action": action}, sort_keys=True, separators=(",", ":"))
                        strata[name].append({"cluster": cluster, "raw": raw, "move": legal,
                                             "hash": hashlib.sha256(raw_canonical.encode()).hexdigest()})
    chosen = []
    used_clusters = set()
    for name in ("early", "middle", "late"):
        eligible = [row for row in strata[name] if row["cluster"] not in used_clusters]
        batch = eligible[:4]
        chosen.extend((name, row) for row in batch)
        used_clusters.update(row["cluster"] for row in batch)
    if len(chosen) != 12:
        raise RuntimeError(f"cohort incomplete: {[(k, len(v)) for k, v in strata.items()]}")
    return chosen


def exchange_move(view: PublicView, count: int) -> Move:
    rack = list(view.rack)
    candidates = []
    for indexes in itertools.combinations(range(len(rack)), count):
        chosen = tuple(sorted(_tile_key(rack[i]) for i in indexes))
        leave = [_tile_key(tile) for i, tile in enumerate(rack) if i not in indexes]
        candidates.append((leave_value(leave, lexicon_name=view.lexicon.name), chosen))
    top_leave = max(item[0] for item in candidates)
    chosen = min(item[1] for item in candidates if item[0] == top_leave)
    return Move(kind="exchange", exchange=chosen)


def eval_action(view, move, opponent_rack, rng):
    bag = Counter(view.unseen)
    _subtract_keys(bag, [_tile_key(t) for t in opponent_rack])
    if move.kind == "exchange":
        returned = list(move.exchange)
        rack_left = list(view.rack)
        for key in returned:
            rack_left.remove(Tile("?", True) if key == "?" else Tile(key, False))
        # Official game transition draws replacements from the old bag first,
        # then returns exchanged tiles and shuffles the resulting bag.
        own_rack = rack_left + _draw_tiles(bag, len(returned), rng)
        bag.update(returned)
        board, root_score = view.board, 0
    else:
        own_rack = _tiles_after_play(list(view.rack), move.placements)
        board, root_score = _board_after(view.board, move), move.score
        own_rack.extend(_draw_tiles(bag, min(7-len(own_rack), sum(bag.values())), rng))
    expected_bag = (view.bag_count - min(len(move.placements), view.bag_count)
                    if move.kind == "play" else view.bag_count)
    if sum(bag.values()) != expected_bag:
        raise RuntimeError("root action bag count does not conserve public tile inventory")
    stats = SearchStats()
    reply, reply_score = _opponent_reply_after_our_move(
        board, opponent_rack, view.lexicon, reply_eval="max_score", rng=rng, stats=stats)
    board = board if reply is None else _board_after(board, reply)
    opp_rack = list(opponent_rack) if reply is None else _tiles_after_play(list(opponent_rack), reply.placements)
    if len(opp_rack) < 7 and bag:
        opp_rack.extend(_draw_tiles(bag, min(7-len(opp_rack), sum(bag.values())), rng))
    if board.tile_count() + len(own_rack) + len(opp_rack) + sum(bag.values()) != 100:
        raise RuntimeError("simulated world violates 100-tile conservation")
    if len(own_rack) < 7 and bag:
        own_rack.extend(_draw_tiles(bag, min(7-len(own_rack), sum(bag.values())), rng))
    counter = generate_plays_best(board, own_rack, view.lexicon).best
    if counter is None:
        score, leave = 0, leave_value([_tile_key(t) for t in own_rack], lexicon_name=view.lexicon.name)
    else:
        score = counter.score
        leave = leave_value(remaining_letters(own_rack, counter.placements), lexicon_name=view.lexicon.name)
    return root_score - reply_score + score + leave


def main():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    selected = frozen_cohort(lex)
    frozen = [{"stratum": s, "cluster": r["cluster"], "view_action_sha256": r["hash"],
               "bag_count": r["raw"]["bag_count"]} for s, r in selected]
    prior = json.loads((EXP / "M1128_frozen_fixtures.json").read_text(encoding="utf-8"))
    if frozen != prior["fixtures"]:
        raise RuntimeError("M1173 cohort differs from the already frozen M1128 views")
    fixture_path = EXP / "M1173_frozen_fixtures.json"
    if fixture_path.exists():
        saved = json.loads(fixture_path.read_text(encoding="utf-8"))
        if saved.get("experiment") != "M1173" or saved.get("fixtures") != frozen:
            raise RuntimeError("existing M1173 fixtures do not match the frozen cohort")
    else:
        fixture_path.write_text(json.dumps({"experiment":"M1173","source":"M1128 frozen cohort","fixtures":frozen}, indent=2)+"\n", encoding="utf-8")
    worlds = {i: [] for i in range(12)}
    selected_counts = [None] * 12
    start = time.perf_counter()
    for index, (stratum, row) in enumerate(selected):
        view, baseline = parse_view(row["raw"], lex), row["move"]
        hidden_worlds = []
        for wi in range(48):
            world_key = f"M1173|{row['hash']}|{wi}"
            rng = random.Random(seed_for(world_key))
            unseen = list(view.unseen.elements())
            rng.shuffle(unseen)
            opp = [Tile("?", True) if x == "?" else Tile(x, False) for x in unseen[:view.opponent_rack_size]]
            hidden_worlds.append((opp, seed_for(world_key + "|draw")))
        discovery_scores = {k: [] for k in range(1, 8)}
        # First 16 worlds select exchange size. Baseline used as common comparator.
        discovery_base = []
        for wi, (opp, draw_seed) in enumerate(hidden_worlds[:16]):
            rng = random.Random(draw_seed)
            value = eval_action(view, baseline, opp, rng)
            discovery_base.append(value)
            for k in range(1, 8):
                discovery_scores[k].append(eval_action(view, exchange_move(view, k), opp, random.Random(draw_seed)))
        means = {k: sum(v)/len(v) for k, v in discovery_scores.items()}
        best_k = max(means, key=lambda k: (means[k], -k))
        if means[best_k] > sum(discovery_base) / len(discovery_base):
            selected_counts[index] = best_k
            exch = exchange_move(view, best_k)
        else:
            exch = None
        # Held-out 32 worlds: fixed selected action versus the recorded play.
        for wi, (opp, draw_seed) in enumerate(hidden_worlds[16:], start=16):
            base = eval_action(view, baseline, opp, random.Random(draw_seed))
            ex = (eval_action(view, exch, opp, random.Random(draw_seed)) if exch is not None else base)
            worlds[index].append({"world": wi, "baseline": base, "exchange": ex, "delta": ex-base})
        print(f"view={index+1}/12 stratum={stratum} cluster={row['cluster']} choose={best_k} heldout_delta={sum(x['delta'] for x in worlds[index])/32:.2f}", flush=True)
    import numpy as np
    deltas = np.array([[x["delta"] for x in worlds[i]] for i in range(12)], dtype=float)
    rng = np.random.default_rng(1128)
    boots = np.empty(10000)
    for b in range(len(boots)):
        vi = rng.integers(0, 12, 12)
        means = [float(np.mean([deltas[j, k] for k in rng.integers(0, 32, 32)])) for j in vi]
        boots[b] = np.mean(means)
    selections = []
    result = {"experiment":"M1173", "status":"COMPLETE_PROXY_DIAGNOSTIC", "frozen_views":frozen,
              "runtime_seconds":time.perf_counter()-start, "view_results":[], "mean_delta":float(deltas.mean()),
              "bootstrap_95_ci":[float(np.quantile(boots,.025)),float(np.quantile(boots,.975))]}
    for i, (stratum, row) in enumerate(selected):
        result["view_results"].append({"stratum":stratum,"cluster":row["cluster"],"selected_exchange_count":selected_counts[i],
                                        "heldout_mean_delta":float(deltas[i].mean()),"worlds":worlds[i]})
    strata_means = {s: float(np.mean([x["heldout_mean_delta"] for x in result["view_results"] if x["stratum"] == s]))
                    for s in ("early", "middle", "late")}
    chosen_strata = {s: sum(x["selected_exchange_count"] is not None for x in result["view_results"] if x["stratum"] == s)
                     for s in ("early", "middle", "late")}
    chosen_total = sum(chosen_strata.values())
    lo, hi = result["bootstrap_95_ci"]
    result["integrity"] = {"distinct_clusters":len({x["cluster"] for x in frozen}) == 12,
                           "strata_view_counts":{s:sum(x["stratum"] == s for x in frozen) for s in ("early","middle","late")},
                           "heldout_worlds":sum(len(x) for x in worlds.values()),
                           "tile_conservation":"PASS for every simulated action/world"}
    result["gates"] = {"selected_exchange_views":chosen_total, "selected_exchange_by_stratum":chosen_strata,
                       "mean_by_stratum":strata_means,
                       "selected_in_at_least_3":chosen_total >= 3,
                       "mean_delta_at_least_2":result["mean_delta"] >= 2.0,
                       "bootstrap_lower_above_zero":lo > 0.0,
                       "all_strata_selected":all(v > 0 for v in chosen_strata.values()),
                       "no_stratum_below_minus_2":all(v >= -2.0 for v in strata_means.values()),
                       "advance":chosen_total >= 3 and result["mean_delta"] >= 2.0 and lo > 0.0 and
                                 all(v > 0 for v in chosen_strata.values()) and all(v >= -2.0 for v in strata_means.values())}
    OUT.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","runtime_seconds","mean_delta","bootstrap_95_ci")}, indent=2))


if __name__ == "__main__":
    main()
