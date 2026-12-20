"""M1210: five-fold rank-likelihood calibration on M1126 Quackle choices."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M1210_quackle_rank_likelihood_results.json"
BIN_EDGES = (0.0, 0.01, 0.025, 0.05, 0.10, 0.20, 0.40, 0.70, 1.0000000001)
ALPHA = 0.5
TEMPERATURE = 6.0
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 1_210_001

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(EXP))
from scrabble_engine.evaluate import equity, tie_key  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from M1127_static_exchange_opportunity_diagnostic import parse_view  # noqa: E402
from M1144_depth2_eight_trial_screen import action_key  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bucket(percentile: float) -> int:
    for index in range(len(BIN_EDGES) - 1):
        if BIN_EDGES[index] <= percentile < BIN_EDGES[index + 1]:
            return index
    return len(BIN_EDGES) - 2


def softmax_nll(values: list[float], observed_index: int) -> float:
    scaled = [value / TEMPERATURE for value in values]
    high = max(scaled)
    return math.log(sum(math.exp(value - high) for value in scaled)) - scaled[observed_index] + high


def load_rows() -> tuple[list[dict], list[Path]]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows: list[dict] = []
    trace_paths: list[Path] = []
    for cluster in range(1, 41):
        summary_path = EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        for game in summary["games"]:
            trace_path = EXP / game["trace"]
            trace_paths.append(trace_path)
            pending = None
            with trace_path.open("r", encoding="utf-8") as stream:
                for line in stream:
                    event = json.loads(line)
                    if event.get("event") == "decision_start":
                        pending = event
                        continue
                    if event.get("event") != "decision_complete" or pending is None:
                        continue
                    if event.get("engine") != "Quackle Toronto":
                        pending = None
                        continue
                    raw = pending["view"]
                    action = event.get("action", {})
                    if int(raw["bag_count"]) < 20 or action.get("kind") != "play":
                        pending = None
                        continue
                    view = parse_view(raw, lexicon)
                    plays = generate_plays(view.board, view.rack, lexicon)
                    target = action_key(action)
                    values_and_moves = [
                        (equity(view.board, view.rack, move, lexicon_name=lexicon.name),
                         move.score, tie_key(move), move)
                        for move in plays
                    ]
                    ordered = sorted(values_and_moves, key=lambda item: item[:3], reverse=True)
                    observed_index = next(
                        (index for index, item in enumerate(ordered)
                         if item[3].placement_key() == target), None
                    )
                    if observed_index is None:
                        raise ValueError(
                            f"recorded Quackle play not generated in cluster {cluster}"
                        )
                    n = len(ordered)
                    percentile = observed_index / max(1, n - 1)
                    rows.append({
                        "cluster": cluster,
                        "fold": (cluster - 1) % 5,
                        "legal_count": n,
                        "rank": observed_index + 1,
                        "bucket": bucket(percentile),
                        "softmax_nll": softmax_nll(
                            [item[0] for item in ordered], observed_index
                        ),
                    })
                    pending = None
    return rows, trace_paths


def evaluate(rows: list[dict]) -> dict:
    folds = {}
    cluster_deltas: dict[int, list[float]] = defaultdict(list)
    for fold in range(5):
        train = [row for row in rows if row["fold"] != fold]
        test = [row for row in rows if row["fold"] == fold]
        bucket_counts = Counter(row["bucket"] for row in train)
        probs = {
            index: (bucket_counts[index] + ALPHA)
            / (len(train) + ALPHA * (len(BIN_EDGES) - 1))
            for index in range(len(BIN_EDGES) - 1)
        }
        rank_nll_sum = 0.0
        softmax_nll_sum = 0.0
        for row in test:
            local_counts = Counter(
                bucket(index / max(1, row["legal_count"] - 1))
                for index in range(row["legal_count"])
            )
            rank_nll = -math.log(probs[row["bucket"]] / local_counts[row["bucket"]])
            softmax_nll_sum += row["softmax_nll"]
            rank_nll_sum += rank_nll
            cluster_deltas[row["cluster"]].append(row["softmax_nll"] - rank_nll)
        folds[str(fold)] = {
            "train_clusters": len({row["cluster"] for row in train}),
            "test_clusters": len({row["cluster"] for row in test}),
            "train_actions": len(train),
            "test_actions": len(test),
            "rank_model_mean_nll": rank_nll_sum / len(test),
            "softmax_t6_mean_nll": softmax_nll_sum / len(test),
            "mean_improvement_nats": (softmax_nll_sum - rank_nll_sum) / len(test),
        }
    per_cluster = {
        cluster: sum(values) / len(values) for cluster, values in cluster_deltas.items()
    }
    cluster_ids = sorted(per_cluster)
    observed = sum(per_cluster.values()) / len(per_cluster)
    rng = random.Random(BOOTSTRAP_SEED)
    estimates = sorted(
        sum(per_cluster[rng.choice(cluster_ids)] for _ in cluster_ids) / len(cluster_ids)
        for _ in range(BOOTSTRAP_REPLICATES)
    )
    ci = [estimates[int(0.025 * BOOTSTRAP_REPLICATES)],
          estimates[int(0.975 * BOOTSTRAP_REPLICATES) - 1]]
    return {
        "status": "COMPLETE_RETROSPECTIVE_CROSS_FOLD_POLICY_DIAGNOSTIC",
        "records": len(rows),
        "clusters": len(cluster_ids),
        "folds": folds,
        "fixed_softmax_temperature": TEMPERATURE,
        "rank_percentile_bins": list(BIN_EDGES),
        "dirichlet_alpha": ALPHA,
        "mean_nll_improvement_nats_per_action": observed,
        "cluster_bootstrap_95_ci": ci,
        "cluster_mean_improvements": {str(k): per_cluster[k] for k in cluster_ids},
        "support_threshold_met": observed >= 0.02 and ci[0] > 0.0,
    }


def main() -> int:
    rows, traces = load_rows()
    if len({row["cluster"] for row in rows}) != 40 or not rows:
        raise ValueError("M1210 cohort does not contain all 40 M1126 clusters")
    result = evaluate(rows)
    result["sha256"] = {
        "script": sha(Path(__file__)),
        "lexicon": sha(default_lexicon_path()),
        "evaluate": sha(ROOT / "scrabble_engine" / "evaluate.py"),
        "movegen": sha(ROOT / "scrabble_engine" / "moves.py"),
        "traces": {path.name: sha(path) for path in traces},
    }
    out = EXP / "M1210_quackle_rank_likelihood_results.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "status", "records", "clusters", "mean_nll_improvement_nats_per_action",
        "cluster_bootstrap_95_ci", "support_threshold_met", "folds",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
