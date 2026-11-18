"""Seed-free synthetic correctness report for M720 behavior-cell support."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-720_tier1_validation.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m720_behavior_cell_support import (
    behavior_cell,
    equity_top_support,
    select_behavior_cell_support,
)
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M720 Tier1 report")
    moves = [Move("play", (Placement(i, 0, chr(65 + i)),), score=50 - i)
             for i in range(20)]
    features = []
    target_cells = ((0, 0),) * 4 + ((0, 1), (0, 2), (1, 0), (1, 1),
                                  (1, 2), (2, 0), (2, 1), (2, 2)) + ((0, 0),) * 8
    for i, (exposure, leave) in enumerate(target_cells):
        row = [0.0] * 33
        row[0] = float(50 - i)
        row[10] = (-1.0 if leave == 0 else 2.0 if leave == 1 else 6.0)
        row[32] = float(exposure)
        features.append(row)
    treatment = select_behavior_cell_support(moves, features)
    control = equity_top_support(moves)
    treatment_ids = [move.placement_key() for move in treatment]
    cell_elites = [behavior_cell(features[moves.index(move)]) for move in treatment[4:]]
    assert len(treatment) == len(set(treatment_ids)) == 12
    assert treatment[:4] == tuple(moves[:4])
    assert len(set(cell_elites)) == 8
    assert control == tuple(moves[:12])

    sparse = [[*row] for row in features]
    for row in sparse:
        row[10], row[32] = 1.0, 0.0
    fallback = select_behavior_cell_support(moves, sparse)
    assert fallback == tuple(moves[:12])
    assert behavior_cell([0.0] * 10 + [5.0] + [0.0] * 21 + [2.0]) == (2, 2)

    report = {
        "experiment": "M720", "status": "SYNTHETIC_PASS_REAL_FIXTURE_PENDING", "tier": 1,
        "synthetic_moves": len(moves), "support_width": len(treatment),
        "equity_anchor_count": 4, "distinct_cell_elites": len(set(cell_elites)),
        "sparse_cell_fallback_stable": True, "descriptor_boundaries": True,
        "canonical_support_unique": True,
    }
    report["tier1_sha256"] = hashlib.sha256(
        json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
