"""Read-only M649 per-agent wall-time audit; writes a derived summary artifact."""

from __future__ import annotations

import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXPERIMENTS / "M-652_per_agent_wall_audit.json"


def main() -> None:
    arms: dict[str, object] = {}
    for arm in ("control", "treatment"):
        stem = f"M-649_{arm}_panel"
        panel = json.loads((EXPERIMENTS / f"{stem}.json").read_text(encoding="utf-8"))
        turns = [
            json.loads(line)
            for line in (EXPERIMENTS / f"{stem}.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        summaries = {}
        for agent in sorted({str(row["agent_id"]) for row in turns}):
            values = [
                float(row["decision_elapsed_ms"])
                for row in turns
                if str(row["agent_id"]) == agent
            ]
            summaries[agent] = {
                "decisions": len(values),
                "wall_ms_sum": round(sum(values), 3),
                "wall_ms_median": round(statistics.median(values), 3),
                "wall_ms_max": round(max(values), 3),
                "decisions_over_1200ms": sum(value > 1200.0 for value in values),
                "decisions_over_24000ms": sum(value > 24000.0 for value in values),
            }
        all_decision_wall = sum(
            float(row["decision_elapsed_ms"]) for row in turns
        ) / 1000.0
        game_wall = sum(float(game["wall_seconds"]) for game in panel["games_detail"])
        arms[arm] = {
            "panel_games": int(panel["games"]),
            "panel_wall_seconds": float(panel["total_wall_seconds"]),
            "sum_game_wall_seconds": round(game_wall, 6),
            "sum_observed_decision_wall_seconds": round(all_decision_wall, 6),
            "residual_game_wall_seconds": round(game_wall - all_decision_wall, 6),
            "search_depth2_cap_ms": float(panel["search_rollout_depth_ms_cap"]),
            "search_parallel_rollouts": bool(panel["search_parallel_rollouts"]),
            "search_parallel_root_movegen": bool(panel["search_parallel_root_movegen"]),
            "search_parallel_root_policy": str(panel["search_parallel_root_policy"]),
            "agents": summaries,
        }
    result = {
        "audit": "M-652 read-only M649 per-agent wall-time audit",
        "inputs": [
            "M-649_control_panel.json",
            "M-649_control_panel.jsonl",
            "M-649_treatment_panel.json",
            "M-649_treatment_panel.jsonl",
        ],
        "method": "Decision wall is turn-observer decision_elapsed_ms; game residual is sum game wall less sum observed decision wall. No CPU time is present in the inputs.",
        "arms": arms,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
