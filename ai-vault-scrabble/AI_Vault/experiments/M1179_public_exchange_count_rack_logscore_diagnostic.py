"""M1179 exploratory exact log score using only public exchange counts."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
sys.path.insert(0, str(MITSAKE))

from scrabble_engine.m835_exchange_belief import exchange_count_conditioned_rack_probability

EXP = Path(__file__).resolve().parent
RESULT = EXP / "M1179_public_exchange_count_rack_logscore_results.json"
TRACE_RE = re.compile(r"M1126_(control|depth2)_cluster(\d+)_game(\d+)\.trace\.jsonl$")
BOOTSTRAP_SEED = 11790001
BOOTSTRAP_REPLICATES = 20_000


def _prior_probability(pool: dict[str, int], rack: tuple[str, ...]) -> float:
    counts = Counter(rack)
    total = sum(pool.values())
    if len(rack) != 7 or any(counts[tile] > pool.get(tile, 0) for tile in counts):
        return 0.0
    ways = math.prod(math.comb(pool[tile], count) for tile, count in counts.items())
    return ways / math.comb(total, 7)


def _score_trace(path: Path, arm: str, cluster: int) -> list[dict]:
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    scores = []
    for index, done in enumerate(events):
        if (done.get("event") != "decision_complete"
                or done.get("engine") != "Quackle Toronto"
                or done.get("action", {}).get("kind") != "exchange"):
            continue
        start = events[index - 1]
        immediate = events[index + 1]
        our_done = events[index + 2]
        next_opponent = events[index + 3]
        if (start.get("event") != "decision_start" or start.get("engine") != "Quackle Toronto"
                or immediate.get("event") != "decision_start" or immediate.get("engine") != "Mitsake"
                or our_done.get("event") != "decision_complete" or our_done.get("engine") != "Mitsake"
                or next_opponent.get("event") != "decision_start"
                or next_opponent.get("engine") != "Quackle Toronto"):
            raise ValueError(f"unexpected exchange turn sequence: {path.name}:{index}")
        # Only len() of the trace's private action is used. Tile identities are
        # deliberately absent from all model input and output fields.
        exchange_size = len(done["action"]["exchange"])
        pool = {str(tile): int(count) for tile, count in immediate["view"]["unseen"].items()
                if int(count)}
        actual = tuple(sorted(str(tile) for tile in next_opponent["view"]["rack"]))
        bag_count = int(start["view"]["bag_count"])
        rack_size = int(immediate["view"]["opponent_rack_size"])
        if bag_count < 7 or rack_size != 7 or len(actual) != rack_size:
            raise ValueError(f"invalid exchange eligibility: {path.name}:{index}")
        if sum(pool.values()) != bag_count + rack_size or not 1 <= exchange_size <= min(7, bag_count):
            raise ValueError(f"unseen or public exchange-count mismatch: {path.name}:{index}")
        p0 = _prior_probability(pool, actual)
        p1 = exchange_count_conditioned_rack_probability(pool, rack_size, exchange_size, actual)
        if not 0 < p0 <= 1 or not 0 < float(p1) <= 1:
            raise ValueError(f"zero or invalid rack probability: {path.name}:{index}")
        scores.append({
            "arm": arm, "cluster": cluster,
            "game_index": int(TRACE_RE.search(path.name).group(3)),
            "trace": path.name, "trace_event_index": index,
            "exchange_size": exchange_size, "bag_count": bag_count,
            "unseen_count": sum(pool.values()),
            "baseline_probability": p0,
            "count_posterior_probability": float(p1),
            "log_score_gain_nats": math.log(float(p1) / p0),
        })
    return scores


def main() -> int:
    if RESULT.exists():
        raise FileExistsError(f"refusing to overwrite {RESULT}")
    rows = []
    hashes = {}
    excluded_cluster1 = 0
    for path in sorted(EXP.glob("M1126_*_cluster*_game*.trace.jsonl")):
        match = TRACE_RE.search(path.name)
        if not match:
            continue
        arm, cluster_text, _ = match.groups()
        cluster = int(cluster_text)
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if cluster == 1:
            continue
        rows.extend(_score_trace(path, arm, cluster))
    grouped: dict[int, list[float]] = defaultdict(list)
    by_arm: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        grouped[row["cluster"]].append(row["log_score_gain_nats"])
        by_arm[row["arm"]].append(row["log_score_gain_nats"])
    if not rows:
        raise ValueError("no eligible public exchange-count events")
    clusters = list(range(2, 41))
    rng = random.Random(BOOTSTRAP_SEED)
    boot = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sample = [rng.choice(clusters) for _ in clusters]
        values = [value for cluster in sample for value in grouped[cluster]]
        while not values:
            sample = [rng.choice(clusters) for _ in clusters]
            values = [value for cluster in sample for value in grouped[cluster]]
        boot.append(sum(values) / len(values))
    boot.sort()
    summary = {
        "experiment": "M1179",
        "status": "EXPLORATORY_NONINDEPENDENT_DEVELOPMENT_ONLY",
        "events": len(rows),
        "clusters_with_events": len({c for c, values in grouped.items() if values}),
        "excluded_cluster1": True,
        "excluded_cluster1_trace_count": sum(
            int(TRACE_RE.search(name).group(2)) == 1 for name in hashes
        ),
        "mean_gain_nats_per_exchange": sum(r["log_score_gain_nats"] for r in rows) / len(rows),
        "cluster_bootstrap_95_ci": [boot[int(.025 * (len(boot) - 1))],
                                     boot[int(.975 * (len(boot) - 1))]],
        "arm_mean_gain_nats_per_exchange": {
            arm: sum(values) / len(values) for arm, values in sorted(by_arm.items())
        },
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "trace_sha256": hashes,
        "helper_sha256": hashlib.sha256(
            (MITSAKE / "scrabble_engine" / "m835_exchange_belief.py").read_bytes()
        ).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "raw_event_scores": rows,
        "limitation": "M1178 already exposed these rack labels under an invalid exact-face model; M1179 is not independent confirmation.",
    }
    RESULT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items()
                      if key not in ("raw_event_scores", "trace_sha256")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
