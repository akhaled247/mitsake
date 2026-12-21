from __future__ import annotations

import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as codec
import m1277_macondo_model_root_transfer as teacher
from scrabble_engine.agents import SearchStats, _rollout_trial_value, _rank_search_candidates, diagnostic_shared_trial_racks
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1278_multifidelity_gap_covariance.json"
PREREG = EXP / "M1278_multifidelity_gap_covariance_preregistration.md"
SEED = 127808041
WORLDS = 96
BOOTSTRAPS = 2000


def corr(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3:
        return None
    mx, my = statistics.mean(x), statistics.mean(y)
    dx, dy = [v - mx for v in x], [v - my for v in y]
    denom = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    return sum(a * b for a, b in zip(dx, dy, strict=True)) / denom if denom else None


def estimate_selection(d1: list[list[float]], d2: list[list[float]], ref: list[list[float]],
                       c1: float, c2: float, seed: int) -> dict[str, float]:
    budget = 24 * (c1 + c2)
    n2 = max(1, min(32, int(budget / c2)))
    n_pair = max(1, min(16, int(budget / (2.0 * (c1 + c2)))))
    n_extra = max(1, int(max(0.0, budget - n_pair * (c1 + c2)) / c1))
    n1_pure = max(1, min(256, int(budget / c1)))
    rng = random.Random(seed)
    regrets = {"depth1": [], "depth2": [], "multifidelity_beta1": []}
    best = max(range(len(ref)), key=lambda i: statistics.mean(ref[i]))
    truth = [statistics.mean(row) for row in ref]
    for _ in range(BOOTSTRAPS):
        s1 = [rng.randrange(len(d1[0])) for _ in range(n1_pure)]
        s2 = [rng.randrange(len(d2[0])) for _ in range(n2)]
        sp = [rng.randrange(len(d1[0])) for _ in range(n_pair)]
        extra = [rng.randrange(len(d1[0])) for _ in range(n_extra)]
        m1 = [statistics.mean([row[k] for k in s1]) for row in d1]
        m2 = [statistics.mean([row[k] for k in s2]) for row in d2]
        mf = []
        for a, b in zip(d1, d2, strict=True):
            paired_correction = statistics.mean(a[k] for k in extra) if extra else 0.0
            paired_correction -= statistics.mean(a[k] for k in sp)
            mf.append(statistics.mean(b[k] for k in sp) + paired_correction)
        for name, values in (("depth1", m1), ("depth2", m2), ("multifidelity_beta1", mf)):
            choice = max(range(len(values)), key=lambda i: (values[i], -i))
            regrets[name].append(truth[best] - truth[choice])
    return {name: statistics.mean(values) for name, values in regrets.items()} | {
        "budget_ms_per_root": budget,
        "pure_depth1_samples": n1_pure,
        "depth2_samples": n2,
        "paired_multifidelity_samples": n_pair,
        "extra_cheap_samples": n_extra,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    if not PREREG.is_file():
        raise SystemExit("M1278 preregistration is missing")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    selected, trace_hashes = teacher.select_positions()
    rows = []
    pair_d1, pair_d2, correction, d2_gaps = [], [], [], []
    costs1, costs2 = [], []
    for pos in selected:
        view = codec.parse_view(pos["view_raw"], lexicon)
        legal = generate_plays(view.board, view.rack, lexicon)
        roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
        if len(roots) != 6:
            raise RuntimeError("M1278 expected the frozen six-root pool")
        worlds = diagnostic_shared_trial_racks(
            dict(view.unseen), view.opponent_rack_size, WORLDS,
            SEED ^ (int(pos["cluster"]) << 20) ^ (int(pos["bag_count"]) << 7),
        )
        v1: list[list[float]] = [[] for _ in roots]
        v2: list[list[float]] = [[] for _ in roots]
        t1: list[list[float]] = [[] for _ in roots]
        t2: list[list[float]] = [[] for _ in roots]
        for wi, rack in enumerate(worlds):
            for ri, move in enumerate(roots):
                after = view.board.copy()
                for p in move.placements:
                    from scrabble_engine.tiles import Tile
                    after.place(p.row, p.col, Tile(p.letter, p.is_blank))
                started = time.perf_counter()
                cheap = _rollout_trial_value(view, move, after, rack, reply_eval="max_score", stats=SearchStats())
                t1[ri].append((time.perf_counter() - started) * 1000.0)
                started = time.perf_counter()
                deep = native_diagnostic_depth2_trial_value(
                    view, move, rack,
                    seed=SEED ^ 0x40000000 ^ (int(pos["cluster"]) << 21)
                    ^ (int(pos["bag_count"]) << 9) ^ wi,
                    transition="legacy",
                )
                t2[ri].append((time.perf_counter() - started) * 1000.0)
                v1[ri].append(float(cheap))
                v2[ri].append(float(deep))
        # Root-gap covariance over the calibration worlds, preserving world pairing.
        local_corr, local_var_ratio = [], []
        for i in range(len(roots)):
            for j in range(i + 1, len(roots)):
                g1 = [v1[i][k] - v1[j][k] for k in range(32)]
                g2 = [v2[i][k] - v2[j][k] for k in range(32)]
                c = corr(g1, g2)
                if c is not None:
                    local_corr.append(c)
                var2 = statistics.variance(g2)
                local_var_ratio.append(statistics.variance([a - b for a, b in zip(g2, g1, strict=True)]) / var2 if var2 else 0.0)
                pair_d1.extend(g1)
                pair_d2.extend(g2)
                correction.extend([b - a for a, b in zip(g1, g2, strict=True)])
                d2_gaps.extend(g2)
        c1 = statistics.mean(statistics.mean(x) for x in t1)
        c2 = statistics.mean(statistics.mean(x) for x in t2)
        costs1.append(c1)
        costs2.append(c2)
        d1_eval, d2_eval = [r[32:64] for r in v1], [r[32:64] for r in v2]
        d1_ref, d2_ref = [r[64:96] for r in v1], [r[64:96] for r in v2]
        regret = estimate_selection(d1_eval, d2_eval, d2_ref, c1, c2,
                                    SEED ^ 0x80000000 ^ int(pos["cluster"]))
        rows.append({
            "cluster": int(pos["cluster"]), "bag_count": int(pos["bag_count"]),
            "root_ids": [teacher.move_key(move) for move in roots],
            "depth1_values": v1, "depth2_values": v2,
            "depth1_ms_per_world_per_root": [statistics.mean(x) for x in t1],
            "depth2_ms_per_world_per_root": [statistics.mean(x) for x in t2],
            "calibration_pair_gap_correlation_median": statistics.median(local_corr),
            "calibration_correction_to_depth2_gap_variance_median": statistics.median(local_var_ratio),
            "equal_budget_selection_regret_points": regret,
        })
        print(f"cluster={pos['cluster']} roots={len(roots)} cost1={c1:.3f}ms cost2={c2:.3f}ms corr={statistics.median(local_corr):.3f}", flush=True)
    all_corr = []
    all_ratio = []
    for row in rows:
        all_corr.append(row["calibration_pair_gap_correlation_median"])
        all_ratio.append(row["calibration_correction_to_depth2_gap_variance_median"])
    medcorr, medratio = statistics.median(all_corr), statistics.median(all_ratio)
    avg_regret = {key: statistics.mean(row["equal_budget_selection_regret_points"][key]
                                      for row in rows)
                  for key in ("depth1", "depth2", "multifidelity_beta1")}
    result = {
        "experiment": "M1278", "status": "CLOSED_FEASIBILITY_SCREEN",
        "seed": SEED, "worlds_per_position": WORLDS,
        "trace_sha256": trace_hashes,
        "metrics": {
            "median_pairwise_gap_correlation": medcorr,
            "median_correction_to_depth2_gap_variance_ratio": medratio,
            "mean_depth1_ms_per_root_world": statistics.mean(costs1),
            "mean_depth2_ms_per_root_world": statistics.mean(costs2),
            "mean_cost_ratio_depth2_over_depth1": statistics.mean(costs2) / statistics.mean(costs1),
            "mean_equal_budget_selection_regret_points": avg_regret,
            "gate_pass": medcorr >= 0.5 and medratio < 1.0 and avg_regret["multifidelity_beta1"] < avg_regret["depth2"],
        },
        "limitations": ["Eight reused public root views; diagnostic only.",
                        "The 32-world empirical reference is noisy; 2,000 resamples do not create new worlds.",
                        "Measured diagnostic path cost may differ from production batched search scheduling."],
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": result["metrics"]}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
