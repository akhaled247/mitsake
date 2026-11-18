"""Freeze M612 development data and implementation before analysis."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-612_inputs_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    analysis = json.loads((EXP / "M-565_analysis_freeze.json").read_text(encoding="utf-8"))
    files = {
        "ai-vault-scrabble/AI_Vault/experiments/M-612_descriptor_cell_root_support_preregistration.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-612_preregistration_amendment_runtime_gate.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-612_research_diversity_slate.md",
        "ai-vault-scrabble/AI_Vault/experiments/M-565_analysis_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-565_implementation_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-565_collection_integrity.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-565_softmax_reply_policy_confirmation_results.json",
        "ai-vault-scrabble/AI_Vault/experiments/bench-external/M-565_macondo_simming_20269798_20games_turns.jsonl",
        "ai-vault-scrabble/AI_Vault/experiments/EX-262_strategic_action_abstraction_results.md",
        "mitsake/scripts/m612_descriptor_cell_root_support.py",
        "mitsake/scripts/m612_freeze_inputs.py",
        "mitsake/scripts/m565_softmax_reply_policy_confirmation.py",
        "mitsake/scrabble_engine/agents.py", "mitsake/scrabble_engine/board.py",
        "mitsake/scrabble_engine/evaluate.py", "mitsake/scrabble_engine/klv2_reader.py",
        "mitsake/scrabble_engine/moves.py", "mitsake/scrabble_engine/lexicon.py",
        "mitsake/scrabble_engine/rules.py", "mitsake/scrabble_engine/tiles.py",
        "mitsake/lexicons/nwl23.txt",
    }
    files.update(item["path"] for item in analysis["files"])
    hashes = {relative: digest(REPO / relative) for relative in sorted(files)}
    freeze = {
        "experiment_id": "M-612", "status": "FROZEN_BEFORE_DEVELOPMENT_ANALYSIS",
        "primary_family": "root candidate generation and action support",
        "secondary_families": [], "family_streak_before": 4, "family_streak_after": 1,
        "cohort": "opened M565 development cohort; 20 games",
        "turn_stream_sha256": digest(EXP / "bench-external" / "M-565_macondo_simming_20269798_20games_turns.jsonl"),
        "analysis_files": len(hashes), "sha256": hashes,
        "settings": {"candidate_cap": 12, "score_bins": 4, "leave_swing_bins": 3,
                     "coverage_bootstrap_replicates": 20000, "coverage_bootstrap_seed": 612,
                     "coverage_mean_min": 0.02, "coverage_ci_lower_min": 0.0,
                     "mean_equity_regret_max": 2.0, "p95_equity_regret_max": 8.0,
                     "mean_selector_runtime_ratio_max": 2.0},
    }
    OUTPUT.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": freeze["status"], "files": len(hashes),
                      "freeze_sha256": digest(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
