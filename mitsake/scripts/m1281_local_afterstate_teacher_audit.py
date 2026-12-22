from __future__ import annotations

import gzip
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXP / "M1281_local_afterstate_teacher.jsonl.gz"
RESULT = EXP / "M1281_local_afterstate_teacher_result.json"
SOURCE = EXP / "M1279_teacher_root_terminal_transfer.json"
AUDIT = EXP / "M1281_local_afterstate_teacher_audit.json"


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    source = json.loads(SOURCE.read_text(encoding="utf-8-sig"))
    sample_counts: dict[int, int] = {}
    roots = {}
    with gzip.open(DATA, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if "root" in row:
                root = row["root"]
                cluster = int(root["cluster"])
                if cluster in roots:
                    raise RuntimeError("duplicate root record")
                if len(root["equity"]) != 316 or len(root["model"]) != 316:
                    raise RuntimeError("root feature width mismatch")
                roots[cluster] = root
            else:
                cluster, target, vector = int(row[0]), float(row[1]), row[2]
                if cluster not in set(map(int, result["clusters"])):
                    raise RuntimeError("unknown sample cluster")
                if len(vector) != 316 or not 0.0 <= target <= 1.0:
                    raise RuntimeError("invalid training sample")
                sample_counts[cluster] = sample_counts.get(cluster, 0) + 1
    if sum(sample_counts.values()) != int(result["samples"]) or len(roots) != 8:
        raise RuntimeError("feature data totals mismatch")

    picks = {int(key): value for key, value in result["root_picks"].items()}
    deltas, spread_deltas = [], []
    for row in source["rows"]:
        cluster = int(row["cluster"])
        games = row["games"]["depth1_search"]
        by_world: dict[int, dict[str, dict]] = {}
        for game in games:
            by_world.setdefault(int(game["world_index"]), {})[game["root_candidate"]] = game
        if len(by_world) != 32 or any(set(cell) != {"equity", "model"} for cell in by_world.values()):
            raise RuntimeError("paired root-world coverage mismatch")
        chosen = picks[cluster]
        deltas.append([by_world[w][chosen]["match_points"] - by_world[w]["equity"]["match_points"]
                       for w in range(32)])
        spread_deltas.append([by_world[w][chosen]["spread_actor_minus_opponent"]
                              - by_world[w]["equity"]["spread_actor_minus_opponent"]
                              for w in range(32)])

    rng = random.Random(128109001)
    boot = []
    for _ in range(20_000):
        cluster_means = []
        for _ in range(8):
            values = deltas[rng.randrange(8)]
            cluster_means.append(statistics.fmean(values[rng.randrange(32)] for _ in range(32)))
        boot.append(statistics.fmean(cluster_means))
    boot.sort()
    mean = statistics.mean(statistics.mean(values) for values in deltas)
    ci = [boot[499], boot[19499]]
    if abs(mean - float(result["root_match_point_delta"])) > 1e-15:
        raise RuntimeError("match-point mean mismatch")
    if any(abs(a - b) > 1e-15 for a, b in zip(ci, result["root_match_point_hierarchical_bootstrap_95_ci"], strict=True)):
        raise RuntimeError("match-point interval mismatch")
    spread = statistics.mean(statistics.mean(values) for values in spread_deltas)
    if abs(spread - float(result["root_mean_spread_delta"])) > 1e-12:
        raise RuntimeError("spread mean mismatch")
    audit = {"experiment": "M1281", "status": "AUDIT_PASS",
             "samples": sum(sample_counts.values()), "sample_counts_by_cluster": sample_counts,
             "root_clusters": len(roots), "root_match_point_delta": mean,
             "root_match_point_ci": ci, "root_spread_delta": spread}
    with AUDIT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
