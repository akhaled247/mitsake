"""Paired public-world M1133 screen of corrected root refill timing."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrabble_engine.agents import (
    _board_after, _depth2_trial_value, _draw_tiles, _opponent_reply_after_our_move,
    _rank_search_candidates, _subtract_keys, _tile_key, _tiles_after_play,
)
from scrabble_engine.klv2_reader import configured_klv2_path
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.moves import generate_plays_best
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1128_draw_aware_exchange_screen import frozen_cohort, seed_for

EXP = Path(__file__).resolve().parent
OUT = EXP / "M1133_root_refill_order_results.json"
PROGRESS = EXP / "M1133_root_refill_order_progress.jsonl"


def sampled_rack(view, world_hash):
    rng = random.Random(seed_for(world_hash + "|opponent-rack"))
    pool = list(view.unseen.elements())
    rng.shuffle(pool)
    chosen = pool[:view.opponent_rack_size]
    return [Tile("?", True) if key == "?" else Tile(key, False) for key in chosen]


def action_id(move: Move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]


def corrected_trial_value(view, move, after, sampled, rng, stats):
    """Frozen M1126 trial utility with only our root refill moved before reply."""
    bag = Counter(view.unseen)
    _subtract_keys(bag, [_tile_key(tile) for tile in sampled])
    rack1 = _tiles_after_play(list(view.rack), move.placements)
    if view.bag_count > 0 and len(rack1) < 7 and sum(bag.values()) > 0:
        rack1.extend(_draw_tiles(bag, min(7-len(rack1), sum(bag.values())), rng))
    reply, reply_score = _opponent_reply_after_our_move(
        after, sampled, view.lexicon, reply_eval="max_score", rng=rng, stats=stats)
    board = after
    sim_rack = list(sampled)
    if reply is not None:
        board = _board_after(after, reply)
        sim_rack = _tiles_after_play(sim_rack, reply.placements)
    if len(sim_rack) < 7 and sum(bag.values()) > 0:
        sim_rack.extend(_draw_tiles(bag, min(7-len(sim_rack), sum(bag.values())), rng))
    counter = generate_plays_best(board, rack1, view.lexicon).best
    if counter is None:
        counter_score = 0
        leave = leave_value([_tile_key(tile) for tile in rack1], lexicon_name=view.lexicon.name)
    else:
        counter_score = counter.score
        leave = leave_value(remaining_letters(rack1, counter.placements), lexicon_name=view.lexicon.name)
    return move.score - reply_score + counter_score + leave, True


def trial_value(view, move, sampled, world_hash, corrected):
    rng = random.Random(seed_for(world_hash + "|rollout"))
    started = time.perf_counter()
    stats = SearchStats()
    after = _board_after(view.board, move)
    if corrected:
        return corrected_trial_value(view, move, after, sampled, rng, stats)
    return _depth2_trial_value(view, move, after, sampled, rng, stats,
                               started=started, cap_ms=1e9, reply_eval="max_score")


def percentile(values, q):
    values = sorted(values)
    return values[min(len(values)-1, int(q * len(values)))]


def main() -> int:
    screen_started = time.perf_counter()
    lex = get_cached_lexicon(str(default_lexicon_path()))
    selected = frozen_cohort(lex)
    fixtures = [{"stratum":s,"cluster":r["cluster"],"view_action_sha256":r["hash"],"bag_count":r["raw"]["bag_count"]}
                for s,r in selected]
    (EXP / "M1133_frozen_fixtures.json").write_text(json.dumps({"experiment":"M1133","fixtures":fixtures},indent=2)+"\n",encoding="utf-8")
    views = []
    for phase, row in selected:
        view = parse_view(row["raw"], lex)
        if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count
                or view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
            raise RuntimeError("frozen public view violates tile conservation")
        plays = generate_plays(view.board, view.rack, lex)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if len(roots) != 6:
            raise RuntimeError("registered six-root cohort was unavailable")
        views.append({"phase":phase,"cluster":row["cluster"],"hash":row["hash"],"view":view,"roots":roots})

    start = time.perf_counter()
    PROGRESS.write_text("", encoding="utf-8")
    results = []
    for vi, fixture in enumerate(views):
        view, roots = fixture["view"], fixture["roots"]
        worlds = []
        for wi in range(48):
            wh = f"M1133|{fixture['hash']}|{wi}"
            opp = sampled_rack(view, wh)
            if len(opp) != view.opponent_rack_size or Counter(t.token() for t in opp) - view.unseen:
                raise RuntimeError("sampled opponent rack violates public unseen inventory")
            worlds.append((wh, opp))
        discovery_values = {False:[[] for _ in roots], True:[[] for _ in roots]}
        mode_wall = {False:0.0, True:0.0}
        for wi,(wh,opp) in enumerate(worlds[:16]):
            for corrected in (False,True):
                t0 = time.perf_counter()
                for ri,move in enumerate(roots):
                    value, complete = trial_value(view, move, opp, f"{wh}|root|{ri}", corrected)
                    if not complete:
                        raise RuntimeError("uncapped discovery trial incomplete")
                    discovery_values[corrected][ri].append(value)
                mode_wall[corrected] += time.perf_counter()-t0
        selected_index = {}
        for corrected in (False,True):
            means = [sum(values)/len(values) for values in discovery_values[corrected]]
            selected_index[corrected] = max(range(len(roots)),key=lambda i:(means[i],-i))
        held = []
        for wi,(wh,opp) in enumerate(worlds[16:],start=16):
            legacy_root = roots[selected_index[False]]
            corrected_root = roots[selected_index[True]]
            legacy_u, ok1 = trial_value(view,legacy_root,opp,f"{wh}|heldout",True)
            corrected_u, ok2 = trial_value(view,corrected_root,opp,f"{wh}|heldout",True)
            if not ok1 or not ok2:
                raise RuntimeError("uncapped held-out trial incomplete")
            held.append({"world":wi,"legacy_action_utility":legacy_u,
                         "corrected_action_utility":corrected_u,"delta":corrected_u-legacy_u})
        delta = sum(x["delta"] for x in held)/len(held)
        results.append({"phase":fixture["phase"],"cluster":fixture["cluster"],"view_hash":fixture["hash"],
            "legacy_selected_action_id":action_id(roots[selected_index[False]]),
            "corrected_selected_action_id":action_id(roots[selected_index[True]]),
            "legacy_selected_index":selected_index[False],"corrected_selected_index":selected_index[True],
            "action_changed":selected_index[False]!=selected_index[True],
            "legacy_discovery_means":[sum(x)/len(x) for x in discovery_values[False]],
            "corrected_discovery_means":[sum(x)/len(x) for x in discovery_values[True]],
            "legacy_wall_seconds":mode_wall[False],"corrected_wall_seconds":mode_wall[True],
            "heldout_mean_delta":delta,"heldout_worlds":held})
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(results[-1], separators=(",", ":")) + "\n")
            stream.flush()
        print(f"view={vi+1}/12 phase={fixture['phase']} cluster={fixture['cluster']} changed={selected_index[False]!=selected_index[True]} delta={delta:.2f}",flush=True)

    import numpy as np
    matrix=np.array([[w["delta"] for w in row["heldout_worlds"]] for row in results],dtype=float)
    rng=np.random.default_rng(1133)
    boots=np.empty(10000)
    for bi in range(len(boots)):
        vi=rng.integers(0,len(results),len(results))
        boots[bi]=np.mean([np.mean(matrix[i,rng.integers(0,32,32)]) for i in vi])
    phase_means={p:float(np.mean([r["heldout_mean_delta"] for r in results if r["phase"]==p])) for p in ("early","middle","late")}
    ratios=[r["corrected_wall_seconds"]/r["legacy_wall_seconds"] for r in results]
    changed=sum(r["action_changed"] for r in results)
    lo,hi=float(np.quantile(boots,.025)),float(np.quantile(boots,.975))
    mean_delta=float(matrix.mean())
    advance=bool(changed>=3 and mean_delta>=2.0 and lo>0 and all(any(r["phase"]==p and r["action_changed"] for r in results) for p in phase_means)
             and all(v>=-2 for v in phase_means.values()) and percentile(ratios,.90)<=1.10)
    report={"experiment":"M1133","status":"COMPLETE_PROXY_SCREEN","frozen_views":fixtures,
        "lexicon_path":str(default_lexicon_path()),"klv2_path":str(configured_klv2_path()),
        "klv2_sha256":hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest(),
        "runtime_seconds":time.perf_counter()-screen_started,"views":results,
        "heldout_mean_delta":mean_delta,"hierarchical_bootstrap_95_ci":[lo,hi],
        "changed_actions":changed,"phase_mean_deltas":phase_means,"p90_wall_ratio":percentile(ratios,.90),
        "gates":{"changed_at_least_3":bool(changed>=3),"mean_gain_at_least_2":bool(mean_delta>=2),
                 "ci_lower_above_zero":bool(lo>0),"changed_each_phase":bool(all(any(r["phase"]==p and r["action_changed"] for r in results) for p in phase_means)),
                 "no_phase_below_minus_2":bool(all(v>=-2 for v in phase_means.values())),"p90_wall_ratio_at_most_1_10":bool(percentile(ratios,.90)<=1.10),
                 "tile_world_inventory_validated_by_sample_and_unit_test":True,"advance":advance},
        "integrity":{"public_views_conserve_100_tiles":True,"sampled_worlds":len(views)*48,
                     "discovery_rollouts_per_mode":len(views)*16*6,"heldout_rollouts_per_arm":len(views)*32,
                     "all_root_actions_from_legal_movegen":True},
        "limitations":["archived public positions and max-score reply proxy", "not a game strength result", "same hidden opponent racks; bag replacement draws use same per-world RNG seed but differ naturally after changed draw order"]}
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("runtime_seconds","heldout_mean_delta","hierarchical_bootstrap_95_ci","changed_actions","phase_mean_deltas","p90_wall_ratio","gates")},indent=2))
    return 0


if __name__ == "__main__": raise SystemExit(main())
