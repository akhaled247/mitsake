"""Outcome-blind activation screen for M1316 constrained rollout selection."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import time
from pathlib import Path

from scrabble_engine.agents import SearchAgent
from scrabble_engine.agents import diagnostic_shared_trial_racks, evaluate_candidates_on_racks
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import notation
from scrabble_engine.native_bridge import native_rank_search_candidates


REPO = Path(__file__).resolve().parents[2]
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE_ARMS = {
    arm: EXP / f"M1315_panel_{arm}_turns.jsonl" for arm in ("rollout", "static")
}
OUTPUT = EXP / "M1316_activation_value_diagnostic.json"


def canonical_view(data: dict) -> tuple[str, str]:
    packed = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(packed.encode()).hexdigest(), packed


def collect_search_views(path: Path) -> tuple[dict[str, dict], dict[str, int]]:
    views = {}
    clusters = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row.get("agent_id") != "search":
                continue
            data = row["public_view_before"]
            digest, _ = canonical_view(data)
            views[digest] = data
            clusters[digest] = int(row["seed"])
    return views, clusters


def make_agent(seed: int, constrained: bool) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        constrained_score_guard_choice=constrained,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-experiments", type=Path, default=EXP)
    source_exp = parser.parse_args().source_experiments
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    loaded = {
        arm: collect_search_views(source_exp / path.name)
        for arm, path in SOURCE_ARMS.items()
    }
    arm_views = {arm: value[0] for arm, value in loaded.items()}
    arm_clusters = {arm: value[1] for arm, value in loaded.items()}
    shared = sorted(set(arm_views["rollout"]) & set(arm_views["static"]))
    if len(shared) != 217:
        raise SystemExit(f"expected 217 audited shared public states, found {len(shared)}")

    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    excluded_exact_endgame = 0
    started = time.perf_counter()
    for digest in shared:
        data = arm_views["rollout"][digest]
        view: PublicView = deserialize_view(data, lexicon)
        if view.bag_count <= 6:
            excluded_exact_endgame += 1
            continue
        seed = int.from_bytes(bytes.fromhex(digest[:16]), "big")
        baseline = make_agent(seed, False)
        candidate = make_agent(seed, True)
        baseline_started = time.perf_counter()
        base_move = baseline.choose(view)
        baseline_ms = (time.perf_counter() - baseline_started) * 1000.0
        candidate_started = time.perf_counter()
        candidate_move = candidate.choose(view)
        candidate_ms = (time.perf_counter() - candidate_started) * 1000.0
        equity = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        if len(equity) != 6:
            raise RuntimeError(f"M1315 state {digest} produced {len(equity)} roots, expected 6")
        static_score = int(equity[0].score)
        if candidate_move.score < static_score:
            raise RuntimeError(
                f"score floor failed on {digest}: static={static_score}, "
                f"baseline={base_move.score}, candidate={candidate_move.score}, "
                f"baseline={notation(view.board, base_move)}, "
                f"candidate={notation(view.board, candidate_move)}"
            )
        changed = base_move.placement_key() != candidate_move.placement_key()
        heldout_delta = 0.0
        if changed:
            heldout_seed = seed ^ 0x4D313631
            heldout_racks = diagnostic_shared_trial_racks(
                view.unseen, view.opponent_rack_size, 256, heldout_seed
            )
            base_value, candidate_value = evaluate_candidates_on_racks(
                view, [base_move, candidate_move], heldout_racks
            )
            heldout_delta = candidate_value - base_value
        rows.append({
            "public_view_sha256": digest,
            "cluster_seed": arm_clusters["rollout"][digest],
            "static_score_floor": static_score,
            "baseline_score": int(base_move.score),
            "candidate_score": int(candidate_move.score),
            "baseline_action": notation(view.board, base_move),
            "candidate_action": notation(view.board, candidate_move),
            "changed": changed,
            "heldout_value_delta_candidate_minus_baseline": heldout_delta,
            "heldout_racks": 256 if changed else 0,
            "baseline_ms": baseline_ms,
            "candidate_ms": candidate_ms,
        })

    changed = [row for row in rows if row["changed"]]
    by_cluster: dict[int, list[float]] = {}
    for row in rows:
        by_cluster.setdefault(row["cluster_seed"], []).append(
            row["heldout_value_delta_candidate_minus_baseline"]
        )
    cluster_means = [statistics.fmean(values) for values in by_cluster.values()]
    rng = random.Random(13161001)
    bootstrap = sorted(
        statistics.fmean(cluster_means[rng.randrange(len(cluster_means))]
                         for _ in cluster_means)
        for _ in range(20_000)
    )
    heldout_changed = [row["heldout_value_delta_candidate_minus_baseline"] for row in changed]
    result = {
        "experiment": "M1316",
        "status": "development_activation_only_no_strength_inference",
        "source": "audited M1315 exact shared public states; only public_view_before enters the metric",
        "unique_shared_public_states": len(rows),
        "excluded_exact_endgame_states": excluded_exact_endgame,
        "changed_actions": len(changed),
        "activation_fraction": len(changed) / len(rows),
        "mean_baseline_call_ms": statistics.fmean(row["baseline_ms"] for row in rows),
        "mean_candidate_call_ms": statistics.fmean(row["candidate_ms"] for row in rows),
        "elapsed_seconds": time.perf_counter() - started,
        "all_candidate_scores_meet_static_floor": True,
        "heldout_rack_samples_per_changed_state": 256,
        "heldout_value_mean_delta_all_states": statistics.fmean(
            row["heldout_value_delta_candidate_minus_baseline"] for row in rows
        ),
        "heldout_value_mean_delta_changed_states": statistics.fmean(heldout_changed)
        if heldout_changed else 0.0,
        "heldout_value_cluster_bootstrap_ci95_all_states": [bootstrap[499], bootstrap[19499]],
        "heldout_value_clusters": len(cluster_means),
        "rows": rows,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
