"""Freeze M682 implementation, oracle, runtime, and lexicon inputs pre-cohort."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-682_implementation_freeze.json"
SOURCES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-682_BAI_root_allocation_preregistration.md",
    "mitsake/scripts/m682_freeze.py",
    "mitsake/scripts/m682_collect.py",
    "mitsake/scripts/m682_freeze_cohort.py",
    "mitsake/scripts/m682_run.py",
    "mitsake/scripts/m682_freeze_development.py",
    "mitsake/scripts/m682_analyze_heldout.py",
    "mitsake/scripts/m682_validate_intervals.py",
    "mitsake/scripts/m682_validate_scenarios.py",
    "mitsake/scrabble_engine/m682_bai.py",
    "mitsake/scrabble_engine/m682_oracle.py",
    "mitsake/scrabble_engine/m682_rollout.py",
    "mitsake/tests/test_m682_bai.py",
    "mitsake/scrabble_engine/m675_exact_search.py",
    "mitsake/scrabble_engine/m675_information_set.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/endgame.py",
    "mitsake/scrabble_engine/klv2_reader.py",
    "mitsake/scrabble_engine/kwg_reader.py",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M682 implementation freeze: {OUT}")
    interval_path = EXP / "M-682_interval_coverage.json"
    interval_result = json.loads(interval_path.read_text(encoding="utf-8"))
    if interval_result.get("pass") is not True or interval_result.get("repetitions") != 5000:
        raise RuntimeError("registered synthetic interval coverage audit missing or failed")
    scenario_audit_path = EXP / "M-682_scenario_audit.json"
    scenario_audit = json.loads(scenario_audit_path.read_text(encoding="utf-8"))
    audit_hash = scenario_audit.pop("audit_sha256", None)
    audit_canonical = json.dumps(scenario_audit, sort_keys=True, separators=(",", ":")).encode()
    if (scenario_audit.get("status") != "PASS"
            or hashlib.sha256(audit_canonical).hexdigest() != audit_hash):
        raise RuntimeError("registered M682 scenario audit missing, failed, or checksum-invalid")
    files = []
    for relative in SOURCES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(f"required M682 source missing: {relative}")
        files.append({
            "path": relative,
            "bytes": path.stat().st_size,
            "sha256": digest(path),
        })
    native_spec = importlib.util.find_spec("scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise RuntimeError("pinned scrabble_native extension unavailable")
    native = Path(native_spec.origin).resolve()
    lexicon = ROOT / "mitsake/lexicons/nwl23.txt"
    leave_table = ROOT / ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2"
    for label, path in (("NWL23 lexicon", lexicon), ("NWL23 leave table", leave_table)):
        if not path.is_file():
            raise FileNotFoundError(f"{label} missing: {path}")
    payload = {
        "experiment": "M682",
        "status": "FROZEN_PRE_COLLECTION",
        "frozen_files": files,
        "native_extension": str(native),
        "native_bytes": native.stat().st_size,
        "native_sha256": digest(native),
        "lexicon_path": str(lexicon.resolve()),
        "lexicon_bytes": lexicon.stat().st_size,
        "lexicon_sha256": digest(lexicon),
        "leave_table_path": str(leave_table.resolve()),
        "leave_table_bytes": leave_table.stat().st_size,
        "leave_table_sha256": digest(leave_table),
        "seed_block": [6820201, 6820240],
        "synthetic_coverage_result_sha256": digest(interval_path),
        "scenario_audit_result_sha256": digest(scenario_audit_path),
        "algorithm": {
            "arms": 8,
            "evaluations_per_repetition": 256,
            "repetitions_per_root": 20,
            "delta": 0.05,
            "lucb": "empirical-mean incumbent vs largest-Hoeffding-UCB challenger",
        },
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "freeze_sha256": payload["freeze_sha256"],
        "source_count": len(files),
        "lexicon_sha256": payload["lexicon_sha256"],
        "native_sha256": payload["native_sha256"],
        "interval_coverage_sha256": payload["synthetic_coverage_result_sha256"],
        "scenario_audit_sha256": payload["scenario_audit_result_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
