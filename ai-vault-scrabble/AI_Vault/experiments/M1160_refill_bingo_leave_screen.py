"""M1160: held-out public-refill bingo proxy for candidate root leaves."""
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

from scrabble_engine.agents import (
    _board_after,
    _rank_search_candidates,
    _tile_key,
    _tiles_after_play,
)
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.native_bridge import native_board_has_legal_bingos
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1160_frozen_fixtures.json"
OUT = EXP / "M1160_refill_bingo_leave_results.json"
PROGRESS = EXP / "M1160_progress.jsonl"
DISCOVERY = 16
HELDOUT = 32
WORLD_COUNT = DISCOVERY + HELDOUT
BINGO_VALUE = 50.0


def move_key_json(move: Move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def world_seed(view_hash: str, world: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1160|{view_hash}|{world}".encode()).digest()[:8], "big")


def select_fixtures(lexicon) -> list[dict]:
    selected: dict[str, list[dict]] = {"early": [], "middle": []}
    used_clusters: set[int] = set()
    for cluster in range(13, 41):
        trace = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        events = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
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
            if (phase and cluster not in used_clusters and len(selected[phase]) < 6 and action.get("kind") == "play"
                    and len(raw["rack"]) == 7):
                view = parse_view(raw, lexicon)
                if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count:
                    raise RuntimeError("public inventory mismatch")
                if view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100:
                    raise RuntimeError("100-tile inventory mismatch")
                plays = generate_plays(view.board, view.rack, lexicon)
                actual_key = action_key(action)
                actual = next((move for move in plays if move.placement_key() == actual_key), None)
                roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                if actual is None:
                    raise RuntimeError(f"recorded move illegal in M1126 cluster {cluster}")
                if len(roots) == 6:
                    record = {"cluster": cluster, "phase": phase, "bag_count": bag,
                              "view": raw, "action": action,
                              "root_keys": [move_key_json(move) for move in roots],
                              "view_action_hash": digest({"view": raw, "action": action})}
                    selected[phase].append(record)
                    used_clusters.add(cluster)
            pending = None
        if len(selected["early"]) == 6 and len(selected["middle"]) == 6:
            break
    if any(len(rows) != 6 for rows in selected.values()):
        raise RuntimeError(f"incomplete cohort: { {k: len(v) for k,v in selected.items()} }")
    return selected["early"] + selected["middle"]


def parity_smoke(lexicon) -> dict:
    """Compare batched native predicate with full generation on disjoint views."""
    checks = 0
    for cluster in (1, 2, 3):
        trace = EXP / f"M1126_depth2_cluster{cluster:02d}_game1.trace.jsonl"
        events = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
        raw = next(event["view"] for event in events
                   if event.get("event") == "decision_start" and event.get("engine") == "Mitsake")
        view = parse_view(raw, lexicon)
        pool = list(view.unseen.elements())
        racks = [list(view.rack)]
        for index in range(2):
            sampled = pool.copy()
            random.Random(116000 + cluster * 17 + index).shuffle(sampled)
            tokens = sampled[:7]
            racks.append([Tile("?", True) if token == "?" else Tile(token, False) for token in tokens])
        native = native_board_has_legal_bingos(view.board, racks, lexicon)
        python = [any(len(move.placements) == 7 for move in generate_plays(view.board, rack, lexicon))
                  for rack in racks]
        if native != python:
            raise RuntimeError(f"native bingo parity mismatch on disjoint cluster {cluster}")
        checks += len(racks)
    return {"status": "PASS", "views": 3, "rack_board_pairs": checks}


def materialize_racks(view: PublicView, moves: list[Move], worlds: list[list[str]]) -> list[list[dict]]:
    outputs = []
    for move in moves:
        leave = _tiles_after_play(list(view.rack), move.placements)
        draw_count = min(7 - len(leave), view.bag_count)
        after = _board_after(view.board, move)
        racks: list[list[Tile]] = []
        for pool in worlds:
            drawn = pool[:draw_count]
            racks.append(leave + [Tile("?", True) if token == "?" else Tile(token, False) for token in drawn])
        if any(len(rack) != 7 for rack in racks):
            raise RuntimeError("refill did not produce seven tiles")
        bingo = native_board_has_legal_bingos(after, racks, view.lexicon)
        if len(bingo) != len(worlds):
            raise RuntimeError("native bingo batch length mismatch")
        klv = leave_value([_tile_key(tile) for tile in leave], lexicon_name=view.lexicon.name)
        outputs.append({"move": move, "leave": leave, "draw_count": draw_count,
                        "score": float(move.score), "klv": float(klv),
                        "bingo": [int(value) for value in bingo],
                        "proxy_by_world": [float(move.score) + float(klv) + BINGO_VALUE * int(value)
                                           for value in bingo]})
    return outputs


def hierarchical_bootstrap(view_rows: list[dict], reps: int = 10_000) -> list[float]:
    rng = random.Random(1160)
    estimates = []
    for _ in range(reps):
        sampled_views = [rng.choice(view_rows) for _ in view_rows]
        per_view = []
        for row in sampled_views:
            world_deltas = row["heldout_world_deltas"]
            per_view.append(statistics.mean(rng.choices(world_deltas, k=len(world_deltas))))
        estimates.append(statistics.mean(per_view))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def execute(lexicon, fixtures: list[dict]) -> dict:
    started = time.perf_counter()
    rows = []
    for fixture_index, fixture in enumerate(fixtures):
        view = parse_view(fixture["view"], lexicon)
        plays = generate_plays(view.board, view.rack, lexicon)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if [move_key_json(move) for move in roots] != fixture["root_keys"]:
            raise RuntimeError("frozen root identities changed")
        actual = next((move for move in plays if move.placement_key() == action_key(fixture["action"])), None)
        if actual is None:
            raise RuntimeError("recorded action failed exact legality replay")
        candidates = list(roots)
        if all(move.placement_key() != actual.placement_key() for move in candidates):
            candidates.append(actual)

        world_pools = []
        for world_index in range(WORLD_COUNT):
            pool = list(view.unseen.elements())
            random.Random(world_seed(fixture["view_action_hash"], world_index)).shuffle(pool)
            world_pools.append(pool)
        for pool in world_pools:
            if Counter(pool) != view.unseen:
                raise RuntimeError("world did not preserve public unseen multiset")
        evals = materialize_racks(view, candidates, world_pools)
        selected_index = max(
            range(len(candidates)),
            key=lambda i: (statistics.mean(evals[i]["proxy_by_world"][:DISCOVERY]),
                           -i),
        )
        control_index = next(i for i, move in enumerate(candidates)
                             if move.placement_key() == actual.placement_key())
        candidate_eval, control_eval = evals[selected_index], evals[control_index]
        heldout_deltas = [candidate_eval["proxy_by_world"][i] - control_eval["proxy_by_world"][i]
                          for i in range(DISCOVERY, WORLD_COUNT)]
        row = {
            "cluster": fixture["cluster"], "phase": fixture["phase"],
            "view_action_hash": fixture["view_action_hash"],
            "candidate_changed": selected_index != control_index,
            "control_move_key": move_key_json(control_eval["move"]),
            "candidate_move_key": move_key_json(candidate_eval["move"]),
            "control_score": control_eval["score"], "candidate_score": candidate_eval["score"],
            "control_leave_klv": control_eval["klv"], "candidate_leave_klv": candidate_eval["klv"],
            "control_discovery_bingo_rate": statistics.mean(control_eval["bingo"][:DISCOVERY]),
            "candidate_discovery_bingo_rate": statistics.mean(candidate_eval["bingo"][:DISCOVERY]),
            "control_heldout_bingo_rate": statistics.mean(control_eval["bingo"][DISCOVERY:]),
            "candidate_heldout_bingo_rate": statistics.mean(candidate_eval["bingo"][DISCOVERY:]),
            "heldout_world_deltas": heldout_deltas,
            "heldout_world_deltas_mean": statistics.mean(heldout_deltas),
            "candidate_evaluation_count": len(candidates),
        }
        rows.append(row)
        PROGRESS.open("a", encoding="utf-8").write(json.dumps({"completed": fixture_index + 1,
            "total": len(fixtures), "cluster": fixture["cluster"], "elapsed_seconds": time.perf_counter() - started}) + "\n")
        print(json.dumps({"completed": fixture_index + 1, "total": len(fixtures),
                          "phase": fixture["phase"], "changed": row["candidate_changed"],
                          "heldout_delta": row["heldout_world_deltas_mean"]}), flush=True)

    mean_delta = statistics.mean(row["heldout_world_deltas_mean"] for row in rows)
    ci = hierarchical_bootstrap(rows)
    phase_summary = {
        phase: {"views": sum(row["phase"] == phase for row in rows),
                "changed": sum(row["phase"] == phase and row["candidate_changed"] for row in rows),
                "mean_heldout_delta": statistics.mean(row["heldout_world_deltas_mean"]
                    for row in rows if row["phase"] == phase)}
        for phase in ("early", "middle")
    }
    result = {
        "experiment": "M1160", "status": "COMPLETE_PUBLIC_REFILL_PROXY_SCREEN",
        "frozen_views": len(fixtures), "discovery_worlds_per_view": DISCOVERY,
        "heldout_worlds_per_view": HELDOUT, "bingo_value": BINGO_VALUE,
        "changed_actions": sum(row["candidate_changed"] for row in rows),
        "heldout_mean_proxy_delta": mean_delta, "hierarchical_95_ci": ci,
        "phase_summary": phase_summary, "runtime_seconds": time.perf_counter() - started,
        "results": rows,
        "gates": {"changed_at_least_3": sum(row["candidate_changed"] for row in rows) >= 3,
                  "mean_at_least_1": mean_delta >= 1.0, "ci_lower_above_zero": ci[0] > 0,
                  "no_phase_mean_below_zero": all(v["mean_heldout_delta"] >= 0 for v in phase_summary.values()),
                  "advance": sum(row["candidate_changed"] for row in rows) >= 3 and mean_delta >= 1.0
                            and ci[0] > 0 and all(v["mean_heldout_delta"] >= 0
                                                 for v in phase_summary.values())},
        "limitations": ["one-step post-own-play board omits the opponent reply",
                        "public-unseen refill marginal assumes random allocation of unseen tiles",
                        "fixed 50-point bingo bonus is a development proxy, not a win utility",
                        "historical M1126 positions and a small candidate set; no strength inference"],
    }
    result["sha256"] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in (Path(__file__), Path(default_lexicon_path()),
                                     ROOT / "mitsake/scrabble_engine/agents.py",
                                     ROOT / "mitsake/scrabble_engine/native_bridge.py")}
    return result


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "preflight":
        if any(path.exists() for path in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite an existing M1160 artifact")
        fixtures = select_fixtures(lexicon)
        if len({fixture["cluster"] for fixture in fixtures}) != 12:
            raise RuntimeError("fixtures are not from 12 distinct clusters")
        frozen = [{key: value for key, value in fixture.items() if key not in ("view", "action")}
                  for fixture in fixtures]
        FIX.write_text(json.dumps({"experiment": "M1160", "status": "PREFLIGHT_PASS_BEFORE_WORLDS",
                                   "fixtures": fixtures, "frozen_identities": frozen}, indent=2) + "\n",
                       encoding="utf-8")
        parity = parity_smoke(lexicon)
        frozen_file = json.loads(FIX.read_text(encoding="utf-8"))
        frozen_file["disjoint_parity_smoke"] = parity
        FIX.write_text(json.dumps(frozen_file, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PREFLIGHT_PASS", "views": len(fixtures),
                          "clusters": [row["cluster"] for row in fixtures],
                          "phases": dict(Counter(row["phase"] for row in fixtures)),
                          "disjoint_parity_smoke": parity}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists():
        raise RuntimeError("missing preflight fixture or result already exists")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    result = execute(lexicon, frozen["fixtures"])
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key not in ("results", "sha256")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
