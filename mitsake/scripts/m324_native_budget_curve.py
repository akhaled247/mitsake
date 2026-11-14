"""Compare native root choices for 16/32 posterior worlds against 64 worlds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scrabble_engine.lexicon import default_lexicon_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--lexicon", default=None)
    args = parser.parse_args()
    # The 8-world result is already frozen in M-324_native_gate.json.
    import m324_native_budget_gate as gate

    reports = []
    for budget in (16, 32):
        # Run the same frozen-state gate, changing only the treatment budget.
        gate.PARTICLE_BUDGET = budget
        out = args.output_dir / f"M-324_native_gate_worlds_{budget}.json"
        report = gate.audit(args.turn_jsonl, out, args.lexicon or str(default_lexicon_path()))
        reports.append({k: v for k, v in report.items() if k != "positions"})
    aggregate = {"experiment_id": "M-324-native-budget-curve", "budgets": reports}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "M-324_native_gate_curve_summary.json").write_text(
        json.dumps(aggregate, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(aggregate, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
