"""M1180 independent MAGPIE rack log score using public exchange counts only."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
sys.path.insert(0, str(MITSAKE))
from scrabble_engine.m835_exchange_belief import exchange_count_conditioned_rack_probability

EXP = Path(__file__).resolve().parent
INPUT = EXP / "M1088_magpie_progress.jsonl"
RESULT = EXP / "M1180_magpie_public_exchange_count_logscore_results.json"
EXCLUDED_SEEDS = {20301721, 20301722, 20301723}
BOOTSTRAP_SEED = 11800001
BOOTSTRAP_REPLICATES = 20_000


def _prior(pool: dict[str, int], rack: tuple[str, ...]) -> float:
    counts = Counter(rack)
    total = sum(pool.values())
    if len(rack) != 7 or any(counts[t] > pool.get(t, 0) for t in counts):
        return 0.0
    return (math.prod(math.comb(pool[t], n) for t, n in counts.items())
            / math.comb(total, 7))


def main() -> int:
    if RESULT.exists():
        raise FileExistsError(f"refusing to overwrite {RESULT}")
    events = [json.loads(line) for line in INPUT.read_text(encoding="utf-8-sig").splitlines()]
    decisions = [row for row in events if row.get("event_type") in ("decision_start", "completed_decision")]
    scores = []
    for index, done in enumerate(decisions):
        if (done.get("event_type") != "completed_decision" or done.get("actor") != "MAGPIE"
                or done.get("move_kind") != "exchange"):
            continue
        seed = int(done["source_seed"])
        if seed in EXCLUDED_SEEDS:
            continue
        if index + 3 >= len(decisions):
            raise ValueError(f"missing post-exchange turns at seed {seed}")
        immediate, our_done, next_magpie = decisions[index + 1:index + 4]
        if (immediate.get("event_type") != "decision_start"
                or immediate.get("actor") != "Mitsake champion"
                or our_done.get("event_type") != "completed_decision"
                or our_done.get("actor") != "Mitsake champion"
                or next_magpie.get("event_type") != "decision_start"
                or next_magpie.get("actor") != "MAGPIE"):
            raise ValueError(f"unexpected exchange sequence at seed {seed}")
        move_text = str(done["move"])
        if not move_text.startswith("EXCH "):
            raise ValueError(f"exchange notation mismatch at seed {seed}")
        # Only the public count is retained; exchanged tile identities are not
        # read into any variable or written to output.
        exchange_size = len(move_text[5:])
        pool = {str(t): int(n) for t, n in immediate["public_view_before"]["unseen"].items()
                if int(n)}
        actual = tuple(sorted(str(t) for t in next_magpie["public_view_before"]["rack"]))
        bag_count = int(done["bag_count_before"])
        rack_size = int(immediate["public_view_before"]["opponent_rack_size"])
        if seed not in range(20301724, 20301761) or rack_size != 7 or len(actual) != 7:
            raise ValueError(f"ineligible rack label at seed {seed}")
        if bag_count < 7 or sum(pool.values()) != bag_count + rack_size:
            raise ValueError(f"unseen pool does not conserve at seed {seed}")
        if not 1 <= exchange_size <= min(7, bag_count):
            raise ValueError(f"illegal public exchange count at seed {seed}")
        p0 = _prior(pool, actual)
        p1 = exchange_count_conditioned_rack_probability(pool, 7, exchange_size, actual)
        if not 0 < p0 <= 1 or not 0 < float(p1) <= 1:
            raise ValueError(f"zero rack probability at seed {seed}")
        scores.append({
            "seed": seed, "cluster": seed, "magpie_seat": int(done["magpie_seat"]),
            "turn_index": int(done["turn_index"]), "exchange_size": exchange_size,
            "bag_count": bag_count, "unseen_count": sum(pool.values()),
            "baseline_probability": p0,
            "count_posterior_probability": float(p1),
            "log_score_gain_nats": math.log(float(p1) / p0),
        })
    if not scores:
        raise ValueError("no eligible exchanges in the independent cohort")
    by_seed: dict[int, list[float]] = defaultdict(list)
    by_seat: dict[int, list[float]] = defaultdict(list)
    for row in scores:
        by_seed[row["seed"]].append(row["log_score_gain_nats"])
        by_seat[row["magpie_seat"]].append(row["log_score_gain_nats"])
    clusters = list(range(20301724, 20301761))
    rng = random.Random(BOOTSTRAP_SEED)
    boot = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sample = [rng.choice(clusters) for _ in clusters]
        values = [value for seed in sample for value in by_seed[seed]]
        while not values:
            sample = [rng.choice(clusters) for _ in clusters]
            values = [value for seed in sample for value in by_seed[seed]]
        boot.append(sum(values) / len(values))
    boot.sort()
    input_digest = hashlib.sha256(INPUT.read_bytes()).hexdigest()
    helper = MITSAKE / "scrabble_engine" / "m835_exchange_belief.py"
    summary = {
        "experiment": "M1180",
        "status": "complete",
        "eligible_events": len(scores),
        "eligible_seed_clusters": len(by_seed),
        "excluded_seed_clusters": sorted(EXCLUDED_SEEDS),
        "mean_gain_nats_per_exchange": sum(x["log_score_gain_nats"] for x in scores) / len(scores),
        "cluster_bootstrap_95_ci": [boot[int(.025 * (len(boot) - 1))],
                                     boot[int(.975 * (len(boot) - 1))]],
        "seat_mean_gain_nats_per_exchange": {
            str(seat): sum(vals) / len(vals) for seat, vals in sorted(by_seat.items())
        },
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "input_sha256": input_digest,
        "helper_sha256": hashlib.sha256(helper.read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "raw_event_scores": scores,
        "decision": "ADVANCE_TO_SEPARATELY_PREREGISTERED_ROOT_TRANSFER_DIAGNOSTIC"
        if boot[int(.025 * (len(boot) - 1))] > 0 else "CLOSED_NO_ADVANCE",
        "limitations": [
            "predictive rack log score is not root transfer or playing strength",
            "MAGPIE table trained on CSW24 while panel games used NWL23",
            "exchange count policy is modeled uniformly over distinct exchange multisets",
        ],
    }
    RESULT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key != "raw_event_scores"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
