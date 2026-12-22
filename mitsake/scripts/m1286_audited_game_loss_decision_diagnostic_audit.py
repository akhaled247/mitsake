from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
RESULT = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
AUDIT = EXP / "M1286_audited_game_loss_decision_diagnostic_audit.json"
RUNNER = ROOT / "mitsake" / "scripts" / "m1286_audited_game_loss_decision_diagnostic.py"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bootstrap(rows: list[dict], metric: str, seed: int) -> tuple[float, list[float]]:
    rng = random.Random(seed)
    phases = ("early", "middle", "late")
    by_cell = {(phase, label): [r for r in rows if r["phase"] == phase and r["outcome"] == label]
               for phase in phases for label in ("win", "loss")}
    point = statistics.fmean(
        statistics.fmean(float(r[metric]) for r in by_cell[(phase, "loss")])
        - statistics.fmean(float(r[metric]) for r in by_cell[(phase, "win")])
        for phase in phases
    )
    values = []
    for _ in range(20_000):
        ds = []
        for phase in phases:
            samples = {}
            for label in ("loss", "win"):
                group = by_cell[(phase, label)]
                samples[label] = [group[rng.randrange(len(group))] for _ in group]
            ds.append(statistics.fmean(float(r[metric]) for r in samples["loss"])
                      - statistics.fmean(float(r[metric]) for r in samples["win"]))
        values.append(statistics.fmean(ds))
    values.sort()
    return point, [values[499], values[19_499]]


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    if result.get("status") != "COMPLETE_OUTCOME_STRATIFIED_DEVELOPMENT_DIAGNOSTIC":
        raise RuntimeError("M1286 completion status mismatch")
    if result["source_sha256"] != sha(SOURCE) or result["runner_sha256"] != sha(RUNNER):
        raise RuntimeError("M1286 source or runner hash mismatch")
    binary = Path(result["native_binary_path"])
    if result["native_binary_sha256"] != sha(binary):
        raise RuntimeError("M1286 native binary hash mismatch")
    rows = result["rows"]
    clusters = list(map(int, result["selected_clusters"]))
    if len(rows) != 12 or len(clusters) != 12 or len(set(clusters)) != 12:
        raise RuntimeError("M1286 distinct cluster count mismatch")
    if set(clusters) != {int(row["cluster"]) for row in rows}:
        raise RuntimeError("M1286 output cluster list mismatch")
    for phase in ("early", "middle", "late"):
        for outcome in ("win", "loss"):
            cell = [r for r in rows if r["phase"] == phase and r["outcome"] == outcome]
            if len(cell) != 2 or len({int(r["cluster"]) for r in cell}) != 2:
                raise RuntimeError(f"M1286 phase/outcome balance mismatch: {phase}/{outcome}")

    metrics = ("actual_d2_reference_regret", "d1_best_d2_reference_regret",
               "depth2_omission_delta", "four_trial_sampling_regret")
    recomputed_rows = []
    for row in rows:
        ids, eq_ids = row["root_ids"], row["equity_root_ids"]
        d1, d2 = row["d1_values_by_world"], row["d2_values_by_world"]
        if len(ids) < 6 or len(set(ids)) != len(ids) or len(eq_ids) != 6:
            raise RuntimeError("M1286 root pool shape mismatch")
        if len(d1) != len(ids) or len(d2) != len(ids) or any(len(v) != 32 for v in d1 + d2):
            raise RuntimeError("M1286 value matrix shape mismatch")
        if row["actual_root_id"] not in ids:
            raise RuntimeError("M1286 actual root missing from union")
        d1m = [statistics.fmean(v) for v in d1]
        d2m = [statistics.fmean(v) for v in d2]
        if any(abs(a - float(b)) > 1e-10 for a, b in zip(d1m, row["d1_means"], strict=True)):
            raise RuntimeError("M1286 D1 mean mismatch")
        if any(abs(a - float(b)) > 1e-10 for a, b in zip(d2m, row["d2_means"], strict=True)):
            raise RuntimeError("M1286 D2 mean mismatch")
        index = {key: i for i, key in enumerate(ids)}
        eq = [index[key] for key in eq_ids]
        actual = index[row["actual_root_id"]]
        full_best = max(range(len(ids)), key=lambda i: (d2m[i], -i))
        d1_best = max(eq, key=lambda i: (d1m[i], -i))
        d2_eq_best = max(eq, key=lambda i: (d2m[i], -i))
        if actual != int(row["actual_root_index"]) or full_best != int(row["d2_best_union_index"]):
            raise RuntimeError("M1286 root-index mismatch")
        gaps1 = [d1m[a] - d1m[b] for x, a in enumerate(eq) for b in eq[x + 1:]]
        gaps2 = [d2m[a] - d2m[b] for x, a in enumerate(eq) for b in eq[x + 1:]]
        corr = statistics.correlation(gaps1, gaps2) if statistics.pstdev(gaps1) and statistics.pstdev(gaps2) else 0.0
        schedule_regrets = []
        for schedule in row["four_trial_world_schedules"]:
            if len(schedule) != 4 or len(set(schedule)) != 4 or any(int(i) < 0 or int(i) >= 32 for i in schedule):
                raise RuntimeError("M1286 four-world schedule mismatch")
            estimates = [statistics.fmean(d1[i][int(j)] for j in schedule) for i in eq]
            chosen = eq[max(range(6), key=lambda k: (estimates[k], -k))]
            schedule_regrets.append(d1m[max(eq, key=lambda i: (d1m[i], -i))] - d1m[chosen])
        calculated = {
            "actual_d2_reference_regret": d2m[full_best] - d2m[actual],
            "d1_best_d2_reference_regret": d2m[full_best] - d2m[d1_best],
            "depth2_omission_delta": d2m[full_best] - d2m[d2_eq_best],
            "four_trial_sampling_regret": statistics.fmean(schedule_regrets),
        }
        if abs(corr - float(row["depth1_depth2_gap_correlation"])) > 1e-12:
            raise RuntimeError("M1286 D1/D2 gap correlation mismatch")
        if any(abs(calculated[name] - float(row[name])) > 1e-10 for name in metrics):
            raise RuntimeError("M1286 row metric mismatch")
        recomputed_rows.append({**row, **calculated})

    comparisons = {}
    for i, metric in enumerate(metrics):
        point, ci = bootstrap(recomputed_rows, metric, 128609042)
        recorded = result["loss_minus_win_stratified_by_phase"][metric]
        if abs(point - float(recorded["mean"])) > 1e-10 or any(
            abs(a - float(b)) > 1e-10 for a, b in zip(ci, recorded["ci95"], strict=True)
        ):
            raise RuntimeError(f"M1286 stratified bootstrap mismatch: {metric}")
        comparisons[metric] = {"loss_minus_win": point, "ci95": ci}
    audit = {
        "experiment": "M1286", "status": "AUDIT_PASS",
        "source_hash_verified": True, "runner_hash_verified": True, "native_hash_verified": True,
        "unique_clusters_verified": 12, "phase_outcome_cells_verified": 6,
        "world_matrices_verified": 12, "sampling_replicates_verified": 768,
        "loss_minus_win_stratified_by_phase": comparisons,
        "outcome_rows_read": 12,
        "hidden_rack_or_draw_fields_used": False,
    }
    with AUDIT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
