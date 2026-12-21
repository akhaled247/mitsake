"""M1161: independent fresh-position replication of M1160's frozen proxy screen."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[3]
sys.path.insert(0, str(EXP))
sys.path.insert(0, str(ROOT / "mitsake"))

import M1160_refill_bingo_leave_screen as m1160
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays

FIX = EXP / "M1161_frozen_fixtures.json"
OUT = EXP / "M1161_refill_bingo_leave_results.json"
PROGRESS = EXP / "M1161_progress.jsonl"


def seed_for(view_hash: str, world: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1161|{view_hash}|{world}".encode()).digest()[:8], "big")


def selected_fixtures(lexicon) -> list[dict]:
    selected = {"early": [], "middle": []}
    used: set[int] = set()
    for cluster in range(25, 41):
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
            if phase and cluster not in used and len(selected[phase]) < 6 and action.get("kind") == "play" and len(raw["rack"]) == 7:
                view = parse_view(raw, lexicon)
                if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count:
                    raise RuntimeError("public inventory mismatch")
                if view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100:
                    raise RuntimeError("100-tile inventory mismatch")
                plays = generate_plays(view.board, view.rack, lexicon)
                actual = next((move for move in plays if move.placement_key() == action_key(action)), None)
                roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                if actual is None:
                    raise RuntimeError(f"recorded action illegal in M1126 cluster {cluster}")
                if len(roots) == 6:
                    key = m1160.digest({"view": raw, "action": action})
                    selected[phase].append({"cluster": cluster, "phase": phase, "bag_count": bag,
                        "view": raw, "action": action,
                        "root_keys": [m1160.move_key_json(move) for move in roots],
                        "view_action_hash": key})
                    used.add(cluster)
            pending = None
        if len(selected["early"]) == 6 and len(selected["middle"]) == 6:
            break
    if any(len(rows) != 6 for rows in selected.values()) or len(used) != 12:
        raise RuntimeError(f"incomplete or overlapping cohort: { {k: len(v) for k,v in selected.items()} }")
    return selected["early"] + selected["middle"]


def bootstrap(rows: list[dict], reps: int = 10_000) -> list[float]:
    rng = random.Random(1161)
    estimates = []
    for _ in range(reps):
        sampled_views = [rng.choice(rows) for _ in rows]
        view_means = []
        for row in sampled_views:
            deltas = row["heldout_world_deltas"]
            view_means.append(statistics.mean(rng.choices(deltas, k=len(deltas))))
        estimates.append(statistics.mean(view_means))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "preflight":
        if any(path.exists() for path in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite M1161 artifacts")
        fixtures = selected_fixtures(lexicon)
        parity = m1160.parity_smoke(lexicon)
        FIX.write_text(json.dumps({"experiment": "M1161", "status": "PREFLIGHT_PASS_BEFORE_WORLDS",
            "fixtures": fixtures,
            "frozen_identities": [{key: value for key, value in fixture.items() if key not in ("view", "action")}
                                  for fixture in fixtures],
            "disjoint_parity_smoke": parity}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PREFLIGHT_PASS", "clusters": [row["cluster"] for row in fixtures],
                          "phases": dict(Counter(row["phase"] for row in fixtures)),
                          "disjoint_parity_smoke": parity}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists() or PROGRESS.exists():
        raise RuntimeError("missing frozen fixtures or M1161 already has execution artifacts")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    m1160.world_seed = seed_for
    m1160.PROGRESS = PROGRESS
    m1160.hierarchical_bootstrap = bootstrap
    PROGRESS.write_text("", encoding="utf-8")
    result = m1160.execute(lexicon, frozen["fixtures"])
    result["experiment"] = "M1161"
    result["status"] = "COMPLETE_INDEPENDENT_PUBLIC_REFILL_REPLICATION"
    result["preregistration"] = "M1161_refill_bingo_leave_replication_preregistration.md"
    result["sha256"][str(Path(__file__))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key not in ("results", "sha256")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
