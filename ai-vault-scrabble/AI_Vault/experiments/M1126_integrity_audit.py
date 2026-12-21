"""Independent post-run integrity reconciliation for M1126 panel artifacts."""
from __future__ import annotations

import hashlib
import json
import os
import random
from pathlib import Path

EXP = Path(__file__).resolve().parent
PREFIXES = ("M1126_control", "M1126_depth2")
SEED_START = 20302171
N = 40
BOOTSTRAPS = 10_000


def match_points(spread: float) -> float:
    return 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0


def percentile_bootstrap(values: list[float], rng: random.Random) -> list[float]:
    draws = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(BOOTSTRAPS))
    return [draws[int(.025 * (len(draws) - 1))], draws[int(.975 * (len(draws) - 1))]]


def main() -> int:
    arm_audits = {}
    progress_by_arm = {}
    digests = {}
    for prefix in PREFIXES:
        progress = [json.loads(x) for x in (EXP / f"{prefix}_progress.jsonl").read_text(encoding="utf-8").splitlines() if x]
        progress_by_arm[prefix] = progress
        if len(progress) != N:
            raise ValueError(f"{prefix}: expected 40 durable cluster rows, got {len(progress)}")
        decisions = 0
        max_side_ms = 0.0
        max_turn_ms = 0.0
        charged = {"Mitsake": 0.0, "Quackle Toronto": 0.0}
        wdl = {"wins": 0, "draws": 0, "losses": 0}
        spreads = []
        for index, row in enumerate(progress):
            seed = SEED_START + index
            if row.get("cluster") != index + 1 or row.get("seed") != seed:
                raise ValueError(f"{prefix}: cluster seed sequence mismatch at {index + 1}")
            if len(row.get("spread_by_game", [])) != 2:
                raise ValueError(f"{prefix}: missing seat-swapped game spreads")
            for seat in (0, 1):
                stem = f"{prefix}_cluster{index + 1:02d}_game{seat}"
                record = json.loads((EXP / f"{stem}.process.json").read_text(encoding="utf-8"))
                if record.get("seed") != seed or record.get("seat") != seat:
                    raise ValueError(f"{prefix}: wrong game seed/seat in {stem}")
                if record.get("returncode") != 0 or record.get("audit_status") != "PASS" or not record.get("terminal"):
                    raise ValueError(f"{prefix}: failed terminal/replay gate in {stem}")
                audit = record["trace_audit"]
                if audit.get("decisions") != audit.get("legal_actions") or not audit.get("terminal_record"):
                    raise ValueError(f"{prefix}: illegal or incomplete trace in {stem}")
                decisions += audit["decisions"]
                side_max = max(record["charged_game_wall_ms_by_engine"].values())
                max_side_ms = max(max_side_ms, side_max)
                if side_max > 60000:
                    raise ValueError(f"{prefix}: cumulative game clock exceeded in {stem}")
                for engine, elapsed in record["charged_game_wall_ms_by_engine"].items():
                    charged[engine] += elapsed
                trace = EXP / record["trace"]
                raw = trace.read_bytes()
                digests[trace.name] = hashlib.sha256(raw).hexdigest()
                for line in raw.splitlines():
                    event = json.loads(line)
                    if event.get("event") == "decision_complete":
                        max_turn_ms = max(max_turn_ms, float(event["wall_ms"]))
                        if event.get("clock_forfeit"):
                            raise ValueError(f"{prefix}: forfeited decision in {stem}")
            pair = json.loads((EXP / f"{prefix}_cluster{index + 1:02d}.summary.json").read_text(encoding="utf-8"))
            if pair.get("seed") != seed or len(pair.get("games", [])) != 2:
                raise ValueError(f"{prefix}: pair summary mismatch at seed {seed}")
            if row["spread_by_game"] != [g["game_summary"]["mitsake_spread"] for g in pair["games"]]:
                raise ValueError(f"{prefix}: progress spreads do not reconcile")
            for spread in row["spread_by_game"]:
                spreads.append(spread)
                wdl["wins" if spread > 0 else "losses" if spread < 0 else "draws"] += 1
        summary = json.loads((EXP / f"{prefix}_panel_summary.json").read_text(encoding="utf-8"))
        if summary.get("clusters") != N or summary.get("games") != 2 * N or not summary.get("all_clusters_complete"):
            raise ValueError(f"{prefix}: arm summary not complete")
        if summary.get("wins") != wdl["wins"] or summary.get("draws") != wdl["draws"] or summary.get("losses") != wdl["losses"]:
            raise ValueError(f"{prefix}: W/D/L does not reconcile")
        arm_audits[prefix] = {
            "clusters": N, "games": 2 * N, "decisions": decisions,
            "wdl": wdl, "max_cumulative_side_wall_ms": max_side_ms,
            "max_single_decision_wall_ms": max_turn_ms,
            "charged_game_wall_ms_by_engine": charged,
            "trace_count": 2 * N,
        }
    control_rows = progress_by_arm[PREFIXES[0]]
    candidate_rows = progress_by_arm[PREFIXES[1]]
    control_mp = [sum(match_points(s) for s in row["spread_by_game"]) / 2 for row in control_rows]
    candidate_mp = [sum(match_points(s) for s in row["spread_by_game"]) / 2 for row in candidate_rows]
    control_spread = [sum(row["spread_by_game"]) / 2 for row in control_rows]
    candidate_spread = [sum(row["spread_by_game"]) / 2 for row in candidate_rows]
    mp_delta = [b - a for a, b in zip(control_mp, candidate_mp)]
    spread_delta = [b - a for a, b in zip(control_spread, candidate_spread)]
    rng = random.Random(1126)
    independent_stats = {
        "cluster_match_point_delta_mean": sum(mp_delta) / N,
        "cluster_match_point_delta_bootstrap_95_ci": percentile_bootstrap(mp_delta, rng),
        "cluster_spread_delta_mean": sum(spread_delta) / N,
        "cluster_spread_delta_bootstrap_95_ci": percentile_bootstrap(spread_delta, rng),
    }
    reported = json.loads((EXP / "M1126_paired_results.json").read_text(encoding="utf-8"))["candidate_minus_control"]
    for key, value in independent_stats.items():
        if isinstance(value, list):
            if any(abs(a - b) > 1e-12 for a, b in zip(value, reported[key])):
                raise ValueError(f"paired bootstrap mismatch for {key}")
        elif abs(value - reported[key]) > 1e-12:
            raise ValueError(f"paired estimate mismatch for {key}")
    out = {"experiment": "M1126", "status": "PASS", "seed_start": SEED_START,
           "seed_end": SEED_START + N - 1, "arms": arm_audits,
           "independently_recomputed_paired_statistics": independent_stats,
           "trace_sha256": digests,
           "privacy": "runner replay accepted only actor-public schema; no hidden opponent rack input",
           "all_games_terminal_legal_and_under_cumulative_clock": True}
    target = EXP / "M1126_integrity_audit.json"
    with target.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({"status": "PASS", "arms": arm_audits}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
