"""M1170: frozen-world test of bag-conditioned post-refill KLV2."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _rank_search_candidates, _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1170_frozen_fixtures.json"
OUT = EXP / "M1170_bag_conditioned_leave_results.json"
PROGRESS = EXP / "M1170_progress.jsonl"
WORLDS = 96
DISCOVERY = 32


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def action_json(move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def sample_seed(identity: str, index: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1170|{identity}|{index}".encode()).digest()[:8], "big")


def trace_pairs(path: Path) -> list[tuple[dict, dict]]:
    result = []
    pending = None
    for line in path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("event") == "decision_start":
            pending = event
        elif event.get("event") == "decision_complete" and pending is not None:
            result.append((pending, event))
            pending = None
    return result


def freeze(lexicon) -> list[dict]:
    fixtures = []
    for cluster in range(37, 41):
        summary_path = EXP / f"M1126_control_cluster{cluster:02d}.summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            trace_path = EXP / game["trace"]
            selected = {}
            for decision_index, (start, done) in enumerate(trace_pairs(trace_path)):
                if start.get("engine") != "Mitsake" or done.get("action", {}).get("kind") != "play":
                    continue
                bag = int(start["view"]["bag_count"])
                phase = "early" if bag >= 45 else "middle" if 20 <= bag < 45 else None
                if phase is None or phase in selected:
                    continue
                view = parse_view(start["view"], lexicon)
                legal = generate_plays(view.board, view.rack, lexicon)
                actual_key = action_key(done["action"])
                actual = next((move for move in legal if move.placement_key() == actual_key), None)
                if actual is None:
                    raise RuntimeError(f"recorded action is not legal: c{cluster}g{game_index} {phase}")
                roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
                if actual.placement_key() not in {move.placement_key() for move in roots}:
                    roots = roots[:5] + [actual]
                identity = digest({"public_view": start["view"], "recorded_action": done["action"],
                                   "cluster": cluster, "game": game_index, "phase": phase})
                selected[phase] = {
                    "cluster": cluster,
                    "game": game_index,
                    "phase": phase,
                    "trace": str(trace_path),
                    "decision_index": decision_index,
                    "view": start["view"],
                    "recorded_action": done["action"],
                    "root_actions": [action_json(move) for move in roots],
                    "view_hash": identity,
                    "world_seeds": [sample_seed(identity, i) for i in range(WORLDS)],
                }
            if set(selected) != {"early", "middle"}:
                raise RuntimeError(f"cluster {cluster} game {game_index} lacks early/middle views")
            fixtures.extend(selected[p] for p in ("early", "middle"))
    if len(fixtures) != 16 or len({(f["cluster"], f["game"]) for f in fixtures}) != 8:
        raise RuntimeError("M1170 requires 16 views from eight game trajectories")
    return fixtures


def world_pool(view, seed: int) -> tuple[list[str], int]:
    pool = list(view.unseen.elements())
    rng = random.Random(seed)
    rng.shuffle(pool)
    hidden = pool[:view.opponent_rack_size]
    bag = pool[view.opponent_rack_size:]
    rng.shuffle(bag)
    if len(hidden) != view.opponent_rack_size or len(bag) < 7:
        raise RuntimeError("public inventory cannot supply frozen hidden rack/refill")
    if len(pool) != view.bag_count + view.opponent_rack_size:
        raise RuntimeError("public unseen count differs from bag plus opponent rack")
    return bag, len(hidden)


def evaluate_fixture(fixture: dict, lexicon) -> dict:
    view = parse_view(fixture["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    root_keys = [action_json(move) for move in roots]
    if root_keys != fixture["root_actions"]:
        raise RuntimeError("frozen legal root set changed")
    if not any(move.placement_key() == action_key(fixture["recorded_action"]) for move in legal):
        raise RuntimeError("recorded action legality changed")

    leaves = [remaining_letters(view.rack, move.placements) for move in roots]
    static_values = [float(move.score) + leave_value(leave, lexicon_name=lexicon.name)
                     for move, leave in zip(roots, leaves)]
    baseline_index = max(range(len(roots)), key=lambda i: (static_values[i], -i))
    worlds = []
    for seed in fixture["world_seeds"]:
        bag, hidden_count = world_pool(view, int(seed))
        values = []
        for move, leave in zip(roots, leaves):
            needed = 7 - len(leave)
            filled = leave + bag[:needed]
            if len(filled) != 7:
                raise RuntimeError("root refill did not produce seven tiles")
            if view.board.tile_count() + len(move.placements) + len(filled) + hidden_count + len(bag) - needed != 100:
                raise RuntimeError("sampled root/refill transition violates tile conservation")
            value = float(move.score) + leave_value(filled, lexicon_name=lexicon.name)
            values.append(value)
        worlds.append(values)
    candidate_index = max(
        range(len(roots)),
        key=lambda i: (statistics.mean(world[i] for world in worlds[:DISCOVERY]),
                       i == baseline_index, -i),
    )
    per_world_delta = [world[candidate_index] - world[baseline_index]
                       for world in worlds[DISCOVERY:]]
    return {
        "cluster": fixture["cluster"], "game": fixture["game"], "phase": fixture["phase"],
        "root_count": len(roots), "baseline_index": baseline_index,
        "candidate_index": candidate_index, "changed": candidate_index != baseline_index,
        "baseline_action": root_keys[baseline_index], "candidate_action": root_keys[candidate_index],
        "discovery_mean_by_root": [statistics.mean(row[i] for row in worlds[:DISCOVERY])
                                    for i in range(len(roots))],
        "heldout_value_by_world_and_root": worlds[DISCOVERY:],
        "heldout_delta_by_world": per_world_delta,
        "heldout_delta_mean": statistics.mean(per_world_delta),
        "tile_checks": len(worlds) * len(roots),
    }


def hierarchical_ci(rows: list[dict], reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(row)
    clusters = sorted(grouped)
    rng = random.Random(1170)
    estimates = []
    for _ in range(reps):
        sampled_values = []
        for _cluster in clusters:
            cluster = rng.choice(clusters)
            views = grouped[cluster]
            for _view in views:
                row = rng.choice(views)
                worlds = row["heldout_delta_by_world"]
                sampled_values.extend(rng.choice(worlds) for _ in worlds)
        estimates.append(statistics.mean(sampled_values))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    if args.mode == "preflight":
        if any(path.exists() for path in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite M1170 artifacts")
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        fixtures = freeze(lexicon)
        FIX.write_text(json.dumps({"experiment": "M1170", "status": "PUBLIC_FIXTURES_FROZEN",
                                   "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PUBLIC_FIXTURES_FROZEN", "views": len(fixtures),
                          "clusters": sorted({f["cluster"] for f in fixtures}),
                          "phases": {p: sum(f["phase"] == p for f in fixtures) for p in ("early", "middle")}}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists() or PROGRESS.exists():
        raise RuntimeError("M1170 execute requires the frozen fixture and empty output paths")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter()
    rows = []
    for index, fixture in enumerate(frozen["fixtures"]):
        row = evaluate_fixture(fixture, lexicon)
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"completed": index + 1, "total": len(frozen["fixtures"]),
                                     "cluster": row["cluster"], "game": row["game"],
                                     "phase": row["phase"], "changed": row["changed"]}) + "\n")
    changed = sum(row["changed"] for row in rows)
    phase_changed = {p: sum(row["changed"] for row in rows if row["phase"] == p) for p in ("early", "middle")}
    phase_mean = {p: statistics.mean(row["heldout_delta_mean"] for row in rows if row["phase"] == p)
                  for p in ("early", "middle")}
    mean = statistics.mean(row["heldout_delta_mean"] for row in rows)
    ci = hierarchical_ci(rows)
    gate = (changed >= 4 and min(phase_changed.values()) >= 2 and mean >= 1.0
            and ci[0] > 0 and min(phase_mean.values()) >= -1.0)
    result = {
        "experiment": "M1170", "status": "COMPLETE_BAG_CONDITIONED_LEAVE_SCREEN",
        "views": len(rows), "clusters": len({r["cluster"] for r in rows}),
        "changed_roots": changed, "changed_by_phase": phase_changed,
        "heldout_mean_gain": mean, "heldout_hierarchical_95_ci": ci,
        "phase_mean_gain": phase_mean, "runtime_seconds": time.perf_counter() - started,
        "advance": gate, "records": rows,
        "limitations": ["archived M1126 development positions", "six-root restricted action set",
                        "one refill only; no opponent response", "KLV2 utility is not win rate or strength"],
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in (Path(__file__), FIX, Path(__file__).with_name(
                       "M1170_bag_conditioned_leave_preregistration.md"), Path(default_lexicon_path()))},
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
