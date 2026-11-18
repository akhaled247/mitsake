"""Integrity-first M731 regret analysis for one frozen split."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ENGINE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ENGINE))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fraction(row: dict) -> Fraction:
    value = Fraction(int(row["numerator"]), int(row["denominator"]))
    if float(value) != float(row["float"]):
        raise ValueError("M731 rational/float value mismatch")
    return value


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("fixture", "development", "heldout"), required=True)
    args = parser.parse_args()
    roots_path = EXP / f"M-731_{args.split}_roots.json"
    values_path = EXP / f"M-731_{args.split}_values.jsonl"
    output = EXP / f"M-731_{args.split}_analysis.json"
    if output.exists():
        raise FileExistsError("M731 analysis is one-shot")
    freeze_path = EXP / "M-731_implementation_freeze.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    freeze_body = dict(freeze)
    claimed_freeze = freeze_body.pop("freeze_sha256", None)
    actual_freeze = sha(json.dumps(freeze_body, sort_keys=True, separators=(",", ":")).encode())
    if claimed_freeze != actual_freeze or freeze.get("status") != "FROZEN_PRE_FIXTURE":
        raise ValueError("M731 source freeze failed verification")
    roots_doc = json.loads(roots_path.read_text(encoding="utf-8"))
    roots_body = dict(roots_doc)
    claimed_cohort = roots_body.pop("cohort_sha256", None)
    if claimed_cohort != sha(json.dumps(roots_body, sort_keys=True, separators=(",", ":")).encode()):
        raise ValueError("M731 cohort digest mismatch")
    if roots_doc.get("implementation_freeze_sha256") != claimed_freeze:
        raise ValueError("M731 cohort/freeze linkage mismatch")
    roots = roots_doc["roots"]
    selected = sorted(roots, key=lambda root: (
        int(root["legal_count"]), int(root["source_seed"]), int(root["turn_index"])
    ))[:(3 if args.split == "fixture" else 8)]
    rows = read_jsonl(values_path)
    if len(rows) != len(selected):
        raise ValueError("M731 result row count mismatch")
    if len({int(row["source_seed"]) for row in rows}) != len(rows):
        raise ValueError("M731 results contain duplicated source games")

    paired, details = [], []
    for index, (root, row) in enumerate(zip(selected, rows)):
        row_body = dict(row)
        claimed_row = row_body.pop("row_sha256", None)
        if claimed_row != sha(json.dumps(row_body, sort_keys=True, separators=(",", ":")).encode()):
            raise ValueError("M731 result row digest mismatch")
        if (row.get("experiment") != "M731" or row.get("split") != args.split
                or row.get("implementation_freeze_sha256") != claimed_freeze
                or row.get("root_sha256") != root["root_sha256"]
                or int(row["source_seed"]) != int(root["source_seed"])):
            raise ValueError("M731 result/root provenance mismatch")
        if int(row["action_count"]) != int(root["legal_count"]) + 1:
            raise ValueError("M731 full-play-plus-pass support mismatch")
        if int(row["bag_count"]) != 1 or not 1 <= int(row["hidden_worlds"]) <= 8:
            raise ValueError("M731 hidden-world count/phase invalid")
        if int(row["cumulative_expansions"]) > 250_000 or float(row["primary_wall_seconds"]) > 60.0:
            raise ValueError("M731 root resource cap violated")
        if args.split == "fixture" and index == 0 or args.split in ("development", "heldout") and index < 2:
            if not row.get("independent_oracle") or row["independent_oracle"].get("parity") != "PASS":
                raise ValueError("M731 preregistered independent oracle coverage missing")
        values = [fraction(action["value"]) for action in row["actions"]]
        best = max(values)
        champion = fraction(row["champion_value"])
        equity = fraction(row["equity_value"])
        champion_regret = fraction(row["champion_regret"])
        equity_regret = fraction(row["equity_regret"])
        if best - champion != champion_regret or best - equity != equity_regret:
            raise ValueError("M731 regret arithmetic mismatch")
        paired.append(float(champion_regret - equity_regret))
        details.append({"seed": int(row["source_seed"]), "turn": int(row["turn_index"]),
                        "actions": int(row["action_count"]), "hidden_worlds": int(row["hidden_worlds"]),
                        "champion_regret": float(champion_regret), "equity_regret": float(equity_regret),
                        "delta": paired[-1]})

    result = {"experiment": "M731", "split": args.split,
              "status": "INTEGRITY_PASS", "primary_family": "Search structure and endgame solving",
              "implementation_freeze_sha256": claimed_freeze,
              "roots_sha256": sha(roots_path.read_bytes()), "values_sha256": sha(values_path.read_bytes()),
              "root_count": len(rows), "champion_minus_equity_regret": paired,
              "mean_delta": float(np.mean(paired)), "root_details": details,
              "integrity": {"root_hashes": True, "value_hashes": True,
                            "full_action_support": True, "rational_arithmetic": True,
                            "independent_oracle": True}}
    if args.split == "heldout":
        rng = np.random.Generator(np.random.PCG64(73109999))
        samples = rng.integers(0, len(paired), size=(10_000, len(paired)))
        means = np.mean(np.asarray(paired)[samples], axis=1)
        result["bootstrap"] = {"seed": 73109999, "replicates": 10_000,
                                "ci95": [float(np.quantile(means, 0.025)),
                                         float(np.quantile(means, 0.975))]}
        lower, upper = result["bootstrap"]["ci95"]
        result["disposition"] = (
            "EVIDENCE_FOR_ACTIONABLE_HEADROOM" if result["mean_delta"] >= 0.50 and lower > 0
            else "EVIDENCE_AGAINST_SPECIFIC_HEADROOM" if upper <= 0
            else "INCONCLUSIVE"
        )
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "mean_delta": result["mean_delta"],
                      "disposition": result.get("disposition", "DEVELOPMENT_ONLY"),
                      "analysis_sha256": sha(output.read_bytes())}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
