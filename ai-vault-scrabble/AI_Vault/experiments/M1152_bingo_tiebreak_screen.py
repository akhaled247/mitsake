"""M1152 screen of board-conditioned bingo tiebreak among near-equal roots."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import _board_after, _rank_search_candidates, _subtract_keys, _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, generate_plays_best
from scrabble_engine.tiles import Tile
from scrabble_engine.rules import Placement
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

EXP = Path(__file__).resolve().parent
FIX = EXP / "M1152_frozen_fixtures.json"
OUT = EXP / "M1152_bingo_tiebreak_results.json"
PROGRESS = EXP / "M1152_progress.jsonl"
DISCOVERY = 16
HELDOUT = 32


def root_id(move):
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]


def seed_for(key):
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


def sample_world(view, key):
    rng = random.Random(seed_for(key + "|world"))
    pool = list(view.unseen.elements())
    rng.shuffle(pool)
    opponent = pool[:view.opponent_rack_size]
    bag = pool[view.opponent_rack_size:]
    return (["?" if x == "?" else x for x in opponent], ["?" if x == "?" else x for x in bag])


def as_tiles(tokens):
    return [Tile("?", True) if t == "?" else Tile(t, False) for t in tokens]


def trial(view, move, opp_tokens, bag_order):
    total_started = time.perf_counter()
    opponent = as_tiles(opp_tokens)
    bag = Counter(bag_order)
    after = _board_after(view.board, move)
    our_rack = _tiles_after_play(list(view.rack), move.placements)
    need = min(max(0, 7 - len(our_rack)), sum(bag.values()))
    drawn = bag_order[:need]
    if drawn:
        _subtract_keys(bag, drawn)
        our_rack.extend(as_tiles(drawn))
    reply = generate_plays_best(after, opponent, view.lexicon).best
    reply_score = reply.score if reply else 0
    if reply is not None:
        after = _board_after(after, reply)
        opponent = _tiles_after_play(opponent, reply.placements)
    utility_started = time.perf_counter()
    counter = generate_plays_best(after, our_rack, view.lexicon).best
    if counter is None:
        counter_score = 0
        leave = leave_value([_tile_key(t) for t in our_rack], lexicon_name=view.lexicon.name)
    else:
        counter_score = counter.score
        leave = leave_value(remaining_letters(our_rack, counter.placements), lexicon_name=view.lexicon.name)
    utility_seconds = time.perf_counter() - total_started
    bingo_started = time.perf_counter()
    bingo = len(our_rack) == 7 and any(len(m.placements) == 7 for m in generate_plays(after, our_rack, view.lexicon))
    bingo_seconds = time.perf_counter() - bingo_started
    if len(our_rack) != 7:
        raise RuntimeError("root refill did not restore seven tiles")
    if after.tile_count() + len(our_rack) + len(opponent) + sum(bag.values()) != 100:
        raise RuntimeError("post-reply tile conservation failed")
    return {"utility": move.score - reply_score + counter_score + leave, "bingo": bingo,
            "reply_score": reply_score, "root_score": move.score,
            "utility_seconds": utility_seconds, "bingo_seconds": bingo_seconds}


def select_fixtures(lex):
    pools = {"early": [], "middle": []}
    for cluster in range(1, 41):
        path = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        pending = None
        found = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            if e.get("event") == "decision_start":
                pending = e
                continue
            if e.get("event") != "decision_complete" or pending is None:
                continue
            if e.get("engine") == "Mitsake":
                raw, action = pending["view"], e.get("action", {})
                bag = int(raw["bag_count"])
                phase = "early" if bag >= 45 else "middle" if 20 <= bag <= 44 else None
                if phase and phase not in found and action.get("kind") == "play" and len(raw["rack"]) == 7:
                    view = parse_view(raw, lex)
                    if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or \
                            view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100:
                        raise RuntimeError(f"inventory failed at cluster {cluster}")
                    plays = generate_plays(view.board, view.rack, lex)
                    actual = next((m for m in plays if m.placement_key() == action_key(action)), None)
                    roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                    if actual is not None and len(roots) == 6:
                        payload = json.dumps({"view": raw, "action": action}, sort_keys=True, separators=(",", ":"))
                        pools[phase].append({"cluster": cluster, "phase": phase, "view": raw, "action": action,
                                            "hash": hashlib.sha256(payload.encode()).hexdigest(),
                                            "root_ids": [root_id(m) for m in roots]})
                        found.add(phase)
            pending = None
    selected, used = [], set()
    for phase in ("early", "middle"):
        count = 0
        for row in pools[phase]:
            if row["cluster"] in used:
                continue
            selected.append(row)
            used.add(row["cluster"])
            count += 1
            if count == 6:
                break
        if count != 6:
            raise RuntimeError(f"could not preflight six distinct {phase} views")
    if len(selected) != 12:
        raise RuntimeError("cohort incomplete")
    return selected


def hierarchical_ci(rows, key, reps=10000):
    rng = random.Random(1152 + sum(map(ord, key)))
    vals = []
    for _ in range(reps):
        sample = []
        for _ in rows:
            row = rng.choice(rows)
            worlds = row[key]
            sample.extend(rng.choice(worlds) for _ in worlds)
        vals.append(sum(sample) / len(sample))
    vals.sort()
    return [vals[int(.025 * reps)], vals[int(.975 * reps) - 1]]


def execute(lex):
    screen_started = time.perf_counter()
    frozen = json.loads(FIX.read_text(encoding="utf-8"))["fixtures"]
    views = []
    for row in frozen:
        view = parse_view(row["view"], lex)
        plays = generate_plays(view.board, view.rack, lex)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if [root_id(m) for m in roots] != row["root_ids"]:
            raise RuntimeError("frozen root identity changed")
        views.append((row, view, roots))
    progress = []
    PROGRESS.write_text("", encoding="utf-8")
    results = []
    for row, view, roots in views:
        worlds = [sample_world(view, f"M1152|{row['hash']}|{i}") for i in range(DISCOVERY + HELDOUT)]
        for opp, bag in worlds:
            if len(opp) != view.opponent_rack_size or len(bag) != view.bag_count:
                raise RuntimeError("world tile partition invalid")
            if Counter(opp + bag) != view.unseen:
                raise RuntimeError("world multiset differs from public unseen inventory")
        all_values, work_util, work_bingo = [[] for _ in roots], [0.0] * len(roots), [0.0] * len(roots)
        for wi, (opp, bag) in enumerate(worlds[:DISCOVERY]):
            for ri, move in enumerate(roots):
                result = trial(view, move, opp, bag)
                all_values[ri].append(result)
                work_util[ri] += result["utility_seconds"]
                work_bingo[ri] += result["bingo_seconds"]
        means = [statistics.mean(x["utility"] for x in values) for values in all_values]
        bingo_rates = [statistics.mean(x["bingo"] for x in values) for values in all_values]
        control = max(range(6), key=lambda i: (means[i], -i))
        eligible = [i for i in range(6) if means[i] >= means[control] - 2.0]
        candidate = max(eligible, key=lambda i: (bingo_rates[i], i == control, means[i], -i))
        held_u, held_b = [], []
        held_base_b, held_cand_b = [], []
        for wi, (opp, bag) in enumerate(worlds[DISCOVERY:]):
            a = trial(view, roots[control], opp, bag)
            b = a if candidate == control else trial(view, roots[candidate], opp, bag)
            held_u.append(b["utility"] - a["utility"])
            held_b.append(int(b["bingo"]) - int(a["bingo"]))
            held_base_b.append(bool(a["bingo"]))
            held_cand_b.append(bool(b["bingo"]))
        results.append({"phase": row["phase"], "cluster": row["cluster"], "view_hash": row["hash"],
                        "control_root": roots[control].placement_key(), "candidate_root": roots[candidate].placement_key(),
                        "changed": candidate != control, "control_discovery_utility": means[control],
                        "candidate_discovery_utility": means[candidate],
                        "control_discovery_bingo_rate": bingo_rates[control],
                        "candidate_discovery_bingo_rate": bingo_rates[candidate],
                        "heldout_utility_deltas": held_u, "heldout_bingo_deltas": held_b,
                        "heldout_control_bingo": held_base_b, "heldout_candidate_bingo": held_cand_b,
                        "mean_utility_delta": statistics.mean(held_u),
                        "mean_bingo_delta": statistics.mean(held_b),
                        "selection_work_ratio": (sum(work_util) + sum(work_bingo)) / max(1e-9, sum(work_util))})
        progress.append({"completed": len(results), "total": len(views), "cluster": row["cluster"],
                         "elapsed_seconds": time.perf_counter() - screen_started})
        PROGRESS.write_text("\n".join(json.dumps(x) for x in progress) + "\n", encoding="utf-8")
    mean_u = statistics.mean(r["mean_utility_delta"] for r in results)
    mean_b = statistics.mean(r["mean_bingo_delta"] for r in results)
    ci_u = hierarchical_ci(results, "heldout_utility_deltas")
    ci_b = hierarchical_ci(results, "heldout_bingo_deltas")
    phase_summary = {p: {"n": sum(r["phase"] == p for r in results),
                         "changed": sum(r["phase"] == p and r["changed"] for r in results),
                         "mean_utility_delta": statistics.mean(r["mean_utility_delta"] for r in results if r["phase"] == p),
                         "mean_bingo_delta": statistics.mean(r["mean_bingo_delta"] for r in results if r["phase"] == p)}
                     for p in ("early", "middle")}
    work = sorted(r["selection_work_ratio"] for r in results)
    report = {"experiment": "M1152", "status": "COMPLETE_PUBLIC_WORLD_POLICY_SCREEN",
              "views": len(results), "changed": sum(r["changed"] for r in results),
              "mean_heldout_utility_delta": mean_u, "hierarchical_utility_95_ci": ci_u,
              "mean_heldout_bingo_delta": mean_b, "hierarchical_bingo_95_ci": ci_b,
              "phase_summary": phase_summary, "p90_selection_work_ratio": work[min(len(work)-1, int(.9 * len(work)))],
              "runtime_seconds": time.perf_counter() - screen_started, "results": results,
              "lexicon_path": str(default_lexicon_path()), "klv2_path": str(configured_klv2_path()),
              "limitations": ["corrected two-ply proxy, not game outcome", "M1126 development positions reused", "root set fixed at six equity candidates"]}
    repo = Path(__file__).resolve().parents[3]
    paths = [Path(__file__), Path(default_lexicon_path()), Path(configured_klv2_path()),
             repo / "mitsake/scrabble_engine/agents.py", repo / "mitsake/scrabble_engine/moves.py"]
    report["sha256"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lex = get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lex.name):
        raise RuntimeError("local NWL23 KLV2 unavailable")
    if args.mode == "preflight":
        if any(p.exists() for p in (FIX, OUT, PROGRESS)):
            raise RuntimeError("M1152 artifacts exist; refusing overwrite")
        fixtures = select_fixtures(lex)
        FIX.write_text(json.dumps({"experiment": "M1152", "status": "PREFLIGHT_PASS_BEFORE_UTILITY",
                                   "fixtures": fixtures, "worlds": DISCOVERY + HELDOUT}, indent=2) + "\n",
                       encoding="utf-8")
        print(json.dumps({"preflight": "PASS", "views": len(fixtures),
                          "early": sum(x["phase"] == "early" for x in fixtures),
                          "middle": sum(x["phase"] == "middle" for x in fixtures),
                          "clusters": [x["cluster"] for x in fixtures]}, indent=2))
    else:
        if not FIX.exists() or OUT.exists():
            raise RuntimeError("M1152 requires frozen preflight and no prior result")
        execute(lex)


if __name__ == "__main__":
    main()
