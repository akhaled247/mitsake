"""Integrity-first M941 analysis; --freeze locks raw inputs before --analyze."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-942"
FREEZE = EXP / "source_freeze.json"
CONTROL = EXP / "data/pre_m936.json"
TREATMENT = EXP / "data/bagless_terminal_corrected.json"
LOCK = EXP / "analysis_input_lock.json"
RESULT = EXP / "analysis.json"
FAILURE = EXP / "integrity_failure.json"
EXPECTED_SEEDS = list(range(9421001, 9421101))
EXPECTED_NATIVE = {
    "pre_m936": "51da85e6f92cd3ada77a3066caac47addfd4fe13a0e5ed5530512c4537177894",
    "bagless_terminal_corrected": "cf1b3a3eae43e0842eefa1987e35e9f933492aab827f38227944626a5ea3be15",
}
FROZEN_PATHS = {
    "diagnostic_script": ROOT / "mitsake/scripts/m942_bagless_value_diagnostic.py",
    "analysis_script": ROOT / "mitsake/scripts/m942_locked_analysis.py",
    "harness_tests": ROOT / "mitsake/tests/test_m942_diagnostic_harness.py",
    "preregistration": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-942_bagless_value_diagnostic_preregistration.md",
    "preflight_correction": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-942_prerun_integrity_correction.md",
    "m941_failure": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-941/integrity_failure.json",
    "m941_closeout": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-941/interruption_closure.json",
    "game": ROOT / "mitsake/scrabble_engine/game.py",
    "agents": ROOT / "mitsake/scrabble_engine/agents.py",
    "moves": ROOT / "mitsake/scrabble_engine/moves.py",
    "native_bridge": ROOT / "mitsake/scrabble_engine/native_bridge.py",
    "board": ROOT / "mitsake/scrabble_engine/board.py",
    "rules": ROOT / "mitsake/scrabble_engine/rules.py",
    "lexicon_source": ROOT / "mitsake/scrabble_engine/lexicon.py",
    "lexicon": ROOT / "mitsake/lexicons/nwl23.txt",
    "pre_m936_extension": Path("/tmp/mitsake-m934/treatment/scrabble_native.cpython-312-x86_64-linux-gnu.so"),
    "m936_extension": ROOT / ".venv/lib/python3.12/site-packages/scrabble_native/scrabble_native.cpython-312-x86_64-linux-gnu.so",
    "m936_note": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-936_bagless_root_playout_correction.md",
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def exact_terminal_value_matches(value: float, move_score: float, opponent_rack_face_value: float) -> bool:
    expected = float(move_score) + 2.0 * float(opponent_rack_face_value)
    return math.isclose(float(value), expected, rel_tol=0.0, abs_tol=1e-6)


def freeze_inputs() -> dict:
    if LOCK.exists() or RESULT.exists() or FAILURE.exists():
        raise RuntimeError("M941 analysis lock or result already exists")
    if not FREEZE.is_file() or not CONTROL.is_file() or not TREATMENT.is_file():
        raise RuntimeError("M941 source freeze and both complete arm outputs are required")
    lock = {
        "experiment_id": "M-942",
        "analysis_script_sha256": sha(Path(__file__).resolve()),
        "source_freeze_sha256": sha(FREEZE),
        "control_output_sha256": sha(CONTROL),
        "treatment_output_sha256": sha(TREATMENT),
        "outcomes_opened": False,
    }
    LOCK.write_text(json.dumps(lock, indent=2) + "\n")
    return lock


def load_locked(path: Path) -> dict:
    lock = json.loads(LOCK.read_text())
    if (lock.get("analysis_script_sha256") != sha(Path(__file__).resolve())
            or lock.get("source_freeze_sha256") != sha(FREEZE)
            or lock.get("control_output_sha256") != sha(CONTROL)
            or lock.get("treatment_output_sha256") != sha(TREATMENT)):
        raise RuntimeError("M941 analysis code, source freeze, or raw arm output changed after lock")
    frozen = json.loads(FREEZE.read_text())
    if frozen.get("status") != "FROZEN_NOT_INVOKED":
        # The reservation is closed only after analysis; the source freeze remains immutable.
        raise RuntimeError("M941 source freeze status mismatch")
    if frozen["files_sha256"].keys() != FROZEN_PATHS.keys():
        raise RuntimeError("frozen input role set changed")
    for role, frozen_path in FROZEN_PATHS.items():
        if sha(frozen_path) != frozen["files_sha256"][role]:
            raise RuntimeError(f"frozen input changed: {role}")
    return json.loads(path.read_text())


def validate_arms(control: dict, treatment: dict) -> tuple[bool, list[str], dict]:
    issues: list[str] = []
    for arm, data in (("pre_m936", control), ("bagless_terminal_corrected", treatment)):
        if data.get("experiment_id") != "M-942" or data.get("arm") != arm:
            issues.append(f"{arm}: experiment/arm label mismatch")
        if data.get("status") != "complete" or data.get("games_complete") != 100:
            issues.append(f"{arm}: incomplete games")
        if data.get("seeds") != EXPECTED_SEEDS or data.get("incomplete_seeds"):
            issues.append(f"{arm}: seed list/incomplete seed mismatch")
        if data.get("native_extension_sha256") != EXPECTED_NATIVE[arm]:
            issues.append(f"{arm}: loaded native binary hash mismatch")
        if data.get("script_sha256") != json.loads(FREEZE.read_text())["files_sha256"]["diagnostic_script"]:
            issues.append(f"{arm}: run script hash mismatch")
    if control.get("eligible_states") != treatment.get("eligible_states"):
        issues.append("eligible-state counts differ")
    if control.get("states_with_legal_outplay") != treatment.get("states_with_legal_outplay"):
        issues.append("outplay-state counts differ")
    c_rows, t_rows = control.get("states", []), treatment.get("states", [])
    c = {row.get("state_id"): row for row in c_rows}
    t = {row.get("state_id"): row for row in t_rows}
    if len(c) != len(c_rows) or len(t) != len(t_rows):
        issues.append("duplicate state IDs")
    if c.keys() != t.keys():
        issues.append("paired state ID sets differ")
    if len(c) < 20:
        issues.append("fewer than 20 paired outplay states")
    value_checks = {"candidate_rows": 0, "outplay_rows": 0,
                    "outplay_exact_terminal_rows": 0,
                    "nonoutplay_rows": 0, "nonoutplay_unchanged_rows": 0}
    if not issues:
        for sid in sorted(c):
            a, b = c[sid], t[sid]
            for field in ("seed", "legal_move_count", "outplay_count"):
                if a.get(field) != b.get(field):
                    issues.append(f"{sid}: {field} mismatch")
            if a.get("action_ids") != b.get("action_ids"):
                issues.append(f"{sid}: ordered legal-action IDs differ")
            if a.get("outplay") != b.get("outplay"):
                issues.append(f"{sid}: outplay classifications differ")
            if len(a.get("values", [])) != len(a.get("action_ids", [])) or len(b.get("values", [])) != len(b.get("action_ids", [])):
                issues.append(f"{sid}: action/value length mismatch")
            if len(a.get("scores", [])) != len(a.get("action_ids", [])) or len(b.get("scores", [])) != len(b.get("action_ids", [])):
                issues.append(f"{sid}: action/score length mismatch")
            if a.get("scores") != b.get("scores"):
                issues.append(f"{sid}: legal root action scores differ")
            if a.get("opponent_rack_face_value") != b.get("opponent_rack_face_value"):
                issues.append(f"{sid}: opponent rack face-value mismatch")
        if not issues:
            for sid in sorted(c):
                a, b = c[sid], t[sid]
                for index, (old, new, outplay) in enumerate(zip(a["values"], b["values"], a["outplay"])):
                    value_checks["candidate_rows"] += 1
                    delta = float(new) - float(old)
                    if outplay:
                        value_checks["outplay_rows"] += 1
                        if exact_terminal_value_matches(new, b["scores"][index], a["opponent_rack_face_value"]):
                            value_checks["outplay_exact_terminal_rows"] += 1
                        else:
                            issues.append(f"{sid}: treatment outplay value differs from exact terminal oracle at candidate {index}")
                    else:
                        value_checks["nonoutplay_rows"] += 1
                        if math.isclose(delta, 0.0, rel_tol=0.0, abs_tol=1e-6):
                            value_checks["nonoutplay_unchanged_rows"] += 1
                        else:
                            issues.append(f"{sid}: nonoutplay value changed at candidate {index}")
    return not issues, issues, {"state_count": len(c), **value_checks}


def analyze() -> dict:
    control, treatment = load_locked(CONTROL), load_locked(TREATMENT)
    valid, issues, integrity = validate_arms(control, treatment)
    if not valid:
        FAILURE.write_text(json.dumps({"experiment_id": "M-942", "status": "INTEGRITY_STOP",
                                      "issues": issues, "integrity_counts": integrity,
                                      "outcome_comparison_performed": False}, indent=2) + "\n")
        raise RuntimeError(f"M941 integrity failed; no action-selection comparison performed: {issues[:4]}")
    from scipy import stats
    control_states = {row["state_id"]: row for row in control["states"]}
    treatment_states = {row["state_id"]: row for row in treatment["states"]}
    per_seed: dict[int, list[tuple[bool, bool]]] = {}
    same_action = 0
    control_outplay_choice = 0
    treatment_outplay_choice = 0
    advantage_deltas = []
    for sid, old in control_states.items():
        new = treatment_states[sid]
        old_index = old["action_ids"].index(old["best_action_id"])
        new_index = new["action_ids"].index(new["best_action_id"])
        old_out, new_out = old["outplay"][old_index], new["outplay"][new_index]
        same_action += old["best_action_id"] == new["best_action_id"]
        control_outplay_choice += old_out
        treatment_outplay_choice += new_out
        per_seed.setdefault(old["seed"], []).append((old_out, new_out))
        old_non = max((v for v, is_out in zip(old["values"], old["outplay"]) if not is_out), default=None)
        new_non = max((v for v, is_out in zip(new["values"], new["outplay"]) if not is_out), default=None)
        old_outval = max((v for v, is_out in zip(old["values"], old["outplay"]) if is_out), default=None)
        new_outval = max((v for v, is_out in zip(new["values"], new["outplay"]) if is_out), default=None)
        if None not in (old_non, new_non, old_outval, new_outval):
            advantage_deltas.append((new_outval - new_non) - (old_outval - old_non))
    seed_delta = []
    for seed, rows in sorted(per_seed.items()):
        old_rate = sum(x[0] for x in rows) / len(rows)
        new_rate = sum(x[1] for x in rows) / len(rows)
        seed_delta.append(new_rate - old_rate)
    mean = sum(seed_delta) / len(seed_delta)
    sem = float(stats.sem(seed_delta)) if len(seed_delta) > 1 else 0.0
    q = float(stats.t.ppf(.975, len(seed_delta) - 1)) if len(seed_delta) > 1 else 0.0
    summary = {
        "experiment_id": "M-942", "status": "INTEGRITY_PASS_ANALYZED",
        "interpretation_limit": "Fresh Greedy self-play fixed-world position diagnostic; no match-strength, hidden-rack generalization, or promotion claim.",
        "integrity": integrity,
        "paired_seed_cluster_outplay_choice_rate_delta": {
            "n_seed_clusters_with_eligible_positions": len(seed_delta),
            "mean_treatment_minus_control": mean,
            "ci95_t": [mean - q * sem, mean + q * sem],
            "confidence": 0.95,
        },
        "paired_outplay_choice_rates": {
            "n_states": len(control_states),
            "control": control_outplay_choice / len(control_states),
            "treatment": treatment_outplay_choice / len(control_states),
        },
        "best_action_disagreement_rate": 1.0 - same_action / len(control_states),
        "outplay_vs_best_nonoutplay_value_advantage_delta": {
            "n_states": len(advantage_deltas),
            "mean": sum(advantage_deltas) / len(advantage_deltas) if advantage_deltas else None,
        },
        "descriptive_runtime": {
            "control_seconds": control["elapsed_seconds"],
            "treatment_seconds": treatment["elapsed_seconds"],
            "ratio_treatment_over_control": treatment["elapsed_seconds"] / control["elapsed_seconds"],
            "note": "includes matched deterministic game generation; not a production search latency estimate",
        },
        "promotion_authorized": False,
    }
    RESULT.write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--freeze-inputs", action="store_true")
    g.add_argument("--analyze", action="store_true")
    args = p.parse_args()
    if args.freeze_inputs:
        print(json.dumps(freeze_inputs()))
    else:
        summary = analyze()
        print(json.dumps({k: summary[k] for k in (
            "status", "integrity", "paired_seed_cluster_outplay_choice_rate_delta",
            "paired_outplay_choice_rates", "best_action_disagreement_rate",
            "descriptive_runtime", "promotion_authorized")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
