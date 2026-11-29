"""Audit M759 protocol, seed pairing, root budgets, and worker telemetry."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXPERIMENTS / "M-759_data"
CELLS = (
    ("uniform_fixed12", 20297198),
    ("paired_fixed12", 20297198),
    ("paired_fixed12", 20297199),
    ("uniform_fixed12", 20297199),
)


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    audit = {
        "experiment_id": "M-759",
        "status": "PASS",
        "transport_integrity": "PASS",
        "cells": [],
        "paired_initial_state_match": {},
        "same_first_search_opening_roots": {},
        "checks": {},
    }
    panels = {}
    for arm, seed in CELLS:
        folder = DATA / arm / str(seed)
        process = _read(folder / "process_record.json")
        panel = _read(folder / "panel.json")
        turns = [json.loads(line) for line in (folder / "turns.jsonl").read_text(encoding="utf-8").splitlines()]
        diagnostics = panel["search_diagnostics"]
        budget_records = [
            record
            for game in panel.get("games_detail", [])
            for record in game.get("depth2_decision_budget_records", [])
        ]
        errors = []
        expected_allocator = "parallel_uniform_fixed12" if arm == "uniform_fixed12" else "parallel_paired_sequential_halving"
        if process.get("status") != "COMPLETE" or process.get("exit_code") != 0:
            errors.append("collector status")
        if len(panel.get("games_detail", [])) != 2 or panel.get("truncated_games") != 0:
            errors.append("game completion")
        if panel.get("experiment_id") != "M-759" or panel.get("search_parallel_rollouts") is not True:
            errors.append("panel configuration")
        if panel.get("search_depth2_allocator") != expected_allocator:
            errors.append("allocator")
        if not process.get("collector_cpu_measurement_valid") or not process.get("macondo_helper_cpu_measurement_valid"):
            errors.append("process CPU coverage")
        if process.get("macondo_helper_process_count_observed") != process.get("macondo_helper_calls_expected_from_trace"):
            errors.append("helper process coverage")
        if not turns or len(turns) != process.get("turn_trace_rows"):
            errors.append("turn trace")
        if len(diagnostics.get("parallel_worker_jobs_total", [])) != 16:
            errors.append("worker telemetry width")

        full = fallback = scheduled = peak = 0
        worker_jobs = [0] * 16
        root_visits = [0] * 12
        active = inactive = 0
        for record in budget_records:
            ids = record.get("root_ids", [])
            visits = record.get("candidate_visits", [])
            roots = record.get("parallel_root_visits", [])
            jobs = record.get("parallel_worker_jobs", [])
            is_active = len(ids) == 12
            if record.get("allocator_active") is not is_active:
                errors.append("active marker")
            if len(visits) != len(ids) or len(roots) != len(ids):
                errors.append("root telemetry width")
            if is_active:
                active += 1
                if sum(visits) != 96 or sum(roots) != 96 or record.get("requested_calls") != 96:
                    errors.append("active 96-call budget")
                if record.get("completed_full_calls", 0) + record.get("fallback_calls", 0) != 96:
                    errors.append("full/fallback accounting")
                if len(jobs) != 16 or sum(jobs) != record.get("completed_full_calls", 0):
                    errors.append("active worker accounting")
                if record.get("parallel_root_peak_in_flight") != 16:
                    errors.append("active worker peak")
            else:
                inactive += 1
                if any(visits) or any(roots) or record.get("requested_calls") != 0:
                    errors.append("inactive scheduled work")
                if record.get("completed_full_calls", 0) or record.get("fallback_calls", 0):
                    errors.append("inactive evaluations")
                if len(jobs) != 16 or any(jobs) or record.get("parallel_root_peak_in_flight") != 0:
                    errors.append("inactive worker accounting")
            full += int(record.get("completed_full_calls", 0))
            fallback += int(record.get("fallback_calls", 0))
            scheduled += int(record.get("requested_calls", 0))
            peak = max(peak, int(record.get("parallel_root_peak_in_flight", 0)))
            for index, value in enumerate(jobs[:16]):
                worker_jobs[index] += int(value)
            for index, value in enumerate(roots[:12]):
                root_visits[index] += int(value)

        if full != diagnostics.get("depth2_trials_full_total"):
            errors.append("full-call aggregate reconciliation")
        if fallback != diagnostics.get("depth2_trials_fallback_depth1_total"):
            errors.append("fallback aggregate reconciliation")
        if worker_jobs != diagnostics.get("parallel_worker_jobs_total"):
            errors.append("16-worker aggregate reconciliation")
        if sum(worker_jobs) != diagnostics.get("parallel_jobs_completed_total"):
            errors.append("worker total reconciliation")
        if root_visits != diagnostics.get("parallel_root_visits_total"):
            errors.append("root visit aggregate reconciliation")
        if peak != diagnostics.get("parallel_root_peak_in_flight_max"):
            errors.append("peak worker reconciliation")
        audit["cells"].append({
            "arm": arm,
            "seed": seed,
            "pass": not errors,
            "decision_budget_records": len(budget_records),
            "active_decisions": active,
            "inactive_decisions": inactive,
            "scheduled_evaluations": scheduled,
            "full_evaluations": full,
            "fallback_evaluations": fallback,
            "worker_slots": len(diagnostics.get("parallel_worker_jobs_total", [])),
            "collector_cpu_valid": process.get("collector_cpu_measurement_valid"),
            "helper_cpu_valid": process.get("macondo_helper_cpu_measurement_valid"),
            "errors": errors,
        })
        panels[(arm, seed)] = (panel, turns)

    for seed in (20297198, 20297199):
        initial = {}
        first_roots = {}
        for arm in ("uniform_fixed12", "paired_fixed12"):
            panel, turns = panels[(arm, seed)]
            first_rows = {}
            for row in turns:
                first_rows.setdefault(row["game_index"], row)
            initial[arm] = {
                index: {
                    key: row.get(key)
                    for key in (
                        "initial_search_rack_fingerprint",
                        "initial_opponent_rack_fingerprint",
                        "initial_remaining_bag_fingerprint",
                    )
                }
                for index, row in first_rows.items()
            }
            # Game 0 starts with Mitsake on the common initial board. Game 1
            # starts with Macondo; its opening can diverge before Mitsake acts.
            first_roots[arm] = {
                game.get("index"): game.get("depth2_decision_budget_records", [{}])[0].get("root_ids", [])
                for game in panel.get("games_detail", [])
                if game.get("index") == 0 and game.get("depth2_decision_budget_records")
            }
        audit["paired_initial_state_match"][str(seed)] = (
            initial["uniform_fixed12"] == initial["paired_fixed12"]
            and len(initial["uniform_fixed12"]) == 2
            and all(all(values.values()) for values in initial["uniform_fixed12"].values())
        )
        audit["same_first_search_opening_roots"][str(seed)] = (
            first_roots["uniform_fixed12"] == first_roots["paired_fixed12"]
            and bool(first_roots["uniform_fixed12"].get(0))
        )

    audit["checks"] = {
        "all_cells_protocol_and_telemetry": all(cell["pass"] for cell in audit["cells"]),
        "paired_initial_state_fingerprints": all(audit["paired_initial_state_match"].values()),
        "first_search_opening_root_ids_match": all(audit["same_first_search_opening_roots"].values()),
    }
    if not all(audit["checks"].values()):
        audit["status"] = "FAIL"
    output = EXPERIMENTS / "M-759_integrity_audit.json"
    output.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": audit["status"], "checks": audit["checks"], "cells": audit["cells"]}, indent=2))
    return 0 if audit["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
