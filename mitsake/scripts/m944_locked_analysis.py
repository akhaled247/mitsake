"""Integrity-first analysis for M944's production legacy depth-2 toggle."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-944"
FREEZE = EXP / "source_freeze.json"
RAW = EXP / "data/paired_positions.json"
LOCK = EXP / "analysis_input_lock.json"
RESULT = EXP / "analysis.json"
FAILURE = EXP / "integrity_failure.json"
SEEDS = list(range(9441001, 9441101))
FROZEN_PATHS = {
    "diagnostic_script": ROOT / "mitsake/scripts/m944_terminal_search_diagnostic.py",
    "analysis_script": ROOT / "mitsake/scripts/m944_locked_analysis.py",
    "correctness_test": ROOT / "mitsake/tests/test_m944_legacy_terminal_diagnostic.py",
    "search_rs": ROOT / "mitsake/scrabble_native/src/search.rs",
    "lib_rs": ROOT / "mitsake/scrabble_native/src/lib.rs",
    "cargo_manifest": ROOT / "mitsake/scrabble_native/Cargo.toml",
    "cargo_lock": ROOT / "mitsake/scrabble_native/Cargo.lock",
    "preregistration": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-944_terminal_search_diagnostic_preregistration.md",
    "m943_closeout": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-943/interruption_closure.json",
    "game": ROOT / "mitsake/scrabble_engine/game.py",
    "agents": ROOT / "mitsake/scrabble_engine/agents.py",
    "moves": ROOT / "mitsake/scrabble_engine/moves.py",
    "native_bridge": ROOT / "mitsake/scrabble_engine/native_bridge.py",
    "board": ROOT / "mitsake/scrabble_engine/board.py",
    "rules": ROOT / "mitsake/scrabble_engine/rules.py",
    "lexicon_source": ROOT / "mitsake/scrabble_engine/lexicon.py",
    "lexicon": ROOT / "mitsake/lexicons/nwl23.txt",
    "m936_note": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-936_bagless_root_playout_correction.md",
    "native_extension": ROOT / ".venv/lib/python3.12/site-packages/scrabble_native/scrabble_native.cpython-312-x86_64-linux-gnu.so",
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def freeze_inputs() -> dict:
    if LOCK.exists() or RESULT.exists() or FAILURE.exists():
        raise RuntimeError("M944 lock/result already exists")
    if not FREEZE.is_file() or not RAW.is_file():
        raise RuntimeError("M944 source freeze and completed raw diagnostic are required")
    lock = {"experiment_id": "M-944", "analysis_script_sha256": sha(Path(__file__).resolve()),
            "source_freeze_sha256": sha(FREEZE), "raw_output_sha256": sha(RAW),
            "outcomes_opened": False}
    LOCK.write_text(json.dumps(lock, indent=2) + "\n")
    return lock


def load_locked() -> tuple[dict, dict]:
    lock = json.loads(LOCK.read_text())
    if (lock.get("analysis_script_sha256") != sha(Path(__file__).resolve())
            or lock.get("source_freeze_sha256") != sha(FREEZE)
            or lock.get("raw_output_sha256") != sha(RAW)):
        raise RuntimeError("M944 analysis code, freeze, or raw data changed after lock")
    frozen = json.loads(FREEZE.read_text())
    if frozen.get("status") != "FROZEN_NOT_INVOKED" or frozen["files_sha256"].keys() != FROZEN_PATHS.keys():
        raise RuntimeError("M944 source-freeze role/status mismatch")
    for role, path in FROZEN_PATHS.items():
        if sha(path) != frozen["files_sha256"][role]:
            raise RuntimeError(f"M944 frozen input changed: {role}")
    return frozen, json.loads(RAW.read_text())


def validate(frozen: dict, data: dict) -> tuple[list[str], dict]:
    issues: list[str] = []
    if data.get("experiment_id") != "M-944" or data.get("status") != "complete":
        issues.append("run is incomplete or mislabeled")
    if data.get("games_complete") != 100 or data.get("seeds") != SEEDS or data.get("incomplete_seeds"):
        issues.append("game count or seed list mismatch")
    expected_ext = frozen["native_extension_sha256"]
    if data.get("native_extension_sha256") != expected_ext:
        issues.append("loaded extension hash mismatch")
    if data.get("script_sha256") != frozen["files_sha256"]["diagnostic_script"]:
        issues.append("run script hash mismatch")
    rows = data.get("states", [])
    by_id = {row.get("state_id"): row for row in rows}
    if len(by_id) != len(rows):
        issues.append("duplicate state IDs")
    if len(rows) < 20:
        issues.append("fewer than 20 reachable paired outplay states")
    checks = {"states": len(rows), "legal_action_rows": 0, "outplay_rows": 0,
              "terminal_oracle_exact": 0, "nonoutplay_rows": 0, "nonoutplay_unchanged": 0}
    if not issues:
        for row in rows:
            n = len(row.get("action_ids", []))
            if not (n == len(row.get("scores", [])) == len(row.get("outplay", []))
                    == len(row.get("control_values", [])) == len(row.get("treatment_values", []))):
                issues.append(f"{row['state_id']}: action vector length mismatch")
                break
            if len(set(row["action_ids"])) != n:
                issues.append(f"{row['state_id']}: duplicate legal action IDs")
                break
            if sum(row["outplay"]) != row.get("outplay_count"):
                issues.append(f"{row['state_id']}: outplay support mismatch")
                break
            checks["legal_action_rows"] += n
            for score, outplay, control, treatment in zip(
                row["scores"], row["outplay"], row["control_values"], row["treatment_values"]
            ):
                if outplay:
                    checks["outplay_rows"] += 1
                    expected = float(score) + 2.0 * float(row["opponent_rack_face_value"])
                    if math.isclose(float(treatment), expected, rel_tol=0.0, abs_tol=1e-6):
                        checks["terminal_oracle_exact"] += 1
                    else:
                        issues.append(f"{row['state_id']}: treatment failed exact terminal-value oracle")
                        break
                else:
                    checks["nonoutplay_rows"] += 1
                    if math.isclose(float(treatment), float(control), rel_tol=0.0, abs_tol=1e-6):
                        checks["nonoutplay_unchanged"] += 1
                    else:
                        issues.append(f"{row['state_id']}: toggle changed nonoutplay value")
                        break
            if issues:
                break
    return issues, checks


def analyze() -> dict:
    frozen, data = load_locked()
    issues, integrity = validate(frozen, data)
    if issues:
        FAILURE.write_text(json.dumps({"experiment_id": "M-944", "status": "INTEGRITY_STOP",
                                      "issues": issues, "integrity": integrity,
                                      "action_selection_analysis_performed": False}, indent=2) + "\n")
        raise RuntimeError(f"M944 integrity failed; selection comparison suppressed: {issues[:4]}")
    from scipy import stats
    rows = data["states"]
    choice_deltas = []
    by_seed: dict[int, list[dict]] = {}
    action_disagreement = outplay_control = outplay_treatment = 0
    for row in rows:
        old_out = bool(row["control_best_is_outplay"])
        new_out = bool(row["treatment_best_is_outplay"])
        outplay_control += old_out
        outplay_treatment += new_out
        action_disagreement += row["best_control_action_id"] != row["best_treatment_action_id"]
        by_seed.setdefault(row["seed"], []).append(row)
    for seed_rows in by_seed.values():
        a = sum(row["treatment_best_is_outplay"] for row in seed_rows) / len(seed_rows)
        b = sum(row["control_best_is_outplay"] for row in seed_rows) / len(seed_rows)
        choice_deltas.append(a - b)
    mean = sum(choice_deltas) / len(choice_deltas)
    sem = float(stats.sem(choice_deltas)) if len(choice_deltas) > 1 else 0.0
    q = float(stats.t.ppf(.975, len(choice_deltas) - 1)) if len(choice_deltas) > 1 else 0.0
    result = {
        "experiment_id": "M-944", "status": "INTEGRITY_PASS_ANALYZED",
        "scope": "fresh Greedy self-play, actual opponent rack as one common fixed world, production legacy depth-2 path; diagnostic only",
        "integrity": integrity,
        "paired_seed_cluster_outplay_choice_rate_delta": {
            "n_seed_clusters": len(choice_deltas), "mean_treatment_minus_control": mean,
            "ci95_t": [mean - q * sem, mean + q * sem], "confidence": .95,
        },
        "outplay_choice_rate": {"n_states": len(rows), "control": outplay_control / len(rows),
                                 "treatment": outplay_treatment / len(rows)},
        "best_action_disagreement_rate": action_disagreement / len(rows),
        "evaluation_wall_seconds": {
            "control_fix_disabled": data["control_legacy_eval_wall_seconds"],
            "treatment_fix_enabled": data["treatment_legacy_eval_wall_seconds"],
            "ratio_treatment_over_control": data["treatment_legacy_eval_wall_seconds"] /
                max(1e-12, data["control_legacy_eval_wall_seconds"]),
            "note": "diagnostic native evaluation only; not complete-game thinking time",
        },
        "promotion_authorized": False,
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n")
    return result


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--freeze-inputs", action="store_true")
    group.add_argument("--analyze", action="store_true")
    args = p.parse_args()
    if args.freeze_inputs:
        print(json.dumps(freeze_inputs()))
    else:
        r = analyze()
        print(json.dumps({k: r[k] for k in (
            "status", "integrity", "paired_seed_cluster_outplay_choice_rate_delta",
            "outplay_choice_rate", "best_action_disagreement_rate",
            "evaluation_wall_seconds", "promotion_authorized")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
