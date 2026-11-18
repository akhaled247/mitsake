"""Collect public-root, per-action full-trial costs for preregistered M701."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-701_per_action_cost_data.json"
SEEDS = list(range(7010301, 7010321))


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda index: (values[index], index))
    result = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        rank = (start + 1 + end) / 2.0
        for pos in range(start, end):
            result[order[pos]] = rank
        start = end
    return result


def spearman(left: list[float], right: list[float]) -> float:
    a, b = ranks(left), ranks(right)
    ma, mb = statistics.mean(a), statistics.mean(b)
    numerator = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    denominator = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return numerator / denominator if denominator else 0.0


def expected_candidate_root_ids(pool) -> list[str]:
    """Encode Python placements in the same stable form as native telemetry."""
    return [
        "[" + ", ".join(
            f"({row}, {col}, {letter}, {str(blank).lower()})"
            for row, col, letter, blank in sorted(
                (p.row, p.col, ord(p.letter.upper()) - ord("A"), p.is_blank)
                for p in move.placements
            )
        ) + "]"
        for move in pool
    ]


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M701 cost artifact: {OUT}")
    sys.path.insert(0, str(ENGINE))
    from scrabble_engine.agents import RandomAgent, SearchAgent, _rank_search_candidates
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie
    from scrabble_engine.search_sampling import mix_seed

    lexicon_path = Path(default_lexicon_path()).resolve()
    lexicon = get_cached_lexicon(lexicon_path)
    _ensure_trie(lexicon)
    rows = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        rng0 = RandomAgent(seed=mix_seed(seed, 0x7010))
        rng1 = RandomAgent(seed=mix_seed(seed, 0x7011))
        for ply in range(8):
            view = game.public_view()
            game.apply((rng0 if game.turn == 0 else rng1).choose(view))
            if game.over:
                break
        view = game.public_view()
        plays = generate_plays(view.board, view.rack, lexicon)
        if len(plays) < 8:
            rows.append({"seed": seed, "status": "INELIGIBLE_FEWER_THAN_8_LEGAL_PLAYS",
                         "legal_play_count": len(plays)})
            continue
        python_pool = _rank_search_candidates(
            plays, view, candidates=8, candidate_pool="equity4_score4_fill8"
        )
        agent = SearchAgent(
            seed=mix_seed(seed, 0x7012), candidates=8, trials=8,
            exact_endgame=True, rollout_depth=2, rollout_depth_ms_cap=6000.0,
            candidate_pool="equity4_score4_fill8", reply_eval="max_score",
            pair_trial_samples=True,
        )
        chosen = agent.choose(view)
        stats = agent.last_stats
        assert stats is not None
        costs = stats.depth2_candidate_trial_elapsed_ms
        ids = stats.depth2_candidate_root_ids
        legal_ids = {move.placement_key() for move in plays}
        expected_root_ids = expected_candidate_root_ids(python_pool)
        integrity = (
            chosen.placement_key() in legal_ids
            and len(costs) == 8
            and [len(values) for values in costs] == [8] * 8
            and len(ids) == 8
            and ids == expected_root_ids
            and stats.depth2_trials_full == 64
            and stats.depth2_trials_fallback_depth1 == 0
            and not stats.depth2_cap_hit
        )
        rows.append({
            "seed": seed, "status": "COMPLETE" if integrity else "INCOMPLETE_OR_INTEGRITY_FAILURE",
            "ply": 8, "legal_play_count": len(plays), "candidate_root_ids": ids,
            "candidate_trial_elapsed_ms": costs,
            "full_trials": stats.depth2_trials_full,
            "fallback_trials": stats.depth2_trials_fallback_depth1,
            "cap_hit": stats.depth2_cap_hit,
            "decision_wall_ms": stats.full_decision_wall_ms,
            "chosen_action_legal": chosen.placement_key() in legal_ids,
            "rust_python_candidate_order_parity": ids == expected_root_ids,
        })

    complete = [row for row in rows if row["status"] == "COMPLETE"]
    correlations = []
    max_median_ratios = []
    for row in complete:
        costs = row["candidate_trial_elapsed_ms"]
        first = [statistics.mean(action[:4]) for action in costs]
        second = [statistics.mean(action[4:]) for action in costs]
        correlations.append(spearman(first, second))
        all_means = [statistics.mean(action) for action in costs]
        max_median_ratios.append(max(all_means) / statistics.median(all_means))
        row["half_cost_rank_spearman"] = correlations[-1]
        row["max_to_median_action_cost"] = max_median_ratios[-1]

    bootstrap_rng = random.Random(7010701)
    bootstrap_medians = []
    if correlations:
        for _ in range(10000):
            sample = [correlations[bootstrap_rng.randrange(len(correlations))]
                      for _ in correlations]
            bootstrap_medians.append(statistics.median(sample))
    bootstrap_medians.sort()
    ci95 = None if not bootstrap_medians else [
        bootstrap_medians[int(0.025 * (len(bootstrap_medians) - 1))],
        bootstrap_medians[int(0.975 * (len(bootstrap_medians) - 1))],
    ]
    payload = {
        "experiment": "M701", "status": "COLLECTED",
        "seed_range": [SEEDS[0], SEEDS[-1]], "seeds": SEEDS,
        "seed_usage": "each local game seed used once; one public root/game",
        "public_root_ply": 8,
        "private_opponent_racks_or_labels_serialized": False,
        "candidate_pool": "equity4_score4_fill8", "candidates": 8, "trials_per_candidate": 8,
        "paired_rack_worlds": True, "per_root_cap_ms": 6000,
        "complete_roots": len(complete), "attempted_roots": len(rows),
        "minimum_complete_roots": 15,
        "median_half_cost_rank_spearman": None if not correlations else statistics.median(correlations),
        "mean_half_cost_rank_spearman": None if not correlations else statistics.mean(correlations),
        "root_bootstrap_median_spearman_ci95": ci95,
        "median_action_max_to_median_cost_ratio": None if not max_median_ratios else statistics.median(max_median_ratios),
        "rows": rows,
        "lexicon_path": str(lexicon_path),
        "lexicon_sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
        "interpretation": "Diagnostic cost-predictability data only; no strength inference.",
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
