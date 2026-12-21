"""M1178 exact log-score test of public exchange evidence for rack inference."""
from __future__ import annotations

import json
import hashlib
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
sys.path.insert(0, str(MITSAKE))

from scrabble_engine.m835_exchange_belief import exchange_conditioned_rack_probability

EXP = Path(__file__).resolve().parent
RESULT = EXP / "M1178_exchange_conditioned_rack_logscore_results.json"
TRACE_RE = re.compile(r"M1126_(control|depth2)_cluster(\d+)_game(\d+)\.trace\.jsonl$")
BOOTSTRAP_SEED = 11780001
BOOTSTRAP_REPLICATES = 20_000


def _baseline_probability(pool: dict[str, int], rack: tuple[str, ...]) -> float:
    counts = Counter(rack)
    total = sum(pool.values())
    if len(rack) != 7 or any(counts[tile] > pool.get(tile, 0) for tile in counts):
        return 0.0
    numerator = math.prod(math.comb(pool[tile], count) for tile, count in counts.items())
    return numerator / math.comb(total, 7)


def _events_for_trace(path: Path, arm: str, cluster: int) -> list[dict]:
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    result = []
    for index, exchange_done in enumerate(events):
        if (exchange_done.get("event") != "decision_complete"
                or exchange_done.get("engine") != "Quackle Toronto"
                or exchange_done.get("action", {}).get("kind") != "exchange"):
            continue
        if cluster == 1:
            continue
        exchange_start = events[index - 1]
        immediate = events[index + 1]
        intervening_done = events[index + 2]
        next_quackle = events[index + 3]
        if (exchange_start.get("event") != "decision_start"
                or exchange_start.get("engine") != "Quackle Toronto"
                or immediate.get("event") != "decision_start"
                or immediate.get("engine") != "Mitsake"
                or intervening_done.get("event") != "decision_complete"
                or intervening_done.get("engine") != "Mitsake"
                or next_quackle.get("event") != "decision_start"
                or next_quackle.get("engine") != "Quackle Toronto"):
            raise ValueError(f"unexpected post-exchange turn sequence: {path.name}:{index}")
        action = tuple(sorted(str(tile) for tile in exchange_done["action"]["exchange"]))
        pool = {str(tile): int(count) for tile, count in immediate["view"]["unseen"].items()
                if int(count)}
        actual = tuple(sorted(str(tile) for tile in next_quackle["view"]["rack"]))
        bag_count = int(exchange_start["view"]["bag_count"])
        rack_size = int(immediate["view"]["opponent_rack_size"])
        if bag_count < 7 or rack_size != 7 or len(actual) != rack_size:
            raise ValueError(f"exchange/rack-size mismatch: {path.name}:{index}")
        if sum(pool.values()) != bag_count + rack_size:
            raise ValueError(f"unseen inventory mismatch: {path.name}:{index}")
        if len(action) == 0 or len(action) > min(rack_size, bag_count):
            raise ValueError(f"illegal observed exchange: {path.name}:{index}")
        p0 = _baseline_probability(pool, actual)
        p1 = exchange_conditioned_rack_probability(pool, rack_size, action, actual)
        if not 0.0 < p0 <= 1.0 or not 0.0 < float(p1) <= 1.0:
            raise ValueError(f"zero or invalid rack probability: {path.name}:{index}")
        result.append({
            "arm": arm,
            "cluster": cluster,
            "game_index": int(TRACE_RE.search(path.name).group(3)),
            "trace": path.name,
            "trace_event_index": index,
            "exchange_size": len(action),
            "bag_count": bag_count,
            "unseen_count": sum(pool.values()),
            "baseline_probability": p0,
            "exchange_posterior_probability": float(p1),
            "log_score_gain_nats": math.log(float(p1) / p0),
        })
    return result


def _cluster_bootstrap(rows: list[dict]) -> dict:
    cluster_ids = list(range(2, 41))
    if any(row["cluster"] not in cluster_ids for row in rows):
        raise ValueError("primary rows contain an ineligible cluster")
    grouped: dict[int, list[float]] = defaultdict(list)
    by_arm: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        grouped[row["cluster"]].append(row["log_score_gain_nats"])
        by_arm[row["arm"]].append(row["log_score_gain_nats"])
    if not rows:
        raise ValueError("no eligible exchange events")
    rng = random.Random(BOOTSTRAP_SEED)
    bootstrap = []
    n_clusters = len(cluster_ids)
    for _ in range(BOOTSTRAP_REPLICATES):
        sampled = [rng.choice(cluster_ids) for _ in range(n_clusters)]
        values = [value for cluster in sampled for value in grouped[cluster]]
        while not values:
            sampled = [rng.choice(cluster_ids) for _ in range(n_clusters)]
            values = [value for cluster in sampled for value in grouped[cluster]]
        bootstrap.append(sum(values) / len(values))
    bootstrap.sort()
    mean = sum(row["log_score_gain_nats"] for row in rows) / len(rows)
    return {
        "events": len(rows),
        "clusters_with_events": len({cluster for cluster, values in grouped.items() if values}),
        "mean_gain_nats_per_exchange": mean,
        "cluster_bootstrap_95_ci": [bootstrap[int(0.025 * (len(bootstrap) - 1))],
                                     bootstrap[int(0.975 * (len(bootstrap) - 1))]],
        "arm_mean_gain_nats_per_exchange": {
            arm: sum(values) / len(values) for arm, values in sorted(by_arm.items())
        },
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "unit": "paired M1126 seed cluster",
    }


def main() -> int:
    if RESULT.exists():
        raise FileExistsError(f"refusing to overwrite {RESULT}")
    all_rows = []
    input_hashes = {}
    excluded_cluster1 = 0
    for path in sorted(EXP.glob("M1126_*_cluster*_game*.trace.jsonl")):
        match = TRACE_RE.search(path.name)
        if not match:
            continue
        arm, cluster_text, _ = match.groups()
        cluster = int(cluster_text)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        input_hashes[path.name] = digest
        if cluster == 1:
            # Provenance count only; schema probing exposed one rack label here.
            events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            excluded_cluster1 += sum(
                event.get("event") == "decision_complete"
                and event.get("engine") == "Quackle Toronto"
                and event.get("action", {}).get("kind") == "exchange"
                for event in events
            )
            continue
        all_rows.extend(_events_for_trace(path, arm, cluster))
    summary = _cluster_bootstrap(all_rows)
    summary["experiment"] = "M1178"
    summary["status"] = "RETROSPECTIVE_FROZEN_TRACE_DIAGNOSTIC"
    summary["excluded_cluster1_exchange_events"] = excluded_cluster1
    summary["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    helper_path = MITSAKE / "scrabble_engine" / "m835_exchange_belief.py"
    summary["posterior_helper_sha256"] = hashlib.sha256(helper_path.read_bytes()).hexdigest()
    summary["input_trace_sha256"] = input_hashes
    summary["decision"] = (
        "ADVANCE_TO_SEPARATELY_PREREGISTERED_ROOT_TRANSFER_DIAGNOSTIC"
        if (summary["mean_gain_nats_per_exchange"] >= 0.10
            and summary["cluster_bootstrap_95_ci"][0] > 0
            and set(summary["arm_mean_gain_nats_per_exchange"]) == {"control", "depth2"}
            and all(value > 0 for value in summary["arm_mean_gain_nats_per_exchange"].values()))
        else "CLOSED_NO_ADVANCE"
    )
    summary["raw_event_scores"] = all_rows
    RESULT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key != "raw_event_scores"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
