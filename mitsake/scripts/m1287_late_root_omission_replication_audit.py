from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1284_panel_control_turns.jsonl"
M1286 = EXP / "M1286_audited_game_loss_decision_diagnostic.json"
RESULT = EXP / "M1287_late_root_omission_replication.json"
AUDIT = EXP / "M1287_late_root_omission_replication_audit.json"
RUNNER = ROOT / "mitsake" / "scripts" / "m1287_late_root_omission_replication.py"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bootstrap(rows: list[dict]) -> tuple[float, list[float]]:
    losses = [float(r["depth2_omission_delta"]) for r in rows if r["outcome"] == "loss"]
    wins = [float(r["depth2_omission_delta"]) for r in rows if r["outcome"] == "win"]
    if len(losses) != 8 or len(wins) != 8:
        raise RuntimeError("M1287 outcome balance mismatch")
    point = statistics.fmean(losses) - statistics.fmean(wins)
    rng = random.Random(128709042)
    values = sorted(
        statistics.fmean(losses[rng.randrange(8)] for _ in range(8))
        - statistics.fmean(wins[rng.randrange(8)] for _ in range(8))
        for _ in range(20_000)
    )
    return point, [values[499], values[19_499]]


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    prior = json.loads(M1286.read_text(encoding="utf-8-sig"))
    if result.get("status") != "COMPLETE_LATE_GAME_PROXY_REPLICATION":
        raise RuntimeError("M1287 completion status mismatch")
    if result["source_sha256"] != sha(SOURCE) or result["prior_result_sha256"] != sha(M1286):
        raise RuntimeError("M1287 source/prior hash mismatch")
    if result["runner_sha256"] != sha(RUNNER):
        raise RuntimeError("M1287 runner hash mismatch")
    binary = Path(result["native_binary_path"])
    if result["native_binary_sha256"] != sha(binary):
        raise RuntimeError("M1287 native hash mismatch")
    rows = result["rows"]
    clusters = list(map(int, result["selected_clusters"]))
    prior_clusters = set(map(int, prior["selected_clusters"]))
    if len(rows) != 16 or len(clusters) != 16 or len(set(clusters)) != 16:
        raise RuntimeError("M1287 16-cluster shape mismatch")
    if set(clusters) & prior_clusters or set(clusters) != {int(r["cluster"]) for r in rows}:
        raise RuntimeError("M1287 cluster disjointness/list mismatch")
    if sum(r["outcome"] == "win" for r in rows) != 8 or sum(r["outcome"] == "loss" for r in rows) != 8:
        raise RuntimeError("M1287 win/loss balance mismatch")
    outside = {"win": 0, "loss": 0}
    actual_regrets, omissions = [], []
    for row in rows:
        ids, eq_ids = row["root_ids"], row["equity_root_ids"]
        d1, d2 = row["d1_values_by_world"], row["d2_values_by_world"]
        if len(ids) < 6 or len(ids) != len(set(ids)) or len(eq_ids) != 6:
            raise RuntimeError("M1287 root support mismatch")
        if len(d1) != len(ids) or len(d2) != len(ids) or any(len(v) != 32 for v in d1 + d2):
            raise RuntimeError("M1287 world matrix shape mismatch")
        d1m, d2m = [statistics.fmean(v) for v in d1], [statistics.fmean(v) for v in d2]
        if any(abs(a - float(b)) > 1e-10 for a, b in zip(d1m, row["d1_means"], strict=True)):
            raise RuntimeError("M1287 depth1 mean mismatch")
        if any(abs(a - float(b)) > 1e-10 for a, b in zip(d2m, row["d2_means"], strict=True)):
            raise RuntimeError("M1287 depth2 mean mismatch")
        index = {key: i for i, key in enumerate(ids)}
        eq = [index[key] for key in eq_ids]
        actual = index[row["actual_root_id"]]
        full_best = max(range(len(ids)), key=lambda i: (d2m[i], -i))
        equity_best = max(eq, key=lambda i: (d2m[i], -i))
        omission = d2m[full_best] - d2m[equity_best]
        regret = d2m[full_best] - d2m[actual]
        if abs(omission - float(row["depth2_omission_delta"])) > 1e-10:
            raise RuntimeError("M1287 omission delta mismatch")
        if abs(regret - float(row["actual_d2_reference_regret"])) > 1e-10:
            raise RuntimeError("M1287 actual regret mismatch")
        is_outside = full_best not in eq
        outside[row["outcome"]] += int(is_outside)
        actual_regrets.append(regret)
        omissions.append(omission)
    point, ci = bootstrap(rows)
    if outside["win"] != int(result["outside_equity6_count_by_outcome"]["win"]):
        raise RuntimeError("M1287 win omission count mismatch")
    if outside["loss"] != int(result["outside_equity6_count_by_outcome"]["loss"]):
        raise RuntimeError("M1287 loss omission count mismatch")
    if sum(outside.values()) != int(result["outside_equity6_count"]):
        raise RuntimeError("M1287 omission count mismatch")
    if abs(statistics.fmean(omissions) - float(result["mean_omission_delta"])) > 1e-10:
        raise RuntimeError("M1287 mean omission mismatch")
    if abs(point - float(result["loss_minus_win_omission_delta"])) > 1e-10 or any(
        abs(a - float(b)) > 1e-10 for a, b in zip(ci, result["loss_minus_win_omission_delta_ci95"], strict=True)
    ):
        raise RuntimeError("M1287 stratified bootstrap mismatch")
    if abs(statistics.fmean(actual_regrets) - float(result["mean_actual_root_regret"])) > 1e-10:
        raise RuntimeError("M1287 actual regret aggregate mismatch")
    audit = {
        "experiment": "M1287", "status": "AUDIT_PASS",
        "source_hash_verified": True, "prior_hash_verified": True,
        "runner_hash_verified": True, "native_hash_verified": True,
        "unique_disjoint_clusters_verified": 16, "world_matrices_verified": 16,
        "outside_equity6_count_by_outcome": outside,
        "mean_omission_delta": statistics.fmean(omissions),
        "loss_minus_win_omission_delta": point,
        "loss_minus_win_omission_delta_ci95": ci,
        "mean_actual_root_regret": statistics.fmean(actual_regrets),
        "outcome_rows_read": 16,
        "hidden_rack_or_draw_fields_used": False,
    }
    with AUDIT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
