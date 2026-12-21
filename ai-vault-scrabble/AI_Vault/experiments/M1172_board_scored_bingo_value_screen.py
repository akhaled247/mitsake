"""M1172: score legal post-refill bingos on the actual root board."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _board_after, _rank_search_candidates
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1172_frozen_fixtures.json"
OUT = EXP / "M1172_board_scored_bingo_value_results.json"
PROGRESS = EXP / "M1172_progress.jsonl"
WORLD_COUNT = 96
DISCOVERY = 32


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def action_json(move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def tile_key(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter.lower() if tile.is_blank else tile.letter


def token_tile(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    return Tile(token.upper(), token.islower())


def make_pairs(path: Path) -> list[tuple[dict, dict]]:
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


def seed_for(identity: str, sample: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1172|{identity}|{sample}".encode()).digest()[:8], "big")


def freeze(lexicon) -> list[dict]:
    fixtures = []
    for cluster in range(25, 37):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        game = summary["games"][0]
        trace_path = EXP / game["trace"]
        wanted_phase = "early" if cluster <= 30 else "middle"
        selected = None
        for decision_index, (start, done) in enumerate(make_pairs(trace_path)):
            if start.get("engine") != "Mitsake" or done.get("action", {}).get("kind") != "play":
                continue
            bag = int(start["view"]["bag_count"])
            phase = "early" if bag >= 45 else "middle" if 20 <= bag < 45 else None
            if phase != wanted_phase:
                continue
            view = parse_view(start["view"], lexicon)
            legal = generate_plays(view.board, view.rack, lexicon)
            actual = next((move for move in legal if move.placement_key() == action_key(done["action"])), None)
            if actual is None:
                raise RuntimeError(f"recorded play is illegal in c{cluster} decision {decision_index}")
            roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
            if len(roots) < 2:
                raise RuntimeError(f"fewer than two legal roots in c{cluster}")
            if actual.placement_key() not in {move.placement_key() for move in roots}:
                roots = roots[:5] + [actual]
            identity = digest({"public_view": start["view"], "recorded_action": done["action"],
                               "cluster": cluster, "phase": phase, "decision": decision_index})
            selected = {
                "cluster": cluster, "game": 0, "phase": phase, "decision_index": decision_index,
                "trace": str(trace_path), "view": start["view"], "recorded_action": done["action"],
                "root_actions": [action_json(move) for move in roots], "view_hash": identity,
                "world_seeds": [seed_for(identity, i) for i in range(WORLD_COUNT)],
            }
            break
        if selected is None:
            raise RuntimeError(f"no eligible {wanted_phase} view in cluster {cluster}")
        fixtures.append(selected)
    if len(fixtures) != 12 or sum(f["phase"] == "early" for f in fixtures) != 6:
        raise RuntimeError("M1172 phase and cohort requirements failed")
    return fixtures


def sampled_bag(view, seed: int) -> tuple[list[str], int]:
    pool = list(view.unseen.elements())
    rng = random.Random(seed)
    rng.shuffle(pool)
    hidden = pool[:view.opponent_rack_size]
    bag = pool[view.opponent_rack_size:]
    rng.shuffle(bag)
    if len(hidden) != view.opponent_rack_size or len(bag) < 7:
        raise RuntimeError("world cannot supply the public hidden rack/refill")
    if len(pool) != view.bag_count + view.opponent_rack_size:
        raise RuntimeError("public unseen count differs from bag plus opponent rack")
    return bag, len(hidden)


def evaluate_fixture(fixture: dict, lexicon) -> dict:
    view = parse_view(fixture["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    root_keys = [action_json(move) for move in roots]
    if root_keys != fixture["root_actions"]:
        raise RuntimeError("frozen six-root set changed")
    if not any(move.placement_key() == action_key(fixture["recorded_action"]) for move in legal):
        raise RuntimeError("recorded action is no longer legal")
    leaves = [remaining_letters(view.rack, move.placements) for move in roots]
    static_values = [float(move.score) + leave_value(leave, lexicon_name=lexicon.name)
                     for move, leave in zip(roots, leaves)]
    baseline_index = max(range(len(roots)), key=lambda i: (static_values[i], -i))
    root_boards = [_board_after(view.board, move) for move in roots]
    world_values = []
    for seed in fixture["world_seeds"]:
        bag, hidden_count = sampled_bag(view, int(seed))
        scores = []
        for move, leave, board in zip(roots, leaves, root_boards):
            needed = 7 - len(leave)
            rack = [token_tile(token) for token in leave + bag[:needed]]
            if len(rack) != 7:
                raise RuntimeError("refilled rack does not contain seven tiles")
            if board.tile_count() + len(rack) + hidden_count + len(bag) - needed != 100:
                raise RuntimeError("root/refill transition violates 100-tile conservation")
            plays = generate_plays(board, rack, lexicon)
            bingo_scores = [int(play.score) for play in plays if len(play.placements) == 7]
            scores.append(max(bingo_scores, default=0))
        world_values.append(scores)
    candidate_index = max(
        range(len(roots)),
        key=lambda i: (float(roots[i].score) + statistics.mean(world[i] for world in world_values[:DISCOVERY]),
                       i == baseline_index, -i),
    )
    heldout = world_values[DISCOVERY:]
    deltas = [float(roots[candidate_index].score - roots[baseline_index].score)
              + world[candidate_index] - world[baseline_index] for world in heldout]
    return {
        "cluster": fixture["cluster"], "phase": fixture["phase"], "root_count": len(roots),
        "baseline_index": baseline_index, "candidate_index": candidate_index,
        "changed": candidate_index != baseline_index,
        "baseline_action": root_keys[baseline_index], "candidate_action": root_keys[candidate_index],
        "static_values": static_values,
        "discovery_mean_bingo_score": [statistics.mean(row[i] for row in world_values[:DISCOVERY])
                                        for i in range(len(roots))],
        "heldout_bingo_score_by_world_and_root": heldout,
        "heldout_delta_by_world": deltas,
        "heldout_delta_mean": statistics.mean(deltas),
        "tile_checks": WORLD_COUNT * len(roots),
    }


def hierarchical_ci(rows: list[dict], reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(row)
    clusters = sorted(grouped)
    rng = random.Random(1171)
    estimates = []
    for _ in range(reps):
        values = []
        for _ in clusters:
            row = rng.choice([r for c in clusters for r in grouped[c]])
            worlds = row["heldout_delta_by_world"]
            values.extend(rng.choice(worlds) for _ in worlds)
        estimates.append(statistics.mean(values))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    if args.mode == "preflight":
        if any(p.exists() for p in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite M1172 artifacts")
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        fixtures = freeze(lexicon)
        FIX.write_text(json.dumps({"experiment": "M1172", "status": "PUBLIC_FIXTURES_FROZEN",
                                   "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PUBLIC_FIXTURES_FROZEN", "views": len(fixtures),
                          "clusters": len({f["cluster"] for f in fixtures}),
                          "early": sum(f["phase"] == "early" for f in fixtures),
                          "middle": sum(f["phase"] == "middle" for f in fixtures)}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists():
        raise RuntimeError("execute requires frozen fixtures and no final result")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    fixture_hash = hashlib.sha256(FIX.read_bytes()).hexdigest()
    completed = {}
    if PROGRESS.exists():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            if item.get("fixture_hash") != fixture_hash:
                raise RuntimeError("progress belongs to different frozen fixtures")
            completed[int(item["index"])] = item["record"]
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter()
    with PROGRESS.open("a", encoding="utf-8") as stream:
        for index, fixture in enumerate(frozen["fixtures"]):
            if index in completed:
                continue
            row = evaluate_fixture(fixture, lexicon)
            completed[index] = row
            stream.write(json.dumps({"fixture_hash": fixture_hash, "index": index, "record": row}) + "\n")
            stream.flush()
    rows = [completed[i] for i in range(len(frozen["fixtures"]))]
    changed = sum(row["changed"] for row in rows)
    phase_changed = {p: sum(row["changed"] for row in rows if row["phase"] == p)
                     for p in ("early", "middle")}
    phase_mean = {p: statistics.mean(row["heldout_delta_mean"] for row in rows if row["phase"] == p)
                  for p in ("early", "middle")}
    mean = statistics.mean(row["heldout_delta_mean"] for row in rows)
    ci = hierarchical_ci(rows)
    advance = changed >= 3 and min(phase_changed.values()) >= 1 and mean >= 1.0 and ci[0] > 0.0 and min(phase_mean.values()) >= -1.0
    result = {
        "experiment": "M1172", "status": "COMPLETE_BOARD_SCORED_BINGO_VALUE_SCREEN",
        "views": len(rows), "clusters": len({row["cluster"] for row in rows}),
        "changed_roots": changed, "changed_by_phase": phase_changed,
        "heldout_mean_gain": mean, "heldout_hierarchical_95_ci": ci,
        "phase_mean_gain": phase_mean, "runtime_seconds": time.perf_counter() - started,
        "advance": advance, "records": rows,
        "limitations": ["archived M1126 development views", "six-root restricted set",
                        "one refill and next-own bingo only; no intervening opponent play",
                        "proxy utility is not win probability or strength"],
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in (Path(__file__), FIX,
                                Path(__file__).with_name("M1172_board_scored_bingo_value_preregistration.md"),
                                Path(default_lexicon_path()))},
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

