"""Frozen M622 bounded MTD(f) feasibility comparison on M621 dev states."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

import m621_policy_portfolio_state_discovery as m621
from scrabble_engine.native_bridge import native_solve_exact_bounded_diagnostic

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = VAULT / "M-621_position_cohort.json"
AUDIT = VAULT / "M-621_cohort_integrity_audit.json"
PREREG = VAULT / "M-622_mtdf_preregistration.md"
SOURCE_AUDIT = VAULT / "M-622_external_search_audit.md"
FREEZE = VAULT / "M-622_implementation_freeze.json"
RESULTS = VAULT / "M-622_mtdf_bounded_search_results.json"
STATE_IDS = ("m621-dev-002", "m621-dev-005", "m621-dev-007", "m621-dev-008")
SOURCE_PATHS = (
    ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
    ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
    ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
    ROOT / "mitsake" / "scripts" / "m622_mtdf_bounded_search.py",
    ROOT / "mitsake" / "scrabble_native" / "Cargo.toml",
    ROOT / "mitsake" / "scrabble_native" / "Cargo.lock",
)
TIME_BUDGET_MS = 6000


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def json_write(path: Path, payload: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def load_dev_states(lex) -> dict:
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    records = {row["state_id"]: row for row in cohort["development"] if row["state_id"] in STATE_IDS}
    if set(records) != set(STATE_IDS):
        raise RuntimeError("the preregistered development state set is incomplete")
    games = {}
    for state_id in STATE_IDS:
        record = records[state_id]
        game, legal_count = m621.validate(record, lex)
        if legal_count > 32 or game.bag or not 7 <= sum(map(len, game.racks)) <= 10:
            raise RuntimeError(f"state eligibility failed for {state_id}")
        games[state_id] = (record, game)
    return games


def runtime_manifest(games, native_module) -> dict:
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    return {
        "experiment_id": "M-622",
        "status": "FROZEN_BEFORE_OUTCOMES",
        "primary_family": "Search structure and endgame solving",
        "treatment": "MTD(f), root mode 14, initial guess 0, shared per-call TT",
        "baseline": "full-window bounded exact alpha-beta, root mode 0",
        "states": {
            state_id: {
                "identity_sha256": record["identity_sha256"],
                "state_payload_sha256": sha_bytes(json.dumps(record["state"], sort_keys=True, separators=(",", ":")).encode()),
                "development_cell": record["cell"],
                "legal_plays": len(m621.generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon)),
            }
            for state_id, (record, game) in games.items()
        },
        "cohort_sha256": sha_file(COHORT),
        "cohort_integrity_audit_sha256": sha_file(AUDIT),
        "cohort_integrity_status": audit["status"],
        "preregistration_sha256": sha_file(PREREG),
        "external_search_audit_sha256": sha_file(SOURCE_AUDIT),
        "source_sha256": {str(path.relative_to(ROOT)): sha_file(path) for path in SOURCE_PATHS},
        "native_extension_path": str(Path(native_module.__file__).resolve()),
        "native_extension_sha256": sha_file(Path(native_module.__file__).resolve()),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "time_budget_ms_per_call": TIME_BUDGET_MS,
        "repetitions_per_state_arm": 2,
        "call_order": "per state: baseline-treatment, treatment-baseline",
        "correctness_fixtures": [
            "cargo test mtdf_matches_oracle_for_maximizing_and_forced_terminal_root --lib",
            "cargo test exact_root_minimizes_when_requested_perspective_is_not_to_move --lib",
        ],
        "maximum_timed_solver_seconds": 96,
        "heldout_read_or_search": False,
    }


def legal_move(game, move) -> bool:
    if move.kind == "pass":
        return True
    actual = tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))
    for candidate in m621.generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon):
        expected = tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in candidate.placements))
        if actual == expected and move.direction == candidate.direction and move.score == candidate.score:
            return True
    return False


def run(games, lex) -> dict:
    rows = []
    start = time.perf_counter()
    for state_id in STATE_IDS:
        record, game = games[state_id]
        for repetition, arms in enumerate((("baseline", "mtdf"), ("mtdf", "baseline")), start=1):
            for arm in arms:
                root_order = 0 if arm == "baseline" else 14
                result, complete, elapsed_ms, work = native_solve_exact_bounded_diagnostic(
                    game,
                    time_budget_ms=TIME_BUDGET_MS,
                    root_player=game.turn,
                    max_rack_tiles=10,
                    preserve_completed_root_action=False,
                    root_order=root_order,
                )
                rows.append({
                    "state_id": state_id,
                    "identity_sha256": record["identity_sha256"],
                    "repetition": repetition,
                    "arm": arm,
                    "root_order": root_order,
                    "complete": bool(complete),
                    "score_diff": result.score_diff if complete else None,
                    "legal_action": legal_move(game, result.move),
                    "action": m621.move_id(result.move),
                    "nodes": result.nodes,
                    "elapsed_ms": elapsed_ms,
                    "mtdf_passes": work["mtdf_passes"],
                    "generated_actions": work["generated_actions"],
                })
    by_state = {}
    for state_id in STATE_IDS:
        pair = [row for row in rows if row["state_id"] == state_id]
        baseline = [row for row in pair if row["arm"] == "baseline"]
        treatment = [row for row in pair if row["arm"] == "mtdf"]
        completed_values = [row["score_diff"] for row in pair if row["complete"]]
        by_state[state_id] = {
            "baseline_completions": sum(row["complete"] for row in baseline),
            "mtdf_completions": sum(row["complete"] for row in treatment),
            "completed_values_agree": len(set(completed_values)) <= 1,
        }
    baseline_total = sum(row["complete"] for row in rows if row["arm"] == "baseline")
    treatment_total = sum(row["complete"] for row in rows if row["arm"] == "mtdf")
    correctness_ok = all(row["legal_action"] for row in rows)
    value_parity = all(state["completed_values_agree"] for state in by_state.values())
    if not correctness_ok or not value_parity:
        status = "CORRECTNESS_OR_PARITY_FAILURE"
    elif treatment_total - baseline_total >= 2:
        status = "MECHANISM_GATE_PASSED_FEASIBILITY_ONLY"
    elif baseline_total < 2 and treatment_total < 2:
        status = "LOW_INFORMATION_NO_COMPLETIONS"
    else:
        status = "REGISTERED_THROUGHPUT_HYPOTHESIS_FAILED"
    return {
        "experiment_id": "M-622",
        "status": status,
        "elapsed_seconds": time.perf_counter() - start,
        "baseline_completions": baseline_total,
        "mtdf_completions": treatment_total,
        "completion_difference_mtdf_minus_baseline": treatment_total - baseline_total,
        "all_actions_legal": correctness_ok,
        "completed_values_agree_within_state": value_parity,
        "state_summary": by_state,
        "calls": rows,
        "heldout_read_or_search": False,
        "strength_inference": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("freeze", "run"))
    args = parser.parse_args()
    import scrabble_native

    lex_path = ROOT / "mitsake" / "lexicons" / "nwl23.txt"
    lex = m621.get_cached_lexicon(str(lex_path.resolve()))
    games = load_dev_states(lex)
    manifest = runtime_manifest(games, scrabble_native)
    if args.mode == "freeze":
        json_write(FREEZE, manifest)
        print(json.dumps({"status": manifest["status"], "freeze": str(FREEZE), "states": list(games)}))
        return
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if manifest != frozen:
        raise RuntimeError("implementation/runtime/data freeze mismatch; no outcomes collected")
    results = run(games, lex)
    results["implementation_freeze_sha256"] = sha_file(FREEZE)
    results["runner_sha256"] = sha_file(Path(__file__))
    json_write(RESULTS, results)
    print(json.dumps({key: value for key, value in results.items() if key != "calls"}, indent=2))


if __name__ == "__main__":
    main()
