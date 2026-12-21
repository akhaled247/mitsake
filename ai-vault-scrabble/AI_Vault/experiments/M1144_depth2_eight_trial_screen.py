"""M1144: heldout utility screen for 4 vs 8 depth-2 trials per root."""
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
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.evaluate import remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1133_root_refill_order_screen import sampled_rack, trial_value

EXP = Path(__file__).resolve().parent
FIX = EXP / "M1144_frozen_fixtures.json"
PROGRESS = EXP / "M1144_progress.jsonl"
OUT = EXP / "M1144_results.json"
SELECTION_PHASES = ("early", "middle", "late")


def phase(bag: int) -> str | None:
    return "early" if bag >= 45 else "middle" if bag >= 20 else "late" if bag >= 7 else None


def action_key(action: dict) -> tuple:
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"]))
                        for p in action.get("placements", [])))


def root_id(move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode("utf-8")).hexdigest()[:16]


def selection_preflight(lexicon) -> list[dict]:
    pool = {p: [] for p in SELECTION_PHASES}
    for cluster in range(13, 41):
        path = EXP / f"M1126_depth2_cluster{cluster:02d}_game0.trace.jsonl"
        seen = set()
        pending = None
        for line in path.read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            if event.get("event") == "decision_start":
                pending = event
                continue
            if event.get("event") != "decision_complete" or pending is None:
                continue
            if event.get("engine") == "Mitsake":
                raw, action = pending["view"], event.get("action", {})
                ph = phase(int(raw["bag_count"]))
                if ph and ph not in seen and action.get("kind") == "play" and len(raw["rack"]) == 7:
                    view = parse_view(raw, lexicon)
                    if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or
                            view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
                        raise RuntimeError(f"public inventory mismatch in preflight, cluster {cluster}")
                    plays = generate_plays(view.board, view.rack, lexicon)
                    if len(plays) >= 6 and any(m.placement_key() == action_key(action) for m in plays):
                        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                        if len(roots) == 6:
                            payload = json.dumps({"view": raw, "action": action}, sort_keys=True, separators=(",", ":"))
                            pool[ph].append({"cluster": cluster, "phase": ph, "view": raw, "action": action,
                                "view_action_sha256": hashlib.sha256(payload.encode()).hexdigest(),
                                "root_ids": [root_id(m) for m in roots]})
                            seen.add(ph)
            pending = None
    selected, used_clusters = [], set()
    for ph in SELECTION_PHASES:
        for row in pool[ph]:
            if row["cluster"] in used_clusters:
                continue
            selected.append(row)
            used_clusters.add(row["cluster"])
            if sum(x["phase"] == ph for x in selected) == 4:
                break
    if len(selected) != 12 or len(used_clusters) != 12 or any(sum(x["phase"] == p for x in selected) != 4 for p in SELECTION_PHASES):
        raise RuntimeError("M1144 complete preflight could not select four distinct clusters per phase")
    return selected


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("preflight", "execute"):
        raise SystemExit("usage: M1144_depth2_eight_trial_screen.py preflight|execute")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lexicon.name):
        raise RuntimeError("local NWL23 KLV2 unavailable")
    if sys.argv[1] == "preflight":
        if any(path.exists() for path in (FIX, PROGRESS, OUT)):
            raise RuntimeError("M1144 artifacts already exist; refusing overwrite")
        fixtures = selection_preflight(lexicon)
        manifest = {"experiment": "M1144", "preflight": "PASS_BEFORE_UTILITY", "fixtures": fixtures,
                    "klv2_path": str(configured_klv2_path()),
                    "klv2_sha256": hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest()}
        FIX.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"preflight": manifest["preflight"], "views": len(fixtures),
                          "clusters": [r["cluster"] for r in fixtures],
                          "phase_counts": dict(Counter(r["phase"] for r in fixtures))}, indent=2))
        return 0

    if not FIX.exists() or PROGRESS.exists() or OUT.exists():
        raise RuntimeError("M1144 execute requires frozen cohort and absent output files")
    manifest = json.loads(FIX.read_text(encoding="utf-8"))
    if manifest.get("preflight") != "PASS_BEFORE_UTILITY" or len(manifest.get("fixtures", [])) != 12:
        raise RuntimeError("M1144 frozen fixture manifest invalid")
    if hashlib.sha256(configured_klv2_path().read_bytes()).hexdigest() != manifest["klv2_sha256"]:
        raise RuntimeError("M1144 KLV2 changed since preflight")
    started = time.perf_counter()
    PROGRESS.write_text("", encoding="utf-8")
    results = []
    for view_index, fixture in enumerate(manifest["fixtures"]):
        view = parse_view(fixture["view"], lexicon)
        if (sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count or
                view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100):
            raise RuntimeError("M1144 frozen public view violates inventory")
        plays = generate_plays(view.board, view.rack, lexicon)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if len(roots) != 6 or [root_id(m) for m in roots] != fixture["root_ids"]:
            raise RuntimeError("M1144 regenerated root set differs from preflight")
        worlds = []
        for world_index in range(40):
            world_id = f"M1144|{fixture['view_action_sha256']}|{world_index}"
            rack = sampled_rack(view, world_id)
            if len(rack) != view.opponent_rack_size or Counter(t.token() for t in rack) - view.unseen:
                raise RuntimeError("M1144 sampled opponent rack violates public inventory")
            worlds.append((world_id, rack))
        discovery_values = [[None] * 8 for _ in roots]
        control_wall = candidate_wall = 0.0
        for root_index, move in enumerate(roots):
            for wi, (world_id, opponent) in enumerate(worlds[:8]):
                t0 = time.perf_counter()
                value, complete = trial_value(view, move, opponent, f"{world_id}|root|{root_index}", False)
                elapsed = time.perf_counter() - t0
                if not complete:
                    raise RuntimeError("M1144 discovery rollout incomplete")
                discovery_values[root_index][wi] = value
                if wi < 4:
                    control_wall += elapsed
                candidate_wall += elapsed
        control_means = [sum(values[:4]) / 4 for values in discovery_values]
        candidate_means = [sum(values) / 8 for values in discovery_values]
        control_index = max(range(6), key=lambda i: (control_means[i], -i))
        candidate_index = max(range(6), key=lambda i: (candidate_means[i], -i))
        heldout = []
        for world_index, (world_id, opponent) in enumerate(worlds[8:], start=8):
            control_value, control_complete = trial_value(view, roots[control_index], opponent,
                                                          f"{world_id}|heldout", False)
            candidate_value, candidate_complete = trial_value(view, roots[candidate_index], opponent,
                                                              f"{world_id}|heldout", False)
            if not control_complete or not candidate_complete:
                raise RuntimeError("M1144 heldout rollout incomplete")
            heldout.append({"world": world_index, "control_utility": control_value,
                            "candidate_utility": candidate_value, "delta": candidate_value - control_value})
        heldout_mean = sum(x["delta"] for x in heldout) / len(heldout)
        result = {"phase": fixture["phase"], "cluster": fixture["cluster"],
                  "view_action_sha256": fixture["view_action_sha256"],
                  "control_root_index": control_index, "candidate_root_index": candidate_index,
                  "action_changed": control_index != candidate_index,
                  "control_root_id": fixture["root_ids"][control_index],
                  "candidate_root_id": fixture["root_ids"][candidate_index],
                  "control_discovery_means": control_means, "candidate_discovery_means": candidate_means,
                  "heldout_mean_delta": heldout_mean, "heldout_worlds": heldout,
                  "control_selector_wall_seconds": control_wall,
                  "candidate_selector_wall_seconds": candidate_wall,
                  "public_inventory_conserved": True}
        results.append(result)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(result, separators=(",", ":")) + "\n")
            stream.flush()
        print(f"view={view_index+1}/12 phase={fixture['phase']} cluster={fixture['cluster']} "
              f"changed={result['action_changed']} delta={heldout_mean:.2f}", flush=True)

    import numpy as np
    matrix = np.asarray([[w["delta"] for w in r["heldout_worlds"]] for r in results], dtype=float)
    rng = np.random.default_rng(1144)
    bootstrap = np.empty(10000)
    for bi in range(len(bootstrap)):
        sampled_views = rng.integers(0, 12, 12)
        bootstrap[bi] = np.mean([np.mean(matrix[i, rng.integers(0, 32, 32)]) for i in sampled_views])
    low, high = float(np.quantile(bootstrap, .025)), float(np.quantile(bootstrap, .975))
    phase_means = {p: float(np.mean([r["heldout_mean_delta"] for r in results if r["phase"] == p]))
                   for p in SELECTION_PHASES}
    changed = sum(r["action_changed"] for r in results)
    ratios = [r["candidate_selector_wall_seconds"] / r["control_selector_wall_seconds"] for r in results]
    p90 = sorted(ratios)[min(11, int(.90 * len(ratios)))]
    gates = {"changed_at_least_3": changed >= 3, "mean_gain_at_least_2": float(matrix.mean()) >= 2,
             "ci_lower_above_zero": low > 0,
             "changed_each_phase": all(any(r["phase"] == p and r["action_changed"] for r in results) for p in SELECTION_PHASES),
             "no_phase_below_minus_2": all(v >= -2 for v in phase_means.values()),
             "p90_work_ratio_at_most_2_25": p90 <= 2.25, "all_inventory_checks_passed": True}
    gates["advance"] = all(gates.values())
    report = {"experiment": "M1144", "status": "COMPLETE_PROXY_SCREEN", "runtime_seconds": time.perf_counter() - started,
              "arm_trials_per_root": {"control": 4, "candidate": 8}, "fixtures": manifest["fixtures"],
              "views": results, "heldout_mean_delta": float(matrix.mean()),
              "hierarchical_bootstrap_95_ci": [low, high], "phase_mean_deltas": phase_means,
              "changed_actions": changed, "p90_selector_work_ratio": p90, "gates": gates,
              "klv2_sha256": manifest["klv2_sha256"],
              "limitations": ["legacy shallow depth-2 utility is a proxy, not win rate",
                              "historical development views; hidden racks sampled from actor-visible unseen pool",
                              "a pass supports only opt-in serious-opponent evaluation, never champion promotion"]}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("runtime_seconds", "heldout_mean_delta",
              "hierarchical_bootstrap_95_ci", "phase_mean_deltas", "changed_actions",
              "p90_selector_work_ratio", "gates")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
