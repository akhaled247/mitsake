"""Freeze M683 sources and feasibility artifacts before cohort seed use."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-683_implementation_freeze.json"
SOURCES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-683_public_observation_mcts_preregistration.md",
    "mitsake/scripts/m683_freeze.py",
    "mitsake/scripts/m683_collect.py",
    "mitsake/scripts/m683_freeze_cohort.py",
    "mitsake/scripts/m683_worker.py",
    "mitsake/scripts/m683_run.py",
    "mitsake/scripts/m683_analyze.py",
    "mitsake/scrabble_engine/m683_information_mcts.py",
    "mitsake/scrabble_engine/m683_rollout.py",
    "mitsake/scrabble_engine/m683_exact.py",
    "mitsake/scrabble_engine/m683_runtime.py",
    "mitsake/scrabble_engine/m683_protocol.py",
    "mitsake/scripts/m683_validate_tier1.py",
    "mitsake/scripts/m683_runtime_preflight.py",
    "mitsake/tests/test_m683_information_mcts.py",
    "mitsake/tests/test_m683_runtime.py",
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
        raise FileExistsError(f"refusing to overwrite M683 implementation freeze: {OUT}")
    tier1_path = EXP / "M-683_tier1_results.json"
    timing_path = EXP / "M-683_runtime_preflight.json"
    tier1, timing = json.loads(tier1_path.read_text()), json.loads(timing_path.read_text())
    if tier1.get("status") != "PASS" or tier1.get("focused_test_count") != 10:
        raise SystemExit("M683 focused Tier 1 validation is not a complete PASS")
    if timing.get("status") != "PASS" or timing.get("rewards_or_actions_persisted") is not False:
        raise SystemExit("M683 timing-only feasibility preflight is not a PASS")
    files = []
    for relative in SOURCES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(f"M683 freeze source missing: {relative}")
        files.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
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
        "experiment": "M683", "status": "FROZEN_PRE_COLLECTION", "frozen_files": files,
        "native_extension": str(native), "native_bytes": native.stat().st_size,
        "native_sha256": digest(native), "lexicon_path": str(lexicon.resolve()),
        "lexicon_bytes": lexicon.stat().st_size, "lexicon_sha256": digest(lexicon),
        "leave_table_path": str(leave_table.resolve()),
        "leave_table_bytes": leave_table.stat().st_size,
        "leave_table_sha256": digest(leave_table),
        "tier1_result_sha256": digest(tier1_path),
        "tier1_log_sha256": digest(EXP / "M-683_tier1_pytest_v2.log"),
        "runtime_preflight_sha256": digest(timing_path),
        "runtime_preflight_log_sha256": digest(EXP / "M-683_runtime_preflight_worker.log"),
        "runtime_preflight_status_sha256": digest(EXP / "M-683_runtime_preflight_worker_status.json"),
        "seed_block": [6830201, 6830240],
        "algorithm": {"root_support": 4, "simulations_per_rep": 512,
                      "paired_repetitions": 10, "root_decisions": 2},
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": payload["freeze_sha256"],
                      "source_count": len(files), "tier1": payload["tier1_result_sha256"],
                      "runtime_preflight": payload["runtime_preflight_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
