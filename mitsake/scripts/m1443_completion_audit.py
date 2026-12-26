"""Independent post-completion integrity and aggregate audit for M1443."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M1443_source_freeze.json"
RESULT = EXP / "M1443_results.json"
PROGRESS = EXP / "M1443_progress.jsonl"
OUTPUT = EXP / "M1443_completion_audit.json"
START = 14430001
END = 14430060
ROOTS = 24
WORLDS = 16
BOOT_SEED = 14430123
ROW_KEYS = {"root", "seed", "world", "base_mp", "proposal_mp", "mp_delta", "spread_delta"}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOT_SEED)
    draws = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(20_000)
    )
    return [draws[499], draws[19_499]]


def main() -> int:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    hash_checks = {}
    for name, expected in frozen["sha256"].items():
        path = ROOT / Path(name.replace("\\", "/"))
        hash_checks[name] = {"expected": expected, "actual": sha(path), "match": sha(path) == expected}

    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8").splitlines() if line]
    roots_detail = json.loads(RESULT.read_text(encoding="utf-8"))["roots_detail"]
    seeds = {int(root["seed"]) for root in roots_detail}
    main_rows = [row for row in rows if int(row.get("seed", -1)) in seeds]
    structure_ok = len(main_rows) == ROOTS * WORLDS
    seen = set()
    root_rows: dict[int, list[dict]] = {}
    row_schema_ok = True
    value_ok = True
    for row in main_rows:
        row_schema_ok &= set(row) == ROW_KEYS
        key = (int(row["root"]), int(row["world"]))
        if key in seen:
            structure_ok = False
        seen.add(key)
        root_rows.setdefault(key[0], []).append(row)
        value_ok &= abs(float(row["mp_delta"]) - (float(row["proposal_mp"]) - float(row["base_mp"]))) < 1e-12
        value_ok &= float(row["proposal_mp"]) in (0.0, 0.5, 1.0)
        value_ok &= float(row["base_mp"]) in (0.0, 0.5, 1.0)
    structure_ok &= seen == {(root, world) for root in range(ROOTS) for world in range(WORLDS)}
    structure_ok &= len(seeds) == ROOTS and all(START <= seed <= END for seed in seeds)
    structure_ok &= len(rows) == ROOTS * WORLDS + 3

    root_mp = [statistics.fmean(float(r["mp_delta"]) for r in root_rows[i]) for i in range(ROOTS)]
    root_spread = [statistics.fmean(float(r["spread_delta"]) for r in root_rows[i]) for i in range(ROOTS)]
    mean_mp = statistics.fmean(root_mp)
    ci_mp = bootstrap(root_mp)
    mean_spread = statistics.fmean(root_spread)
    ci_spread = bootstrap(root_spread)
    stored = json.loads(RESULT.read_text(encoding="utf-8"))
    aggregate_match = (
        abs(mean_mp - stored["mean_candidate_mp_delta"]) < 1e-12
        and ci_mp == stored["cluster_bootstrap_ci95_mp"]
        and abs(mean_spread - stored["mean_spread_delta"]) < 1e-12
        and ci_spread == stored["cluster_bootstrap_ci95_spread"]
        and len(stored["roots_detail"]) == ROOTS
    )
    candidate = [float(r["proposal_mp"]) for r in main_rows]
    control = [float(r["base_mp"]) for r in main_rows]
    wdl = {
        "proposal": [candidate.count(1.0), candidate.count(0.5), candidate.count(0.0)],
        "victim": [control.count(1.0), control.count(0.5), control.count(0.0)],
    }
    all_hashes_match = all(item["match"] for item in hash_checks.values())
    passed = all_hashes_match and structure_ok and row_schema_ok and value_ok and aggregate_match
    audit = {
        "experiment": "M1443 independent completion audit",
        "audit_pass": passed,
        "source_hashes_all_match": all_hashes_match,
        "source_hash_checks": hash_checks,
        "progress_rows": len(rows),
        "main_rows": len(main_rows),
        "root_world_pairs": len(seen),
        "structure_complete_unique_and_seed_bounded": structure_ok,
        "progress_schema_has_only_aggregate_public_outcomes": row_schema_ok,
        "pair_values_consistent": value_ok,
        "independent_aggregate_matches_runner": aggregate_match,
        "mean_mp_delta": mean_mp,
        "mp_ci95_root_bootstrap": ci_mp,
        "mean_spread_delta": mean_spread,
        "spread_ci95_root_bootstrap": ci_spread,
        "wdl": wdl,
        "advance_gate": mean_mp >= 0.03 and ci_mp[0] > 0,
    }
    OUTPUT.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in audit.items() if k != "source_hash_checks"}, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
