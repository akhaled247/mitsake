"""Development screen for native depth-two search under a fair decision cap."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as codec
import m1254_dev_root_error_decomposition as prior
from scrabble_engine.agents import SearchAgent, _rank_search_candidates, diagnostic_shared_trial_racks
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1275_depth2_clocked_development.json"
REPLICATES = 8
WORLDS = 64
SEED = 127505041
DECISION_MS = 2000.0
SEARCH_CAP_MS = 1800.0
RESERVE_MS = 100.0
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def key(move) -> str:
    return json.dumps([move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)], separators=(",", ":"))


def select_positions():
    prior_selected, _ = prior.trace_positions()
    excluded_clusters = {p["cluster"] for values in prior_selected.values() for p in values}
    m1273 = json.loads((EXP / "M1273_native_root_error_decomposition.json").read_text(encoding="utf-8-sig"))
    excluded_clusters.update(r["cluster"] for r in m1273["rows"])
    m1274 = json.loads((EXP / "M1274_candidate_pool_confirmation.json").read_text(encoding="utf-8-sig"))
    excluded_clusters.update(r["cluster"] for r in m1274["rows"])
    eligible = {"early": {}, "middle": {}, "late": {}}
    hashes = {}
    for cluster in range(1, 41):
        if cluster in excluded_clusters:
            continue
        summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8-sig"))
        phase_rows = {"early": [], "middle": [], "late": []}
        trace_for_phase = {}
        for game_index, game in enumerate(summary["games"]):
            trace_path = (EXP / game["trace"]).resolve()
            pending = None
            with trace_path.open(encoding="utf-8") as f:
                for line in f:
                    event = json.loads(line)
                    if event.get("engine") == "Mitsake" and event.get("event") == "decision_start":
                        pending = event.get("view")
                    elif event.get("engine") == "Mitsake" and event.get("event") == "decision_complete" and pending:
                        bag = int(pending["bag_count"])
                        phase = "early" if bag >= 45 else "middle" if 20 <= bag <= 44 else "late" if 7 <= bag <= 19 else None
                        if phase and event.get("action", {}).get("kind") == "play":
                            phase_rows[phase].append({"cluster": cluster, "game_index": game_index,
                                                      "bag_count": bag, "view": pending,
                                                      "trace_path": trace_path})
                            trace_for_phase[phase] = trace_path
                        pending = None
        for phase in phase_rows:
            if phase_rows[phase]:
                phase_rows[phase].sort(key=lambda x: (x["game_index"], -x["bag_count"]))
                eligible[phase][cluster] = phase_rows[phase]
                hashes[str(trace_for_phase[phase].relative_to(ROOT))] = sha(trace_for_phase[phase])
    chosen = []
    used = set()
    for phase in ("early", "middle", "late"):
        clusters = [c for c in sorted(eligible[phase]) if c not in used]
        if len(clusters) < 4:
            raise RuntimeError(f"insufficient unused clusters for {phase}: {clusters}")
        indices = [round((len(clusters) - 1) * q) for q in (0.12, 0.38, 0.62, 0.88)]
        for cluster in (clusters[i] for i in indices):
            if cluster in used:
                raise RuntimeError("phase sampling reused a cluster")
            rows = eligible[phase][cluster]
            target = {"early": 65, "middle": 32, "late": 13}[phase]
            chosen.append(min(rows, key=lambda x: (abs(x["bag_count"] - target), x["game_index"])))
            used.add(cluster)
    return chosen, hashes, sorted(excluded_clusters)


def run_position(position, lexicon):
    view = codec.parse_view(position["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity_score_union")
    root_ids = [key(move) for move in roots]
    pair_choices, pair_times, pair_stats = [], [], []
    for rep in range(REPLICATES):
        stream_seed = SEED ^ 0x20000000 ^ (position["cluster"] << 13) ^ (position["bag_count"] << 5) ^ rep
        choices_by_depth, times_by_depth, stats_by_depth = {}, {}, {}
        order = (1, 2) if rep % 2 == 0 else (2, 1)
        for depth in order:
            agent = SearchAgent(
                seed=stream_seed, candidates=6, trials=4, rollout_depth=depth,
                rollout_depth_ms_cap=SEARCH_CAP_MS, exact_endgame=True,
                exact_endgame_tile_threshold=6, candidate_pool="equity",
                pair_trial_samples=True, reject_score_sacrifice_override=True,
                total_decision_deadline_ms=DECISION_MS,
                search_decision_deadline_reserve_ms=RESERVE_MS,
                decision_trace=False,
            )
            if not agent._rust_rollout_eligible():
                raise RuntimeError(f"depth{depth} native path unavailable")
            started = time.perf_counter()
            move = agent.choose(view)
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            if elapsed_ms > DECISION_MS + 50.0:
                raise RuntimeError(f"decision wall limit exceeded: {elapsed_ms:.3f} ms")
            if move.kind != "play" or key(move) not in root_ids:
                raise RuntimeError("search returned illegal or unsupported root")
            if agent.last_stats is None:
                raise RuntimeError("missing SearchStats")
            st = agent.last_stats
            choices_by_depth[depth] = root_ids.index(key(move))
            times_by_depth[depth] = elapsed_ms
            stats_by_depth[depth] = {
                "depth": depth,
                "rollout_depth_used": st.rollout_depth_used,
                "simulations": st.simulations,
                "depth2_trials_full": st.depth2_trials_full,
                "depth2_trials_fallback_depth1": st.depth2_trials_fallback_depth1,
                "depth2_cap_hit": st.depth2_cap_hit,
                "decision_deadline_overrun_ms": st.decision_deadline_overrun_ms,
                "completed_trials": st.completed_trials,
            }
        pair_choices.append([choices_by_depth[1], choices_by_depth[2]])
        pair_times.append([times_by_depth[1], times_by_depth[2]])
        pair_stats.append([stats_by_depth[1], stats_by_depth[2]])

    worlds = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, WORLDS,
        SEED ^ 0x40000000 ^ (position["cluster"] << 19) ^ (position["bag_count"] << 7),
    )
    values = [[
        float(native_diagnostic_depth2_trial_value(
            view, move, rack,
            seed=SEED ^ 0x40000000 ^ (position["cluster"] << 21) ^ (position["bag_count"] << 9) ^ world,
            transition="legacy",
        )) for world, rack in enumerate(worlds)
    ] for move in roots]
    holdout = [statistics.mean(v[32:]) for v in values]
    deltas = [holdout[p[1]] - holdout[p[0]] for p in pair_choices]
    return {
        "phase": "early" if position["bag_count"] >= 45 else "middle" if position["bag_count"] >= 20 else "late",
        "cluster": position["cluster"], "game_index": position["game_index"], "bag_count": position["bag_count"],
        "candidate_root_ids": root_ids, "paired_choice_indices_depth1_depth2": pair_choices,
        "paired_depth2_minus_depth1_holdout_values": deltas,
        "mean_depth2_minus_depth1_holdout_value": statistics.mean(deltas),
        "mean_elapsed_ms_depth1_depth2": [statistics.mean(t[i] for t in pair_times) for i in (0, 1)],
        "search_stats": pair_stats, "reference_holdout_means": holdout,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    _ensure_trie(lexicon)
    positions, trace_hashes, excluded_clusters = select_positions()
    if len({p["cluster"] for p in positions}) != 12:
        raise RuntimeError("selected development positions are not cluster-disjoint")
    warm_view = codec.parse_view(positions[0]["view"], lexicon)
    for depth in (1, 2):
        warm = SearchAgent(
            seed=SEED ^ 0x1275, candidates=6, trials=4, rollout_depth=depth,
            rollout_depth_ms_cap=SEARCH_CAP_MS, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity",
            pair_trial_samples=True, reject_score_sacrifice_override=True,
            total_decision_deadline_ms=DECISION_MS,
            search_decision_deadline_reserve_ms=RESERVE_MS,
        )
        warm.choose(warm_view)
    rows = []
    for position in positions:
        row = run_position(position, lexicon)
        rows.append(row)
        print(f"{row['phase']} cluster={row['cluster']} bag={row['bag_count']} "
              f"delta={row['mean_depth2_minus_depth1_holdout_value']:.3f} "
              f"elapsed={row['mean_elapsed_ms_depth1_depth2']}", flush=True)
    cluster_deltas = [r["mean_depth2_minus_depth1_holdout_value"] for r in rows]
    rng = random.Random(SEED + 1)
    boot = sorted(statistics.mean(cluster_deltas[rng.randrange(len(rows))] for _ in rows) for _ in range(BOOTSTRAPS))
    all_stats = [s for r in rows for pair in r["search_stats"] for s in pair]
    max_wall = max(r["mean_elapsed_ms_depth1_depth2"][i] for r in rows for i in (0, 1))
    result = {
        "experiment": "M1275", "stage": "clocked_depth2_development_screen",
        "strength_inference_permitted": False, "protocol_outcomes_read": False,
        "decision_deadline_ms": DECISION_MS, "depth2_search_cap_ms": SEARCH_CAP_MS,
        "reserve_ms": RESERVE_MS, "positions": len(rows), "replicates_per_view": REPLICATES,
        "reference_worlds_per_root": WORLDS, "reference_split": "32 discovery / 32 holdout",
        "seed": SEED, "excluded_clusters": excluded_clusters,
        "selected_clusters": [r["cluster"] for r in rows],
        "lexicon_sha256": sha(lexicon_path), "trace_sha256": trace_hashes,
        "metrics": {
            "mean_depth2_minus_depth1_holdout_value": statistics.mean(cluster_deltas),
            "cluster_bootstrap_ci95": [boot[int(.025 * (BOOTSTRAPS - 1))], boot[int(.975 * (BOOTSTRAPS - 1))]],
            "decision_calls_over_2050ms": sum(s["decision_deadline_overrun_ms"] > 50 for s in all_stats),
            "depth2_cap_hit_rate": sum(s["depth2_cap_hit"] for r in rows for pair in r["search_stats"] for s in pair[1::2]) / (len(rows) * REPLICATES),
            "mean_elapsed_ms_depth1": statistics.mean(r["mean_elapsed_ms_depth1_depth2"][0] for r in rows),
            "mean_elapsed_ms_depth2": statistics.mean(r["mean_elapsed_ms_depth1_depth2"][1] for r in rows),
            "depth2_mean_fallback_trials": statistics.mean(s["depth2_trials_fallback_depth1"] for r in rows for pair in r["search_stats"] for s in pair[1::2]),
        },
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": result["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
