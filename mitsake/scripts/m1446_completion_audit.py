"""Independent integrity and aggregate audit for the M1446 terminal screen."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
POLICY_ORDER = ("champion_d1", "static1", "depth2", "top12_d1")
WORLD_COUNT = 8
DISCOVERY_COUNT = 4
BOOT_SEED = 14460123


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOT_SEED)
    samples = sorted(
        statistics.fmean(values[rng.randrange(len(values))] for _ in values)
        for _ in range(20_000)
    )
    return [samples[499], samples[19_499]]


def main() -> int:
    source_path = EXP / "M1446_source_freeze_v2.json"
    lock_path = EXP / "M1446_actions_locked.json"
    action_freeze_path = EXP / "M1446_actions_freeze.json"
    progress_path = EXP / "M1446_progress.jsonl"
    result_path = EXP / "M1446_results.json"
    require(result_path.is_file(), "M1446 result is not present; audit waits for completion")

    source = json.loads(source_path.read_text(encoding="utf-8"))
    frozen_paths = source["sha256"]
    current_paths = {name: sha(ROOT / Path(name)) for name in frozen_paths}
    require(current_paths == frozen_paths, "frozen source/build/lexicon changed")

    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    action_freeze = json.loads(action_freeze_path.read_text(encoding="utf-8"))
    require(action_freeze["action_lock_sha256"] == sha(lock_path), "action lock hash mismatch")
    require(action_freeze["source_freeze_sha256"] == sha(source_path), "source freeze hash mismatch")
    require(lock["stage"] == "actions_locked", "unexpected action lock stage")
    roots = lock["roots"]
    require(len(roots) == 24, "expected 24 locked roots")
    require(len({int(row["seed"]) for row in roots}) == 24, "duplicate root game seed")
    require(sum(row["phase"] == "early" for row in roots) == 12, "early phase count mismatch")
    require(sum(row["phase"] == "middle" for row in roots) == 12, "middle phase count mismatch")

    root_actions: list[dict[str, dict]] = []
    expected = 0
    support_roots = 0
    call_times: list[float] = []
    for row in roots:
        by_hash = {a["action_hash"]: a for a in row["unique_actions"]}
        expected += len(by_hash) * WORLD_COUNT
        champion = row["policies"]["champion_d1"]["action_hash"]
        require(champion in by_hash, "champion action missing from unique action set")
        if any(key != champion for key in by_hash):
            support_roots += 1
        for policy in POLICY_ORDER:
            p = row["policies"][policy]
            require(p["action_hash"] in by_hash, "policy action missing from unique set")
            require(math.isfinite(float(p["chooser_ms"])), "nonfinite chooser time")
            call_times.append(float(p["chooser_ms"]))
        root_actions.append(by_hash)
    # The registered clock gate excludes the static rank-one policy.
    search_times = [
        float(row["policies"][policy]["chooser_ms"])
        for row in roots
        for policy in ("champion_d1", "depth2", "top12_d1")
    ]
    ordered_times = sorted(search_times)
    p95 = ordered_times[math.ceil(0.95 * len(ordered_times)) - 1]
    action_gate = support_roots >= 6 and p95 <= 2000 and max(search_times) <= 2050
    require(lock["summary"]["support_roots"] == support_roots, "support count mismatch")
    require(lock["summary"]["chooser_p95_ms"] == round(p95, 3), "clock p95 mismatch")
    require(lock["summary"]["activation_gate"] is action_gate, "action gate mismatch")
    require(action_gate, "terminal run exists despite failed registered action gate")

    progress: dict[tuple[int, int, str], tuple[float, int]] = {}
    with progress_path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            row = json.loads(line)
            require(set(row) == {"root", "seed", "world", "action_hash", "mp", "spread"},
                    f"unexpected progress fields at line {line_number}")
            root_index = int(row["root"])
            world = int(row["world"])
            require(0 <= root_index < len(roots), "progress root index out of range")
            require(0 <= world < WORLD_COUNT, "progress world index out of range")
            require(int(row["seed"]) == int(roots[root_index]["seed"]), "progress seed/root mismatch")
            require(row["action_hash"] in root_actions[root_index], "unknown action hash in progress")
            mp = float(row["mp"])
            spread = int(row["spread"])
            require(mp in (0.0, 0.5, 1.0), "invalid match-point label")
            key = (root_index, world, row["action_hash"])
            require(key not in progress, "duplicate root/world/action progress row")
            progress[key] = (mp, spread)
    require(len(progress) == expected, f"incomplete pairs: {len(progress)}/{expected}")

    all_root: list[dict] = []
    selected_counts = {policy: 0 for policy in POLICY_ORDER}
    wdl = {"portfolio": [0, 0, 0], "champion": [0, 0, 0]}
    for i, root in enumerate(roots):
        action_map = root_actions[i]
        hashes = list(action_map)
        discovery = {
            key: statistics.fmean(progress[(i, world, key)][0]
                                  for world in range(DISCOVERY_COUNT))
            for key in hashes
        }
        preference: dict[str, int] = {}
        for rank, policy in enumerate(POLICY_ORDER):
            key = root["policies"][policy]["action_hash"]
            preference[key] = max(preference.get(key, 0), len(POLICY_ORDER) - rank)
        selected = max(hashes, key=lambda key: (discovery[key], preference.get(key, 0)))
        selected_policy = next((p for p in POLICY_ORDER
                                if root["policies"][p]["action_hash"] == selected), "multiple")
        selected_counts[selected_policy] += 1
        champion = root["policies"]["champion_d1"]["action_hash"]
        deltas_mp: list[float] = []
        deltas_spread: list[int] = []
        action_delta: dict[str, float] = {}
        for key in hashes:
            action_delta[key] = statistics.fmean(
                progress[(i, world, key)][0] - progress[(i, world, champion)][0]
                for world in range(DISCOVERY_COUNT, WORLD_COUNT)
            )
        for world in range(DISCOVERY_COUNT, WORLD_COUNT):
            portfolio = progress[(i, world, selected)]
            control = progress[(i, world, champion)]
            deltas_mp.append(portfolio[0] - control[0])
            deltas_spread.append(portfolio[1] - control[1])
            wdl["portfolio"][0 if portfolio[0] == 1 else 1 if portfolio[0] == 0.5 else 2] += 1
            wdl["champion"][0 if control[0] == 1 else 1 if control[0] == 0.5 else 2] += 1
        all_root.append({
            "seed": root["seed"], "phase": root["phase"],
            "selected_policy": selected_policy, "selected_action_hash": selected,
            "champion_action_hash": champion,
            "selected_distinct_from_champion": selected != champion,
            "discovery_mp": discovery[selected],
            "holdout_mp_delta": statistics.fmean(deltas_mp),
            "holdout_spread_delta": statistics.fmean(deltas_spread),
            "action_holdout_mp_delta": action_delta,
        })

    mp = [row["holdout_mp_delta"] for row in all_root]
    spread = [row["holdout_spread_delta"] for row in all_root]
    mean_mp = statistics.fmean(mp)
    ci_mp = bootstrap(mp)
    result = json.loads(result_path.read_text(encoding="utf-8"))
    require(result["roots"] == len(all_root), "result root count mismatch")
    require(result["portfolio_wdl_holdout"] == wdl["portfolio"], "portfolio WDL mismatch")
    require(result["champion_wdl_holdout"] == wdl["champion"], "champion WDL mismatch")
    require(result["selected_policy_counts"] == selected_counts, "policy counts mismatch")
    require(result["selected_action_changed_roots"] == sum(
        row["selected_distinct_from_champion"] for row in all_root
    ), "changed-root count mismatch")
    require(math.isclose(result["portfolio_mean_holdout_mp_delta"], mean_mp, abs_tol=1e-12),
            "mean MP mismatch")
    require(all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip(
        result["portfolio_ci95_root_bootstrap"], ci_mp
    )), "MP bootstrap mismatch")
    mean_spread = statistics.fmean(spread)
    require(math.isclose(result["portfolio_mean_holdout_spread_delta"], mean_spread, abs_tol=1e-12),
            "mean spread mismatch")
    ci_spread = bootstrap(spread)
    require(all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip(
        result["spread_ci95_root_bootstrap"], ci_spread
    )), "spread bootstrap mismatch")
    require(result["advance"] is (mean_mp >= 0.03 and ci_mp[0] > 0), "advance gate mismatch")
    require(result["strength_inference_permitted"] is False, "invalid strength inference flag")

    audit = {
        "experiment": "M1446", "audit": "independent_completion_audit",
        "passed": True, "root_count": len(roots), "expected_pair_rows": expected,
        "audited_pair_rows": len(progress), "activation_roots": support_roots,
        "chooser_p95_ms": p95, "chooser_max_ms": max(search_times),
        "independently_recomputed_mean_mp": mean_mp,
        "independently_recomputed_mp_ci95": ci_mp,
        "registered_advance": result["advance"],
        "strength_inference_permitted": False,
    }
    (EXP / "M1446_completion_audit.json").write_text(
        json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(audit, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
