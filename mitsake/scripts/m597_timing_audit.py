from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ARMS = ("control", "fixed96", "capfill")
CAP_MS = 1200.0


def main() -> None:
    arms: dict[str, object] = {}
    for arm in ARMS:
        path = EXP / f"M-597_{arm}_panel.json"
        panel = json.loads(path.read_text(encoding="utf-8"))
        games = panel["games_detail"]
        native_calls = [
            float(value)
            for game in games
            for value in game.get("native_search_call_ms_by_decision", [])
        ]
        full_decisions = [
            float(value)
            for game in games
            for value in game.get("full_decision_wall_ms_by_decision", [])
        ]
        decision_lengths_match = all(
            len(game.get("native_search_call_ms_by_decision", [])) == int(game["search_decisions"])
            for game in games
        )
        q90 = sorted(native_calls)[int(0.9 * (len(native_calls) - 1))]
        arms[arm] = {
            "panel_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "games": len(games),
            "search_decisions": len(native_calls),
            "telemetry_length_matches_decision_count": decision_lengths_match,
            "native_search_call_ms_mean": statistics.mean(native_calls),
            "native_search_call_ms_median": statistics.median(native_calls),
            "native_search_call_ms_p90_nearest_rank": q90,
            "native_search_call_ms_max": max(native_calls),
            "native_calls_over_1200ms": sum(value > CAP_MS for value in native_calls),
            "max_native_call_over_cap_ms": max(max(0.0, value - CAP_MS) for value in native_calls),
            "full_decision_wall_ms_mean": statistics.mean(full_decisions),
            "full_decision_wall_ms_max": max(full_decisions),
            "full_decisions_over_1200ms": sum(value > CAP_MS for value in full_decisions),
        }

    capfill_path = EXP / "M-597_capfill_panel.json"
    capfill = json.loads(capfill_path.read_text(encoding="utf-8"))
    records = [
        record
        for game in capfill["games_detail"]
        for record in game.get("depth2_decision_budget_records", [])
    ]
    capfill_telemetry = {
        "records": len(records),
        "cap_hit_records": sum(bool(record.get("cap_hit")) for record in records),
        "single_accounted_fallback_records": sum(int(record.get("fallback_calls", 0)) == 1 for record in records),
        "total_fallback_calls": sum(int(record.get("fallback_calls", 0)) for record in records),
        "fallback_without_cap_hit": sum(
            int(record.get("fallback_calls", 0)) > 0 and not bool(record.get("cap_hit"))
            for record in records
        ),
        "maximum_fallbacks_in_one_record": max(
            (int(record.get("fallback_calls", 0)) for record in records), default=0
        ),
        "visit_ranges": [
            max(map(int, record["candidate_visits"])) - min(map(int, record["candidate_visits"]))
            for record in records
            if record.get("candidate_visits")
        ],
    }
    output = {
        "experiment_id": "M-597",
        "scope": "descriptive timing audit; no strength analysis",
        "audit_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "arms": arms,
        "capfill_candidate_budget_records": capfill_telemetry,
    }
    (EXP / "M-597_timing_audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
