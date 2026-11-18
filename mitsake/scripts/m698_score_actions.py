"""Exact M698 root-action values and independent physical-world checks."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
from fractions import Fraction

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import get_cached_lexicon  # noqa: E402
from scrabble_engine.m675_exact_search import (  # noqa: E402
    SearchBudget, _legal_actions, clairvoyant_value,
    public_state_to_template, worlds_from_public_state,
)
from scrabble_engine.m681_oracle import fixed_action_value as physical_oracle  # noqa: E402
from scrabble_engine.m698_search_audit import action_values_from_public_root  # noqa: E402

CAP = {"max_expansions": 250_000, "max_seconds": 60.0,
       "max_rss_bytes": 2 * 1024**3}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _action_key(record: dict) -> tuple:
    return (record["kind"], tuple(tuple(item) for item in record["placements"]),
            tuple(record.get("exchange", ())))


def _move_key(move) -> tuple:
    return (move.kind, tuple((p.row, p.col, p.letter, bool(p.is_blank))
            for p in move.placements), tuple(move.exchange))


def _fraction(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator,
            "spread": float(value)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), required=True)
    args = parser.parse_args()
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    base_implementation_path = exp / "M-698_implementation_freeze.json"
    policy_freeze_path = exp / "M-698_implementation_freeze_amendment_01.json"
    if not policy_freeze_path.exists():
        policy_freeze_path = base_implementation_path
    newest_execution_freeze = exp / "M-698_oracle_freeze_amendment_03.json"
    execution_freeze_path = (
        newest_execution_freeze if newest_execution_freeze.exists()
        else exp / "M-698_oracle_freeze_amendment_02.json"
    )
    if not execution_freeze_path.exists():
        execution_freeze_path = policy_freeze_path
    cohort_path = exp / f"M-698_{args.split}_cohort_freeze.json"
    actions_path = exp / f"M-698_{args.split}_agent_actions.json"
    out = exp / f"M-698_{args.split}_exact_values.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite exact-value artifact: {out}")

    implementation = json.loads(policy_freeze_path.read_text(encoding="utf-8"))
    execution_freeze = json.loads(execution_freeze_path.read_text(encoding="utf-8"))
    base_implementation = json.loads(base_implementation_path.read_text(encoding="utf-8"))
    for item in execution_freeze["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            raise SystemExit(f"implementation source changed: {item['path']}")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    actions = json.loads(actions_path.read_text(encoding="utf-8"))
    cohort_expected_freeze = (
        _sha(base_implementation_path)
        if args.split == "development" and policy_freeze_path != base_implementation_path
        else _sha(policy_freeze_path)
    )
    if cohort["implementation_freeze_sha256"] != cohort_expected_freeze:
        raise SystemExit("cohort freeze belongs to another implementation")
    if actions["cohort_freeze_sha256"] != _sha(cohort_path):
        raise SystemExit("agent actions belong to another public cohort")
    if actions.get("hidden_racks_bag_order_or_oracle_values_used") is not False:
        raise SystemExit("agent action artifact was not produced label-blind")
    action_rows = {row["root_id_sha256"]: row for row in actions["roots"]}
    lexicon = get_cached_lexicon(
        implementation.get("lexicon_path", base_implementation["lexicon_path"])
    )
    completed = []
    failures = []
    for frozen_root in cohort["selected_roots"]:
        root_id = hashlib.sha256(
            json.dumps(frozen_root["public_root"], sort_keys=True,
                       separators=(",", ":")).encode()
        ).hexdigest()
        action_row = action_rows.get(root_id)
        if action_row is None:
            failures.append({"root_id_sha256": root_id, "status": "MISSING_AGENT_ACTIONS"})
            continue
        template = public_state_to_template(frozen_root["public_root"], lexicon)
        root_player = int(frozen_root["public_root"]["player"])
        started = time.monotonic()
        budget = SearchBudget(**CAP)
        try:
            all_values = action_values_from_public_root(
                template, root_player=root_player, budget=budget
            )
            value_by_key = {_move_key(move): value for move, value in all_values}
            selected_moves = []
            for arm in action_row["arms"]:
                key = _action_key(arm["action"])
                if key not in value_by_key:
                    raise ValueError("frozen SearchAgent action absent from exact legal support")
                selected_moves.append((arm, key, value_by_key[key]))
            if len(selected_moves) != 2:
                raise ValueError("expected exactly two frozen SearchAgent actions")

            worlds = worlds_from_public_state(template, root_player=root_player)
            crosschecks = []
            checked = set()
            for arm, key, value in selected_moves:
                if key in checked:
                    continue
                checked.add(key)
                move = next(move for move, _ in all_values if _move_key(move) == key)
                physical = physical_oracle(
                    template, root_player=root_player, first_action=move,
                    second_policy="optimal-information",
                    budget=SearchBudget(started=budget.started, **CAP),
                )
                if physical != value:
                    raise AssertionError("M675 weighted oracle disagrees with M681 physical-index oracle")
                crosschecks.append({"action": _action_record(arm["action"]),
                                    "value": _fraction(physical), "matched": True})
            clairvoyant_budget = SearchBudget(started=budget.started, **CAP)
            clairvoyant = clairvoyant_value(
                worlds, root_player=root_player, root_decisions=2,
                budget=clairvoyant_budget,
            )
            best_value = max(value for _, value in all_values)
            if clairvoyant < best_value:
                raise AssertionError("clairvoyant diagnostic fell below the constrained oracle")
            values_serialized = [
                {"action": {
                    "kind": move.kind,
                    "placements": [[p.row, p.col, p.letter, bool(p.is_blank)]
                                   for p in move.placements],
                    "exchange": list(move.exchange), "score": move.score,
                }, "value": _fraction(value)}
                for move, value in all_values
            ]
            completed.append({
                "root_id_sha256": root_id,
                "source_seed": frozen_root["source_seed"],
                "turn_index": frozen_root["turn_index"],
                "legal_action_count": len(all_values),
                "selected_actions": [
                    {"depth": arm["depth"], "action": arm["action"],
                     "exact_value": _fraction(value),
                     "regret": _fraction(best_value - value)}
                    for arm, _, value in selected_moves
                ],
                "oracle_best_value": _fraction(best_value),
                "oracle_best_actions": [
                    {"kind": move.kind,
                     "placements": [[p.row, p.col, p.letter, bool(p.is_blank)]
                                    for p in move.placements],
                     "exchange": list(move.exchange)}
                    for move, value in all_values if value == best_value
                ],
                "clairvoyant_value": _fraction(clairvoyant),
                "clairvoyant_gap": _fraction(clairvoyant - best_value),
                "independent_physical_oracle_crosschecks": crosschecks,
                "expansions": budget.expansions,
                "wall_seconds": time.monotonic() - started,
                "rss_limit_bytes": CAP["max_rss_bytes"],
                "exact_action_values": values_serialized,
            })
        except (TimeoutError, MemoryError, AssertionError, ValueError, RuntimeError) as exc:
            failures.append({
                "root_id_sha256": root_id,
                "source_seed": frozen_root["source_seed"],
                "turn_index": frozen_root["turn_index"],
                "status": "ROOT_TREE_INFEASIBLE",
                "exception": type(exc).__name__,
                "message": str(exc),
                "expansions": budget.expansions,
                "wall_seconds": time.monotonic() - started,
            })

    result = {
        "experiment": "M698",
        "split": args.split,
        "implementation_freeze_sha256": _sha(implementation_path),
        "cohort_freeze_sha256": _sha(cohort_path),
        "agent_actions_sha256": _sha(actions_path),
        "exact_caps": CAP,
        "complete_root_count": len(completed),
        "infeasible_root_count": len(failures),
        "status": "EXACT_VALUES_COMPLETE" if not failures else "SPLIT_HAS_ROOT_FEASIBILITY_FAILURES",
        "completed_roots": completed,
        "failed_roots": failures,
    }
    result["results_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "complete_roots": len(completed),
                      "failed_roots": len(failures),
                      "failures": failures}, indent=2))
    required = 6 if args.split == "development" else 8
    if len(completed) < required:
        raise SystemExit(f"M698 {args.split} exact cohort infeasible: {len(completed)} < {required}")


def _action_record(action: dict) -> dict:
    return {"kind": action["kind"], "placements": action["placements"],
            "exchange": action.get("exchange", [])}


if __name__ == "__main__":
    main()
