"""Reproduce paired, root-cluster summaries for M1318 terminal pilot."""
from __future__ import annotations

import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREFIX = "M1318_leave_value_terminal_pilot"
POLICIES = ("max_score", "depth1_search")


def ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(rng.choice(values) for _ in values) for _ in range(20_000))
    return [draws[499], draws[19_499]]


def main() -> None:
    roots = json.loads((EXP / f"{PREFIX}_roots.json").read_text(encoding="utf-8"))
    cells = [json.loads(line) for line in (EXP / f"{PREFIX}_progress.jsonl").read_text(encoding="utf-8").splitlines()]
    changed = [index for index, root in enumerate(roots) if root["changed"]]
    if len(changed) < 4 or len(cells) != len(changed) * 16 or not all(c["terminal"] for c in cells):
        raise SystemExit("M1318 terminal matrix integrity failure")
    lookup = {(c["root_index"], c["world_index"], c["policy"], c["root"]): c for c in cells}
    per_root: dict[int, dict[str, dict[str, float]]] = defaultdict(dict)
    for index in range(len(changed)):
        for policy in POLICIES:
            points, spreads = [], []
            for world in range(4):
                a = lookup[index, world, policy, "klv2"]
                b = lookup[index, world, policy, "portable"]
                points.append(a["wdl_points"] - b["wdl_points"])
                spreads.append(a["spread"] - b["spread"])
            per_root[index][policy] = {
                "wdl_delta": statistics.fmean(points),
                "spread_delta": statistics.fmean(spreads),
            }
    result = {"changed_root_clusters": len(changed), "terminal_games": len(cells), "policy_summary": {}}
    for policy in POLICIES:
        points = [per_root[i][policy]["wdl_delta"] for i in range(len(changed))]
        spreads = [per_root[i][policy]["spread_delta"] for i in range(len(changed))]
        result["policy_summary"][policy] = {
            "mean_wdl_delta_klv2_minus_portable": statistics.fmean(points),
            "root_cluster_bootstrap_ci95": ci(points, 13182010),
            "mean_spread_delta_klv2_minus_portable": statistics.fmean(spreads),
        }
    combined = [statistics.fmean(per_root[i][p]["wdl_delta"] for p in POLICIES) for i in range(len(changed))]
    combined_spread = [statistics.fmean(per_root[i][p]["spread_delta"] for p in POLICIES) for i in range(len(changed))]
    result["combined_equal_policy_weight"] = {
        "mean_wdl_delta_klv2_minus_portable": statistics.fmean(combined),
        "root_cluster_bootstrap_ci95": ci(combined, 13182011),
        "mean_spread_delta_klv2_minus_portable": statistics.fmean(combined_spread),
    }
    result["prospective_gate"] = "FAIL: max_score continuation mean is negative"
    (EXP / f"{PREFIX}_analysis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
