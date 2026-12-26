"""M1403: outcome-stratified recurrence check of one late M1286 omission case."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1403_late_root_omission_recurrence_preregistration.md"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
M1286_RESULT = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
M1286_AUDIT = EXP / "M1286_audited_game_loss_decision_diagnostic_audit.json"
OUTPUT = EXP / "M1403_late_root_omission_recurrence.json"
SEED_NAMESPACE, BOOT_SEED = 140300041, 140300042

sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))
import m1286_audited_game_loss_decision_diagnostic as prior  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie  # noqa: E402

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def eligible_rows():
    selected, old_smoke = prior.select_rows()
    excluded = {int(item["cluster"]) for item in selected}
    excluded.add(int(old_smoke[0]["seed"]))
    records, outcomes = prior.load_games()
    games = defaultdict(list)
    seeds = defaultdict(set)
    for row in records:
        game = int(row["game_index"])
        games[game].append(row)
        seeds[int(row["seed"])].add(game)
    candidates = []
    for cluster, game_ids in seeds.items():
        if cluster in excluded:
            continue
        game = min(game_ids)
        outcome = outcomes[game]
        if outcome not in ("win", "loss"):
            continue
        rows = [r for r in games[game] if r.get("agent_id") == "search"
                and r.get("move_kind") == "play" and 7 <= int(r["bag_count_before"]) <= 19]
        if not rows:
            continue
        row = min(rows, key=lambda r: (abs(int(r["bag_count_before"]) - 9), int(r["turn_index"])))
        candidates.append({"phase": "late", "outcome": outcome, "cluster": cluster, "row": row})
    candidates.sort(key=lambda x: hashlib.sha256(f"M1403|{x['cluster']}".encode()).digest())
    if len(candidates) < 12:
        raise RuntimeError(f"insufficient disjoint late clusters: {len(candidates)}")
    smoke = candidates[0]
    analysis = candidates[1:]
    return smoke, analysis, excluded

def one(item, lexicon, namespace):
    row = prior.values_for_position(item, lexicon, namespace, reps=1)
    eq = set(row["equity_root_ids"])
    best_id = row["root_ids"][row["d2_best_union_index"]]
    eq_best = max(range(len(row["equity_root_ids"])), key=lambda i: (
        row["d2_means"][row["root_ids"].index(row["equity_root_ids"][i])], -i))
    eq_best_id = row["equity_root_ids"][eq_best]
    delta = row["d2_means"][row["d2_best_union_index"]] - row["d2_means"][row["root_ids"].index(eq_best_id)]
    return {"cluster": int(item["cluster"]), "outcome": item["outcome"],
            "bag_count": int(item["row"]["bag_count_before"]),
            "outside_equity6": best_id not in eq, "omission_delta": float(delta),
            "root_count": len(row["root_ids"]), "d2_worlds": 32}

def main():
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--smoke", action="store_true"); args = parser.parse_args()
    freeze_path = EXP / ("M1403_source_freeze_smoke.json" if args.smoke else "M1403_source_freeze_analysis.json")
    import scrabble_native
    paths = [Path(__file__).resolve(), PREREG, SOURCE, M1286_RESULT, M1286_AUDIT,
             ROOT / "mitsake/scripts/m1286_audited_game_loss_decision_diagnostic.py",
             EXP / "M1127_static_exchange_opportunity_diagnostic.py",
             ROOT / "mitsake/scripts/m1280_external_view_root_error_diagnostic.py",
             ROOT / "mitsake/scripts/m1282_depth1_sampling_bias_decomposition.py",
             Path(scrabble_native.__file__).resolve(), default_lexicon_path()]
    freeze = {"experiment": "M1403", "stage": "PREINVOCATION_SOURCE_DATA_FREEZE",
              "git_head": __import__("subprocess").check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}}
    if freeze_path.exists():
        if json.loads(freeze_path.read_text(encoding="utf-8")) != freeze:
            raise RuntimeError("M1403 source/data changed after freeze")
    else:
        freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    smoke, rows, excluded = eligible_rows()
    lexicon = get_cached_lexicon(str(default_lexicon_path())); _ensure_trie(lexicon)
    if args.smoke:
        result = prior.values_for_position(smoke, lexicon, SEED_NAMESPACE ^ 0x7F000000, reps=2)
        print(json.dumps({"stage": "EXCLUDED_SMOKE", "cluster": smoke["cluster"],
                          "roots": len(result["root_ids"]), "worlds": 32}))
        return
    started = time.perf_counter()
    progress = EXP / "M1403_progress.jsonl"
    results = []
    if progress.exists():
        results = [json.loads(line) for line in progress.read_text(encoding="utf-8").splitlines() if line.strip()]
    done = {int(r["cluster"]) for r in results}
    if len(done) != len(results): raise RuntimeError("duplicate M1403 progress cluster")
    if not progress.exists(): progress.touch()
    for index, item in enumerate(rows, 1):
        if int(item["cluster"]) in done: continue
        result = one(item, lexicon, SEED_NAMESPACE)
        with progress.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(result, allow_nan=False) + "\n")
            stream.flush()
        results.append(result)
        print(f"M1403 {len(results)}/{len(rows)} cluster={result['cluster']} outcome={result['outcome']} "
              f"bag={result['bag_count']} outside={result['outside_equity6']} delta={result['omission_delta']:.2f}", flush=True)
    if {int(r["cluster"]) for r in results} != {int(r["cluster"]) for r in rows}:
        raise RuntimeError("M1403 progress does not match frozen cohort")
    cells = {label: [r for r in results if r["outcome"] == label] for label in ("loss", "win")}
    def prevalence(label):
        return sum(r["outside_equity6"] and r["omission_delta"] >= 5 for r in cells[label]) / len(cells[label])
    diff = prevalence("loss") - prevalence("win")
    # Cluster bootstrap of the continuous omission delta, stratified by observed W/L.
    rng = random.Random(BOOT_SEED); boots = []
    for _ in range(20_000):
        loss = [cells["loss"][rng.randrange(len(cells["loss"]))]["omission_delta"] for _ in cells["loss"]]
        win = [cells["win"][rng.randrange(len(cells["win"]))]["omission_delta"] for _ in cells["win"]]
        boots.append(statistics.fmean(loss) - statistics.fmean(win))
    boots.sort()
    count = sum(r["outcome"] == "loss" and r["outside_equity6"] and r["omission_delta"] >= 5 for r in results)
    payload = {"experiment": "M1403", "status": "COMPLETE_DEVELOPMENT_RECURRENCE_SCREEN",
        "excluded_m1286_clusters": sorted(excluded), "smoke_cluster": int(smoke["cluster"]),
        "clusters": len(results), "loss_clusters": len(cells["loss"]), "win_clusters": len(cells["win"]),
        "loss_omissions_ge5": count, "loss_prevalence": prevalence("loss"),
        "win_omissions_ge5": sum(r["outside_equity6"] and r["omission_delta"] >= 5 for r in cells["win"]) / len(cells["win"]),
        "loss_minus_win_prevalence": diff,
        "loss_minus_win_mean_omission_delta": statistics.fmean(r["omission_delta"] for r in cells["loss"]) - statistics.fmean(r["omission_delta"] for r in cells["win"]),
        "loss_minus_win_mean_delta_ci95": [boots[499], boots[19499]],
        "bootstrap_seed": BOOT_SEED, "bootstrap_resamples": 20000,
        "elapsed_seconds": time.perf_counter()-started, "source_freeze_sha256": sha(freeze_path),
        "rows": results,
        "advance": count >= 3 and diff >= 0.10}
    if OUTPUT.exists(): raise FileExistsError(OUTPUT)
    OUTPUT.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("clusters","loss_clusters","win_clusters","loss_omissions_ge5","loss_prevalence","win_prevalence","loss_minus_win_mean_delta_ci95","advance","elapsed_seconds")}, indent=2))

if __name__ == "__main__": main()
