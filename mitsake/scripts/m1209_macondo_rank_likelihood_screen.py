"""M1209: cross-fold rank-likelihood fit on public M1099 Macondo decisions."""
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
SOURCE = EXP / "M1099_turn_progress.jsonl"
OUTPUT = EXP / "M1209_macondo_rank_likelihood_results.json"
BIN_EDGES = (0.0, 0.01, 0.025, 0.05, 0.10, 0.20, 0.40, 0.70, 1.0000000001)
ALPHA = 0.5
TEMPERATURE = 6.0
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 1_209_001

sys.path.insert(0, str(ROOT))
from scrabble_engine.evaluate import equity, tie_key  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.macondo_move import parse_macondo_play_line  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bucket(percentile: float) -> int:
    for index in range(len(BIN_EDGES) - 1):
        if BIN_EDGES[index] <= percentile < BIN_EDGES[index + 1]:
            return index
    return len(BIN_EDGES) - 2


def _softmax_nll(values: list[float], observed: int, temperature: float) -> float:
    scaled = [value / temperature for value in values]
    high = max(scaled)
    return math.log(sum(math.exp(value - high) for value in scaled)) - (scaled[observed] - high)


def _records() -> list[dict]:
    lexicon = get_cached_lexicon(default_lexicon_path())
    records: list[dict] = []
    with SOURCE.open("r", encoding="utf-8") as stream:
        for line in stream:
            event = json.loads(line)
            view_data = event.get("public_view_before")
            if (event.get("event_type") != "completed_decision"
                    or event.get("agent_id") != "macondo-elite"
                    or not view_data or int(view_data["bag_count"]) < 20
                    or event.get("move_kind") != "play"):
                continue
            view = deserialize_view(view_data, lexicon)
            plays = generate_plays(view.board, view.rack, lexicon)
            if not plays:
                raise ValueError("Macondo play record has no generated legal play")
            observed = parse_macondo_play_line(
                view.board, event["move_notation"], lexicon
            )
            ordered = sorted(
                plays,
                key=lambda move: (
                    equity(view.board, view.rack, move, lexicon_name=lexicon.name),
                    move.score,
                    tie_key(move),
                ),
                reverse=True,
            )
            values = [
                equity(view.board, view.rack, move, lexicon_name=lexicon.name)
                for move in ordered
            ]
            observed_index = next(
                (index for index, move in enumerate(ordered)
                 if move.placement_key() == observed.placement_key()), None
            )
            if observed_index is None:
                raise ValueError("recorded Macondo action is absent from legal plays")
            count = len(ordered)
            percentile = observed_index / max(1, count - 1)
            records.append({
                "cluster": int(event["cluster_index"]),
                "fold": int(event["cluster_index"]) % 4,
                "legal_count": count,
                "rank": observed_index + 1,
                "bucket": _bucket(percentile),
                "softmax_nll": _softmax_nll(values, observed_index, TEMPERATURE),
            })
    return records


def _evaluate(records: list[dict]) -> tuple[dict, dict[int, list[tuple[float, float]]]]:
    fold_results: dict[str, dict] = {}
    cluster_deltas: dict[int, list[tuple[float, float]]] = defaultdict(list)
    all_test_records = 0
    for fold in range(4):
        train = [row for row in records if row["fold"] != fold]
        test = [row for row in records if row["fold"] == fold]
        counts = Counter(row["bucket"] for row in train)
        total = len(train)
        bin_probs = {
            bucket: (counts[bucket] + ALPHA)
            / (total + ALPHA * (len(BIN_EDGES) - 1))
            for bucket in range(len(BIN_EDGES) - 1)
        }
        fold_rank_sum = fold_softmax_sum = 0.0
        fold_cluster_counts: Counter[int] = Counter()
        for row in test:
            bucket_action_counts = Counter(
                _bucket(index / max(1, row["legal_count"] - 1))
                for index in range(row["legal_count"])
            )
            rank_nll = -math.log(
                bin_probs[row["bucket"]] / bucket_action_counts[row["bucket"]]
            )
            delta = row["softmax_nll"] - rank_nll
            fold_rank_sum += rank_nll
            fold_softmax_sum += row["softmax_nll"]
            fold_cluster_counts[row["cluster"]] += 1
            cluster_deltas[row["cluster"]].append((delta, 1.0))
        all_test_records += len(test)
        fold_results[str(fold)] = {
            "train_clusters": sorted({row["cluster"] for row in train}),
            "test_clusters": sorted({row["cluster"] for row in test}),
            "train_actions": total,
            "test_actions": len(test),
            "rank_model_mean_nll": fold_rank_sum / len(test),
            "softmax_t6_mean_nll": fold_softmax_sum / len(test),
            "mean_improvement_nats": (fold_softmax_sum - fold_rank_sum) / len(test),
        }

    per_cluster = {
        cluster: sum(value for value, _ in values) / len(values)
        for cluster, values in cluster_deltas.items()
    }
    clusters = sorted(per_cluster)
    observed = sum(per_cluster.values()) / len(per_cluster)
    rng = random.Random(BOOTSTRAP_SEED)
    boots = []
    for _ in range(BOOTSTRAP_REPLICATES):
        boots.append(sum(per_cluster[rng.choice(clusters)] for _ in clusters) / len(clusters))
    boots.sort()
    ci = (boots[int(0.025 * BOOTSTRAP_REPLICATES)],
          boots[int(0.975 * BOOTSTRAP_REPLICATES) - 1])
    summary = {
        "status": "COMPLETE_RETROSPECTIVE_CROSS_FOLD_POLICY_DIAGNOSTIC",
        "records": all_test_records,
        "clusters": len(clusters),
        "fixed_temperature": TEMPERATURE,
        "rank_bins": list(BIN_EDGES),
        "dirichlet_alpha": ALPHA,
        "folds": fold_results,
        "mean_nll_improvement_nats_per_action": observed,
        "cluster_bootstrap_95_ci": list(ci),
        "cluster_mean_improvements": {str(k): per_cluster[k] for k in clusters},
        "support_threshold_met": observed >= 0.02 and ci[0] > 0.0,
    }
    return summary, cluster_deltas


def main() -> int:
    opponent_events = 0
    opponent_views = 0
    with SOURCE.open("r", encoding="utf-8") as stream:
        for line in stream:
            event = json.loads(line)
            if event.get("agent_id") == "macondo-elite":
                opponent_events += 1
                opponent_views += int(bool(event.get("public_view_before")))
    if opponent_events and opponent_views == 0:
        result = {
            "status": "NOT_MEASURED_INPUT_INSUFFICIENT",
            "opponent_decision_events": opponent_events,
            "opponent_public_views": opponent_views,
            "required_input": "actor-only Macondo rack/board view for each selected decision",
            "sha256": {"input": _sha(SOURCE), "script": _sha(Path(__file__))},
        }
        OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return 0
    rows = _records()
    if len({row["cluster"] for row in rows}) != 20:
        raise ValueError("expected all 20 integrity-passed M1099 seed clusters")
    summary, _ = _evaluate(rows)
    summary["sha256"] = {
        "input": _sha(SOURCE),
        "script": _sha(Path(__file__)),
        "evaluation": _sha(ROOT / "scrabble_engine" / "evaluate.py"),
        "movegen": _sha(ROOT / "scrabble_engine" / "moves.py"),
    }
    OUTPUT.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in (
        "status", "records", "clusters", "mean_nll_improvement_nats_per_action",
        "cluster_bootstrap_95_ci", "support_threshold_met", "folds",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
