"""M1162: equal-call sequential halving versus fixed equal root sampling."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

import M1155_depth3_rollout_screen as rollout_core
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1162_frozen_fixtures.json"
OUT = EXP / "M1162_root_racing_results.json"
PROGRESS = EXP / "M1162_progress.jsonl"


def key_json(move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def select_fixtures(lexicon) -> list[dict]:
    selected = {"early": [], "middle": []}
    used: set[int] = set()
    for cluster in range(1, 41):
        path = EXP / f"M1126_control_cluster{cluster:02d}_game0.trace.jsonl"
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        pending = None
        for event in events:
            if event.get("event") == "decision_start" and event.get("engine") == "Mitsake":
                pending = event
                continue
            if event.get("event") != "decision_complete" or pending is None:
                continue
            if event.get("engine") != "Mitsake":
                pending = None
                continue
            raw = pending["view"]
            bag = int(raw["bag_count"])
            phase = "early" if bag >= 45 else "middle" if bag >= 20 else None
            action = event.get("action", {})
            if phase and cluster not in used and len(selected[phase]) < 6 and action.get("kind") == "play" and len(raw["rack"]) == 7:
                view = parse_view(raw, lexicon)
                if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count
                        or view.board.tile_count() + 7 + view.opponent_rack_size + view.bag_count != 100):
                    raise RuntimeError("public tile conservation failed")
                plays = generate_plays(view.board, view.rack, lexicon)
                actual = next((move for move in plays if move.placement_key() == action_key(action)), None)
                roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                if actual is None:
                    raise RuntimeError(f"recorded action illegal, cluster {cluster}")
                if actual.placement_key() not in {move.placement_key() for move in roots}:
                    roots = roots[:5] + [actual]
                if len(roots) == 6:
                    record = {"cluster": cluster, "phase": phase, "bag_count": bag,
                              "view": raw, "action": action,
                              "roots": [key_json(move) for move in roots],
                              "view_action_hash": digest({"view": raw, "action": action})}
                    selected[phase].append(record)
                    used.add(cluster)
            pending = None
        if len(selected["early"]) == 6 and len(selected["middle"]) == 6:
            break
    if len(used) != 12 or any(len(rows) != 6 for rows in selected.values()):
        raise RuntimeError(f"cohort incomplete: { {phase:len(rows) for phase,rows in selected.items()} }")
    return selected["early"] + selected["middle"]


def bootstrap(rows: list[dict], reps: int = 10_000) -> list[float]:
    rng = random.Random(1162)
    values = []
    for _ in range(reps):
        chosen_views = [rng.choice(rows) for _ in rows]
        view_means = [statistics.mean(rng.choices(row["heldout_deltas"], k=32)) for row in chosen_views]
        values.append(statistics.mean(view_means))
    values.sort()
    return [values[249], values[9749]]


def execute(lexicon, fixtures: list[dict]) -> dict:
    start = time.perf_counter()
    results = []
    PROGRESS.write_text("", encoding="utf-8")
    for view_index, fixture in enumerate(fixtures):
        view = parse_view(fixture["view"], lexicon)
        plays = generate_plays(view.board, view.rack, lexicon)
        actual = next((move for move in plays if move.placement_key() == action_key(fixture["action"])), None)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if actual is None:
            raise RuntimeError("recorded root no longer legal")
        if actual.placement_key() not in {move.placement_key() for move in roots}:
            roots = roots[:5] + [actual]
        if [key_json(move) for move in roots] != fixture["roots"]:
            raise RuntimeError("frozen root identities changed")
        worlds = [rollout_core.sample_world(view, f"M1162|{fixture['view_action_hash']}|{world}")
                  for world in range(48)]
        for opp, bag in worlds:
            if Counter(opp + bag) != view.unseen:
                raise RuntimeError("hidden rack/bag world does not conserve public unseen tiles")

        values: dict[int, dict[int, float]] = {index: {} for index in range(6)}
        control_start = time.perf_counter()
        for root_index, move in enumerate(roots):
            for world_index in range(8):
                opp, bag = worlds[world_index]
                values[root_index][world_index] = rollout_core.rollout(view, move, opp, bag, 2)["utility"]
        control_wall = time.perf_counter() - control_start
        control_index = max(range(6), key=lambda i: (statistics.mean(values[i][w] for w in range(8)), -i))

        candidate_start = time.perf_counter()
        survivors = list(range(6))
        stage1 = {i: [] for i in survivors}
        for root_index in survivors:
            for world_index in range(3):
                opp, bag = worlds[world_index]
                stage1[root_index].append(rollout_core.rollout(view, roots[root_index], opp, bag, 2)["utility"])
                values[root_index][world_index] = stage1[root_index][-1]
        survivors = sorted(survivors, key=lambda i: (statistics.mean(stage1[i]), -i), reverse=True)[:3]
        stage2 = {}
        for root_index in survivors:
            stage2[root_index] = []
            for world_index in range(3, 7):
                opp, bag = worlds[world_index]
                stage2[root_index].append(rollout_core.rollout(view, roots[root_index], opp, bag, 2)["utility"])
                values[root_index][world_index] = stage2[root_index][-1]
        survivors = sorted(survivors, key=lambda i: (statistics.mean([*stage1[i], *stage2[i]]), -i), reverse=True)[:2]
        stage3 = {}
        for root_index in survivors:
            stage3[root_index] = []
            for world_index in range(7, 16):
                opp, bag = worlds[world_index]
                stage3[root_index].append(rollout_core.rollout(view, roots[root_index], opp, bag, 2)["utility"])
                values[root_index][world_index] = stage3[root_index][-1]
        candidate_index = max(survivors,
            key=lambda i: (statistics.mean([*stage1[i], *stage2[i], *stage3[i]]), -i))
        candidate_wall = time.perf_counter() - candidate_start
        heldout = []
        for world_index in range(16, 48):
            opp, bag = worlds[world_index]
            control = rollout_core.rollout(view, roots[control_index], opp, bag, 2)["utility"]
            candidate = rollout_core.rollout(view, roots[candidate_index], opp, bag, 2)["utility"]
            heldout.append(candidate - control)
        row = {"cluster": fixture["cluster"], "phase": fixture["phase"],
               "view_action_hash": fixture["view_action_hash"],
               "control_root_index": control_index, "candidate_root_index": candidate_index,
               "control_root": fixture["roots"][control_index],
               "candidate_root": fixture["roots"][candidate_index],
               "changed": control_index != candidate_index,
               "stage1_survivors": sorted(stage1, key=lambda i: (statistics.mean(stage1[i]), -i), reverse=True)[:3],
               "stage2_survivors": survivors,
               "control_discovery_values": {str(i): {str(w): value for w, value in values[i].items() if w < 8}
                                            for i in range(6)},
               "candidate_stage_values": {"stage1": {str(i): stage1[i] for i in stage1},
                                          "stage2": {str(i): stage2[i] for i in stage2},
                                          "stage3": {str(i): stage3[i] for i in stage3}},
               "heldout_deltas": heldout, "heldout_mean_delta": statistics.mean(heldout),
               "control_discovery_wall_seconds": control_wall,
               "candidate_discovery_wall_seconds": candidate_wall,
               "work_ratio": candidate_wall / max(1e-9, control_wall)}
        results.append(row)
        PROGRESS.open("a", encoding="utf-8").write(json.dumps({"completed": view_index + 1,
            "total": len(fixtures), "cluster": fixture["cluster"], "elapsed_seconds": time.perf_counter() - start}) + "\n")
        print(json.dumps({"completed": view_index + 1, "total": len(fixtures), "phase": fixture["phase"],
                          "changed": row["changed"], "delta": row["heldout_mean_delta"],
                          "work_ratio": row["work_ratio"]}), flush=True)

    mean_delta = statistics.mean(row["heldout_mean_delta"] for row in results)
    ci = bootstrap(results)
    phases = {phase: {"views": sum(row["phase"] == phase for row in results),
                      "changed": sum(row["phase"] == phase and row["changed"] for row in results),
                      "mean_delta": statistics.mean(row["heldout_mean_delta"] for row in results
                                                    if row["phase"] == phase)}
              for phase in ("early", "middle")}
    ratios = sorted(row["work_ratio"] for row in results)
    p90 = ratios[10]
    return {"experiment": "M1162", "status": "COMPLETE_EQUAL_CALL_ROOT_RACING_SCREEN",
            "views": len(results), "discovery_calls_per_arm": 48, "heldout_worlds_per_view": 32,
            "changed": sum(row["changed"] for row in results), "heldout_mean_delta": mean_delta,
            "hierarchical_95_ci": ci, "phase_summary": phases, "p90_wall_ratio": p90,
            "runtime_seconds": time.perf_counter() - start, "results": results,
            "gates": {"changed_at_least_3": sum(row["changed"] for row in results) >= 3,
                      "mean_at_least_1": mean_delta >= 1.0, "ci_lower_above_zero": ci[0] > 0,
                      "no_phase_below_minus_1": all(value["mean_delta"] >= -1.0 for value in phases.values()),
                      "p90_ratio_at_most_1_25": p90 <= 1.25,
                      "advance": sum(row["changed"] for row in results) >= 3 and mean_delta >= 1.0
                                and ci[0] > 0 and all(value["mean_delta"] >= -1.0 for value in phases.values())
                                and p90 <= 1.25},
            "limitations": ["development proxy and historical positions, not game outcomes",
                            "uniform public-unseen hidden-rack model",
                            "finite six-root candidate pool", "same work is matched by rollout count, actual wall ratio separately gated"],
            "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                       for path in (Path(__file__), Path(rollout_core.__file__), Path(default_lexicon_path()),
                                    ROOT / "mitsake/scrabble_engine/agents.py")}}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "preflight":
        if any(path.exists() for path in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite M1162 artifacts")
        fixtures = select_fixtures(lexicon)
        FIX.write_text(json.dumps({"experiment": "M1162", "status": "PREFLIGHT_PASS_BEFORE_WORLDS",
            "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PREFLIGHT_PASS", "clusters": [row["cluster"] for row in fixtures],
                          "phases": dict(Counter(row["phase"] for row in fixtures))}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists() or PROGRESS.exists():
        raise RuntimeError("missing frozen fixtures or M1162 execution already started")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    PROGRESS.write_text("", encoding="utf-8")
    result = execute(lexicon, frozen["fixtures"])
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key not in ("results", "sha256")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
