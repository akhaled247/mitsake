"""Cluster-disjoint development confirmation for the broader root pool."""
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
OUTPUT = EXP / "M1274_candidate_pool_confirmation.json"
REPLICATES = 8
WORLDS = 64
SEED = 127404031
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def key(move) -> str:
    return json.dumps([move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)], separators=(",", ":"))


def selected_views():
    selected, _ = prior.trace_positions()
    excluded = {p["cluster"] for views in selected.values() for p in views}
    m1273 = json.loads((EXP / "M1273_native_root_error_decomposition.json").read_text(encoding="utf-8-sig"))
    excluded.update(r["cluster"] for r in m1273["rows"])
    by_cluster = {}
    hashes = {}
    for cluster in range(1, 41):
        if cluster in excluded:
            continue
        summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8-sig"))
        candidates = []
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
                        if 20 <= bag <= 44 and event.get("action", {}).get("kind") == "play":
                            candidates.append({"cluster": cluster, "game_index": game_index, "bag_count": bag,
                                               "view": pending, "trace_path": trace_path})
                        pending = None
        if candidates:
            candidates.sort(key=lambda x: (abs(x["bag_count"] - 32), x["game_index"], -x["bag_count"]))
            chosen = candidates[0]
            by_cluster[cluster] = chosen
            hashes[str(chosen["trace_path"].relative_to(ROOT))] = sha(chosen["trace_path"])
    clusters = sorted(by_cluster)
    if len(clusters) < 12:
        raise RuntimeError(f"need 12 cluster-disjoint views, found {len(clusters)}")
    chosen_clusters = [clusters[round((len(clusters) - 1) * ((i + 0.5) / 12))] for i in range(12)]
    if len(set(chosen_clusters)) != 12:
        raise RuntimeError("quantile selection did not produce unique clusters")
    return [by_cluster[c] for c in chosen_clusters], hashes


def run_position(position, lexicon):
    view = codec.parse_view(position["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    roots_by_arm = {
        pool: _rank_search_candidates(legal, view, candidates=6, candidate_pool=pool)
        for pool in ("equity", "equity_score_union")
    }
    union = roots_by_arm["equity_score_union"]
    union_ids = [key(move) for move in union]
    prod_ids = [key(move) for move in roots_by_arm["equity"]]
    if len(set(union_ids)) != len(union_ids) or len(prod_ids) != 6:
        raise RuntimeError("candidate pool reconstruction failed")
    choices, elapsed, work = [], [], []
    for rep in range(REPLICATES):
        pair, pair_times, pair_work = [], [], []
        stream_seed = SEED ^ (position["cluster"] << 13) ^ (position["bag_count"] << 5) ^ rep
        for pool in ("equity", "equity_score_union"):
            agent = SearchAgent(
                seed=stream_seed, candidates=6, trials=4, rollout_depth=1,
                exact_endgame=True, candidate_pool=pool, decision_trace=False,
                reject_score_sacrifice_override=True,
            )
            if not agent._rust_rollout_eligible():
                raise RuntimeError("native 6x4 production path unavailable")
            started = time.perf_counter()
            move = agent.choose(view)
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            expected_work = 4 * len(roots_by_arm[pool])
            if agent.last_stats is None or agent.last_stats.simulations != expected_work:
                raise RuntimeError(f"incomplete {pool} work: expected {expected_work}, got {None if agent.last_stats is None else agent.last_stats.simulations}")
            move_id = key(move)
            if move_id not in union_ids:
                raise RuntimeError("selected move is outside union root support")
            pair.append({"index": union_ids.index(move_id), "in_production_equity6": move_id in prod_ids})
            pair_times.append(elapsed_ms)
            pair_work.append(expected_work)
        choices.append(pair)
        elapsed.append(pair_times)
        work.append(pair_work)

    worlds = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, WORLDS,
        SEED ^ (position["cluster"] << 19) ^ (position["bag_count"] << 7),
    )
    root_values = [[
        float(native_diagnostic_depth2_trial_value(
            view, move, rack,
            seed=SEED ^ (position["cluster"] << 21) ^ (position["bag_count"] << 9) ^ world,
            transition="legacy",
        )) for world, rack in enumerate(worlds)
    ] for move in union]
    holdout = [statistics.mean(v[32:]) for v in root_values]
    diffs = [holdout[pair[1]["index"]] - holdout[pair[0]["index"]] for pair in choices]
    return {
        "cluster": position["cluster"], "game_index": position["game_index"], "bag_count": position["bag_count"],
        "legal_moves": len(legal), "equity_root_count": len(prod_ids), "union_root_count": len(union_ids),
        "choices_equity_union": choices, "paired_union_minus_equity_holdout_values": diffs,
        "mean_union_minus_equity_holdout_value": statistics.mean(diffs),
        "call_elapsed_ms_equity_union": [statistics.mean(t[i] for t in elapsed) for i in (0, 1)],
        "completed_work_per_call": work[0], "union_root_ids": union_ids,
        "reference_holdout_means": holdout,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    _ensure_trie(lexicon)
    views, trace_hashes = selected_views()
    rows = []
    for position in views:
        row = run_position(position, lexicon)
        rows.append(row)
        print(f"cluster={row['cluster']} bag={row['bag_count']} roots={row['equity_root_count']}/{row['union_root_count']} delta={row['mean_union_minus_equity_holdout_value']:.3f}", flush=True)
    cluster_deltas = [r["mean_union_minus_equity_holdout_value"] for r in rows]
    rng = random.Random(SEED + 1)
    draws = sorted(statistics.mean(cluster_deltas[rng.randrange(len(rows))] for _ in rows) for _ in range(BOOTSTRAPS))
    result = {
        "experiment": "M1274", "stage": "cluster_disjoint_candidate_pool_confirmation",
        "strength_inference_permitted": False, "protocol_outcomes_read": False,
        "positions": len(rows), "replicates_per_view": REPLICATES, "reference_worlds_per_root": WORLDS,
        "reference_split": "32 discovery / 32 holdout", "seed": SEED,
        "lexicon_sha256": sha(lexicon_path), "trace_sha256": trace_hashes,
        "excluded_clusters": sorted({r["cluster"] for r in prior.trace_positions()[0]["early"]} |
                                     {r["cluster"] for values in prior.trace_positions()[0].values() for r in values} |
                                     {r["cluster"] for r in json.loads((EXP / "M1273_native_root_error_decomposition.json").read_text(encoding="utf-8-sig"))["rows"]}),
        "selected_clusters": [r["cluster"] for r in rows],
        "metrics": {
            "mean_union_minus_equity_holdout_value": statistics.mean(cluster_deltas),
            "cluster_bootstrap_ci95": [draws[int(.025 * (BOOTSTRAPS - 1))], draws[int(.975 * (BOOTSTRAPS - 1))]],
            "union_selected_root_outside_equity6_rate": sum(not pair[1]["in_production_equity6"] for r in rows for pair in r["choices_equity_union"]) / (len(rows) * REPLICATES),
            "mean_union_to_equity_call_time_ratio": statistics.mean(r["call_elapsed_ms_equity_union"][1] / r["call_elapsed_ms_equity_union"][0] for r in rows),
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
