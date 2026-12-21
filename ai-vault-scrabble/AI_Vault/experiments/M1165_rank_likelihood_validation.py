"""M1165: fit geometric static-rank likelihood and validate on held-out Quackle traces."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

OUT = EXP / "M1165_rank_likelihood_validation_results.json"


def rank_data_from_control(lexicon) -> list[dict]:
    rows = []
    for cluster in range(31, 41):
        summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            events = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                    continue
                if event.get("event") != "decision_complete" or pending is None:
                    continue
                if event.get("engine") != "Quackle Toronto":
                    pending = None
                    continue
                raw = pending["view"]
                bag = int(raw["bag_count"])
                action = event.get("action", {})
                if bag < 20 or action.get("kind") != "play":
                    pending = None
                    continue
                view = parse_view(raw, lexicon)
                plays = generate_plays(view.board, view.rack, lexicon)
                observed = next((move for move in plays if move.placement_key() == action_key(action)), None)
                if observed is None:
                    raise RuntimeError(f"held-out Quackle action illegal c{cluster}g{game_index}")
                ranked = []
                for move in plays:
                    leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(view.rack), move.placements)],
                                        lexicon_name=view.lexicon.name)
                    ranked.append((float(move.score) + float(leave), move.score, tie_key(move), move))
                ranked.sort(key=lambda row: (row[0], row[1], row[2]), reverse=True)
                rank = next(index + 1 for index, row in enumerate(ranked)
                            if row[3].placement_key() == observed.placement_key())
                rows.append({"cluster": cluster, "game": game_index, "phase": "early" if bag >= 45 else "middle",
                             "legal_moves": len(plays), "rank": rank})
                pending = None
    return rows


def geometric_nll(rank: int, count: int, lam: float) -> float:
    if lam == 0.0:
        return math.log(count)
    log_z = math.log(-math.expm1(-lam * count)) - math.log(-math.expm1(-lam))
    return lam * (rank - 1) + log_z


def top23_nll(rank: int, count: int) -> float:
    top = min(23, count)
    outside = count - top
    if rank <= top:
        return -math.log(0.99 / top)
    return -math.log(0.01 / max(1, outside))


def fit_lambda(train: list[dict]) -> tuple[float, float]:
    best = None
    for index in range(1001):
        lam = index * 0.002
        value = statistics.mean(geometric_nll(row["static_rank"], row["legal_plays"], lam) for row in train)
        if best is None or value < best[1]:
            best = (lam, value)
    assert best is not None
    return best


def paired_cluster_ci(rows: list[dict], field: str, reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(float(row[field]))
    clusters = sorted(grouped)
    import random
    rng = random.Random(1165 + sum(map(ord, field)))
    estimates = []
    for _ in range(reps):
        chosen = [rng.choice(clusters) for _ in clusters]
        sample = [value for cluster in chosen for value in grouped[cluster]]
        estimates.append(statistics.mean(sample))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def main() -> int:
    if OUT.exists():
        raise RuntimeError("refusing to overwrite M1165 results")
    prior = json.loads((EXP / "M1164_quackle_static_policy_fit_results.json").read_text(encoding="utf-8"))
    train = [row for row in prior["records"] if 1 <= int(row["cluster"]) <= 30]
    if len({row["cluster"] for row in train}) != 30:
        raise RuntimeError("M1164 training split does not cover clusters 1–30")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    heldout = rank_data_from_control(lexicon)
    if len({row["cluster"] for row in heldout}) != 10 or not heldout:
        raise RuntimeError("held-out control cohort does not cover clusters 31–40")
    lam, train_nll = fit_lambda(train)
    for row in heldout:
        row["rank_model_nll"] = geometric_nll(row["rank"], row["legal_moves"], lam)
        row["uniform_nll"] = math.log(row["legal_moves"])
        row["top23_nll"] = top23_nll(row["rank"], row["legal_moves"])
        row["rank_gain_vs_uniform"] = row["uniform_nll"] - row["rank_model_nll"]
        row["rank_gain_vs_top23"] = row["top23_nll"] - row["rank_model_nll"]
    uniform_mean = statistics.mean(row["uniform_nll"] for row in heldout)
    top23_mean = statistics.mean(row["top23_nll"] for row in heldout)
    baseline_name = "uniform" if uniform_mean <= top23_mean else "top23"
    baseline_field = "uniform_nll" if baseline_name == "uniform" else "top23_nll"
    baseline_mean = min(uniform_mean, top23_mean)
    model_mean = statistics.mean(row["rank_model_nll"] for row in heldout)
    gain = baseline_mean - model_mean
    gain_rows = [{**row, "gain_vs_selected_baseline": row[baseline_field] - row["rank_model_nll"]}
                 for row in heldout]
    ci = paired_cluster_ci(gain_rows, "gain_vs_selected_baseline")
    result = {"experiment": "M1165", "status": "COMPLETE_HELDOUT_RANK_LIKELIHOOD_VALIDATION",
        "train_decisions": len(train), "train_clusters": 30,
        "heldout_decisions": len(heldout), "heldout_clusters": 10,
        "fitted_lambda": lam, "train_mean_nll": train_nll,
        "heldout_rank_model_mean_nll": model_mean,
        "heldout_uniform_mean_nll": uniform_mean,
        "heldout_top23_mean_nll": top23_mean,
        "selected_heldout_baseline": baseline_name,
        "gain_vs_best_heldout_baseline_nll": gain,
        "gain_cluster_bootstrap_95_ci": ci,
        "heldout_rank_top1_rate": statistics.mean(row["rank"] == 1 for row in heldout),
        "heldout_rank_top5_rate": statistics.mean(row["rank"] <= 5 for row in heldout),
        "heldout_rank_top23_rate": statistics.mean(row["rank"] <= 23 for row in heldout),
        "advance": gain >= 0.10 and ci[0] > 0,
        "records": heldout,
        "limitations": ["Mitsake KLV2 may differ from Quackle's internal static evaluator",
                        "predicts action rank from known rack; does not test hidden-rack posterior or root choice",
                        "held-out set is 10 development clusters, not fresh strength games"],
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in (Path(__file__), Path(default_lexicon_path()),
                                ROOT / "mitsake/scrabble_engine/evaluate.py",
                                ROOT / "mitsake/scrabble_engine/moves.py")}}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
