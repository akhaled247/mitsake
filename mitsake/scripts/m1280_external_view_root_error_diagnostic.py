from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as codec
from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value
from scrabble_engine.agents import diagnostic_shared_trial_racks

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_panel_raw_turns.jsonl"
PREREG = EXP / "M1280_external_view_root_error_diagnostic_preregistration.md"
OUTPUT = EXP / "M1280_external_view_root_error_diagnostic.json"
SEED = 128008041
REPLICATES = 16
WORLDS = 32
BOOTSTRAPS = 20_000
WORKERS = 4


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def root_key(move) -> str:
    return json.dumps([move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)], separators=(",", ":"))


def select_rows() -> tuple[list[dict], list[int]]:
    records = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    phase_rows = {"early": {}, "middle": {}, "late": {}}
    for row in records:
        if row.get("agent_id") != "search" or row.get("event_type") != "completed_decision" or row.get("move_kind") != "play":
            continue
        bag = int(row["bag_count_before"])
        phase = "early" if bag >= 45 else "middle" if 20 <= bag <= 44 else "late" if 7 <= bag <= 19 else None
        if phase:
            phase_rows[phase].setdefault(int(row["seed"]), []).append(row)
    eligible_clusters = {seed for table in phase_rows.values() for seed in table}
    ordered = sorted(eligible_clusters, key=lambda seed: hashlib.sha256(f"M1280:cluster:{seed}".encode()).digest())
    chosen, used = [], set()
    for phase in ("early", "middle", "late"):
        available = [seed for seed in ordered if seed not in used and seed in phase_rows[phase]]
        if len(available) < 4:
            raise RuntimeError(f"M1280 lacks four unused {phase} clusters")
        target = {"early": 65, "middle": 32, "late": 13}[phase]
        for seed in available[:4]:
            used.add(seed)
            chosen.append(min(phase_rows[phase][seed], key=lambda row: (
                abs(int(row["bag_count_before"]) - target), int(row["game_index"]), int(row["turn_index"]))))
    return chosen, sorted(used)


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    sorted_values = sorted(values)
    draws = sorted(statistics.fmean(sorted_values[rng.randrange(len(sorted_values))] for _ in sorted_values)
                   for _ in range(BOOTSTRAPS))
    return [draws[int(.025 * (BOOTSTRAPS - 1))], draws[int(.975 * (BOOTSTRAPS - 1))]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file():
        raise SystemExit("M1280 preregistration is missing")
    if not SOURCE.is_file():
        raise SystemExit("valid M1272 raw turn telemetry is missing")
    if OUTPUT.exists() and not (args.plan_only or args.smoke):
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    chosen, clusters = select_rows()
    if len(chosen) != 12 or len(clusters) != 12:
        raise RuntimeError("M1280 selection is not 12 cluster-disjoint positions")
    if args.plan_only:
        print(json.dumps({"status": "M1280_PLAN_ONLY", "clusters": clusters,
                          "phases": ["early"] * 4 + ["middle"] * 4 + ["late"] * 4,
                          "bag_counts": [int(row["bag_count_before"]) for row in chosen],
                          "source_sha256": sha(SOURCE)}, indent=2))
        return 0

    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(WORKERS)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    work_rows = chosen[:1] if args.smoke else chosen
    rep_count = 1 if args.smoke else REPLICATES
    world_count = 2 if args.smoke else WORLDS
    run_namespace = SEED ^ (0x7F000000 if args.smoke else 0)
    for position_index, raw_row in enumerate(work_rows):
        view = codec.parse_view(raw_row["public_view_before"], lexicon)
        legal = generate_plays(view.board, view.rack, lexicon)
        equity_roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
        score_roots = sorted(legal, key=lambda move: (move.score, equity(view.board, view.rack, move, lexicon_name=view.lexicon.name), tie_key(move)), reverse=True)[:6]
        all_roots, seen = [], set()
        for move in [*equity_roots, *score_roots]:
            key = root_key(move)
            if key not in seen:
                seen.add(key)
                all_roots.append(move)
        if len(equity_roots) != 6 or not 6 <= len(all_roots) <= 12:
            raise RuntimeError("M1280 root support contract failed")
        by_notation = {notation(view.board, move): move for move in legal}
        played = by_notation.get(str(raw_row["move_notation"]))
        played_key = root_key(played) if played is not None else None
        eq_ids = [root_key(move) for move in equity_roots]
        score_ids = [root_key(move) for move in score_roots]
        union_ids = [root_key(move) for move in all_roots]

        choice_counts: dict[str, int] = {}
        elapsed = []
        chosen_ids = []
        for rep in range(rep_count):
            agent = SearchAgent(
                seed=run_namespace ^ (int(raw_row["seed"]) << 9) ^ rep,
                candidates=6, trials=4, rollout_depth=1,
                exact_endgame=True, exact_endgame_tile_threshold=6,
                total_decision_deadline_ms=2000.0,
                search_decision_deadline_reserve_ms=20.0,
                candidate_pool="equity", reject_score_sacrifice_override=False,
                pair_trial_samples=False, decision_trace=False,
            )
            started = time.perf_counter()
            move = agent.choose(view)
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            key = root_key(move)
            chosen_ids.append(key)
            choice_counts[key] = choice_counts.get(key, 0) + 1
            elapsed.append(elapsed_ms)
            if elapsed_ms > 2050.0:
                raise RuntimeError(f"M1280 repeated search exceeded registered 2050ms tolerance: {elapsed_ms:.3f}")

        world_seed = (run_namespace << 32) | (int(raw_row["seed"]) << 16) | (int(raw_row["bag_count_before"]) << 8)
        worlds = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, world_count, world_seed)
        matrix = []
        for move in all_roots:
            values = [float(native_diagnostic_depth2_trial_value(
                view, move, rack,
                seed=world_seed ^ 0x5A5A0000 ^ world,
                transition="legacy",
            )) for world, rack in enumerate(worlds)]
            matrix.append(values)
        means = [statistics.mean(values) for values in matrix]
        eq_indices = list(range(6))
        score_indices = [union_ids.index(key) for key in score_ids]
        played_index = union_ids.index(played_key) if played_key in union_ids else None
        equity_best = max(eq_indices, key=lambda i: (means[i], -i))
        union_best = max(range(len(all_roots)), key=lambda i: (means[i], -i))
        equity_static_top = 0
        score_top = union_ids.index(score_ids[0])
        modal_id, modal_count = max(choice_counts.items(), key=lambda kv: (kv[1], kv[0]))
        rows.append({
            "phase": "early" if int(raw_row["bag_count_before"]) >= 45 else "middle" if int(raw_row["bag_count_before"]) >= 20 else "late",
            "cluster": int(raw_row["seed"]), "game_index": int(raw_row["game_index"]),
            "turn_index": int(raw_row["turn_index"]), "bag_count": int(raw_row["bag_count_before"]),
            "played_action": str(raw_row["move_notation"]), "played_legal": played is not None,
            "played_in_equity6": played_key in eq_ids, "played_in_union": played_key in union_ids,
            "equity_root_ids": eq_ids, "score_root_ids": score_ids, "union_root_ids": union_ids,
            "reference_values_by_root_world": matrix, "reference_means_by_root": means,
            "reference_best_union_index": union_best, "reference_best_equity6_index": equity_best,
            "reference_candidate_omission_delta": means[union_best] - means[equity_best],
            "reference_regret_equity_static_top": means[union_best] - means[equity_static_top],
            "reference_regret_score_top": means[union_best] - means[score_top],
            "played_index_in_union": played_index,
            "played_reference_value_vs_equity6_best": (means[played_index] - means[equity_best]) if played_index is not None else None,
            "repeated_choice_counts": choice_counts, "modal_root_id": modal_id,
            "modal_share": modal_count / rep_count,
            "actual_choice_in_repeated_support": played_key in choice_counts,
            "mean_search_elapsed_ms": statistics.mean(elapsed),
            "p95_search_elapsed_ms": sorted(elapsed)[int(.95 * (len(elapsed) - 1))],
            "max_search_elapsed_ms": max(elapsed),
        })
        print(f"phase={rows[-1]['phase']} cluster={rows[-1]['cluster']} bag={rows[-1]['bag_count']} "
              f"modal={rows[-1]['modal_share']:.3f} omission={rows[-1]['reference_candidate_omission_delta']:.3f}", flush=True)

    def avg(field: str) -> float:
        return statistics.mean(float(row[field]) for row in rows)
    result = {
        "experiment": "M1280", "status": "EXCLUDED_MECHANISM_SMOKE" if args.smoke else "OUTCOME_BLIND_DIAGNOSTIC_COMPLETE",
        "source_sha256": sha(SOURCE), "selected_clusters": [rows[0]["cluster"]] if args.smoke else clusters,
        "repetitions_per_view": rep_count, "reference_worlds_per_root": world_count,
        "root_support": "equity top6 union immediate-score top6",
        "metrics": {
            "mean_modal_share": avg("modal_share"),
            "mean_reference_candidate_omission_delta": avg("reference_candidate_omission_delta"),
            "mean_reference_candidate_omission_delta_cluster_bootstrap_95_ci": bootstrap(
                [row["reference_candidate_omission_delta"] for row in rows], SEED ^ 0x101),
            "views_reference_best_outside_equity6": sum(row["reference_best_union_index"] >= 6 for row in rows),
            "views_played_action_outside_equity6": sum(not row["played_in_equity6"] for row in rows),
            "views_played_action_outside_union": sum(not row["played_in_union"] for row in rows),
            "mean_reference_regret_equity_static_top": avg("reference_regret_equity_static_top"),
            "mean_reference_regret_equity_static_top_cluster_bootstrap_95_ci": bootstrap(
                [row["reference_regret_equity_static_top"] for row in rows], SEED ^ 0x102),
            "mean_reference_regret_score_top": avg("reference_regret_score_top"),
            "mean_reference_regret_score_top_cluster_bootstrap_95_ci": bootstrap(
                [row["reference_regret_score_top"] for row in rows], SEED ^ 0x103),
            "mean_played_vs_equity6_best_reference_value": statistics.mean(
                row["played_reference_value_vs_equity6_best"] for row in rows if row["played_reference_value_vs_equity6_best"] is not None),
            "mean_search_elapsed_ms": avg("mean_search_elapsed_ms"),
            "max_search_elapsed_ms": max(row["max_search_elapsed_ms"] for row in rows),
            "over_2050ms_calls": sum(row["max_search_elapsed_ms"] > 2050 for row in rows),
        },
        "limitations": ["M1272 terminal outcomes were not read or used.",
                        "Depth2 legacy reference is policy-dependent and not evidence of win improvement.",
                        "Score/equity union does not cover every legal move.",
                        "Twelve views support diagnosis only; no strength claim."],
        "rows": rows,
    }
    if args.smoke:
        print(json.dumps({"status": result["status"], "cluster": rows[0]["cluster"],
                          "legal_played_action": rows[0]["played_legal"],
                          "support_width": len(rows[0]["union_root_ids"]),
                          "reference_values": len(rows[0]["reference_means_by_root"]),
                          "modal_share": rows[0]["modal_share"]}, indent=2), flush=True)
        return 0
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": result["metrics"]}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
