"""Descriptive top-K action coverage for M632; never used for model selection."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
import m632_score_phase_policy as scorer

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def panel_paths(stage: str) -> tuple[Path, Path, Path, Path]:
    if stage == "development":
        return (EXP / "bench-external" / "M-632_development_20270803_40games.json",
                EXP / "bench-external" / "M-632_development_20270803_40games_turns.jsonl",
                EXP / "M-632_development_collection_manifest.json",
                EXP / "M-632_development_support_diagnostic.json")
    return (EXP / "bench-external" / "M-632_confirmation_20270843_20games.json",
            EXP / "bench-external" / "M-632_confirmation_20270843_20games_turns.jsonl",
            EXP / "M-632_confirmation_collection_manifest.json",
            EXP / "M-632_confirmation_support_diagnostic.json")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("development", "confirmation"):
        raise SystemExit("usage: m632_support_diagnostic.py development|confirmation")
    stage = sys.argv[1]
    panel_path, turns_path, manifest_path, output = panel_paths(stage)
    if output.exists():
        raise SystemExit(f"refusing to overwrite {output.name}")
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    games = 40 if stage == "development" else 20
    seeds = list(range(20270803, 20270843)) if stage == "development" else list(range(20270843, 20270863))
    scorer.verify_manifest(panel_path, turns_path, manifest_path, panel)
    rows, integrity = scorer.extract_legal_action_rows(turns_path, seeds, games)
    by_game: dict[int, list[dict]] = {}
    for row in rows:
        by_game.setdefault(row["game_index"], []).append(row)
    metrics = {}
    for k in (4, 8, 16):
        captured = []
        mass = []
        by_game_capture: dict[int, list[int]] = {}
        for row in rows:
            utilities = row["equities"] / 4.0
            maximum = float(np.max(utilities))
            probabilities = np.exp(utilities - maximum)
            probabilities /= probabilities.sum()
            order = np.argsort(-row["equities"], kind="stable")[:k]
            covered = int(row["chosen"] in set(int(i) for i in order))
            captured.append(covered)
            mass.append(float(probabilities[order].sum()))
            by_game_capture.setdefault(row["game_index"], []).append(covered)
        metrics[str(k)] = {
            "actual_action_coverage": float(np.mean(captured)) if captured else None,
            "mean_T4_softmax_mass_in_top_k": float(np.mean(mass)) if mass else None,
            "covered_plays": int(sum(captured)), "eligible_plays": len(captured),
            "positive_game_clusters": int(sum(np.mean(v) > 0 for v in by_game_capture.values())),
        }
    result = {"experiment_id": "M-632", "stage": stage,
              "classification": "preregistered descriptive secondary metric; not a gate or tuning signal",
              "top_k_metrics": metrics, "integrity": integrity,
              "panel_sha256": digest(panel_path), "turns_sha256": digest(turns_path),
              "collection_manifest_sha256": digest(manifest_path)}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": stage, "top_k_metrics": metrics,
                      "output_sha256": digest(output)}, indent=2))


if __name__ == "__main__":
    main()
