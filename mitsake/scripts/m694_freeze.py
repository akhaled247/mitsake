"""Freeze M694 sources, native engine, lexicon, and leave values before fixture execution."""
from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-693_post_disposition_three_family_slate.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-694_public_mcts_heldout_decision_value_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-694_preregistration_amendment01.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-694_tier1_results.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-694_tier1_pytest.log",
    "mitsake/scripts/m694_collect.py",
    "mitsake/scripts/m694_freeze_cohort.py",
    "mitsake/scripts/m694_train_worker.py",
    "mitsake/scripts/m694_tier1.py",
    "mitsake/scripts/m694_freeze.py",
    "mitsake/scripts/m694_fixture_preflight.py",
    "mitsake/scripts/m694_run.py",
    "mitsake/scripts/m694_gate.py",
    "mitsake/scripts/m694_freeze_choices.py",
    "mitsake/scripts/m694_evaluate.py",
    "mitsake/scripts/m694_analyze.py",
    "mitsake/scrabble_engine/m694_decision_value.py",
    "mitsake/scrabble_engine/m683_information_mcts.py",
    "mitsake/scrabble_engine/m683_rollout.py",
    "mitsake/scrabble_engine/m683_protocol.py",
    "mitsake/scrabble_engine/m683_runtime.py",
    "mitsake/scrabble_engine/m675_exact_search.py",
    "mitsake/scrabble_engine/m675_information_set.py",
    "mitsake/scripts/m684_generation_feasibility.py",
    "mitsake/scripts/m684_freeze.py",
    "mitsake/tests/test_m694_decision_value.py",
    "mitsake/tests/test_m683_information_mcts.py",
    "mitsake/tests/test_m683_runtime.py",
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


def output(args: list[str]) -> str:
    run = subprocess.run(args, cwd=ROOT, capture_output=True, timeout=30, check=True)
    return (run.stdout + run.stderr).decode("utf-8", errors="replace").strip()


def main() -> None:
    retry = len(sys.argv) == 2 and sys.argv[1] == "retry1"
    if len(sys.argv) > 2 or (len(sys.argv) == 2 and not retry):
        raise SystemExit("usage: m694_freeze.py [retry1]")
    suffix = "_retry1" if retry else ""
    out_path = EXP / f"M-694_implementation_freeze{suffix}.json"
    tier1_path = EXP / f"M-694_tier1_results{suffix}.json"
    if out_path.exists():
        raise FileExistsError(out_path)
    tier1 = json.loads(tier1_path.read_text(encoding="utf-8"))
    if tier1.get("status") != "PASS" or tier1.get("observed_test_count") != 14:
        raise RuntimeError("M694 focused Tier 1 must pass 14/14 before source freeze")
    m684_freeze = json.loads((EXP / "M-684_implementation_freeze.json").read_text(encoding="utf-8"))
    body = dict(m684_freeze)
    m684_hash = body.pop("freeze_sha256", None)
    if hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != m684_hash:
        raise RuntimeError("M694 requires an intact M684 state-directed source policy freeze")
    for entry in m684_freeze["frozen_files"]:
        source = ROOT / entry["path"]
        if not source.is_file() or source.stat().st_size != entry["bytes"] or digest(source) != entry["sha256"]:
            raise RuntimeError(f"M684 generator dependency changed: {entry['path']}")
    files = []
    selected_files = [name for name in FILES if not name.endswith((
        "M-694_tier1_results.json", "M-694_tier1_pytest.log"))]
    selected_files.extend([
        f"ai-vault-scrabble/AI_Vault/experiments/M-694_tier1_results{suffix}.json",
        f"ai-vault-scrabble/AI_Vault/experiments/M-694_tier1_pytest{suffix}.log",
        "ai-vault-scrabble/AI_Vault/experiments/M-694_implementation_freeze.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-694_runtime_preflight.json",
        "ai-vault-scrabble/AI_Vault/experiments/M-694_runtime_preflight_worker.log",
        "ai-vault-scrabble/AI_Vault/experiments/M-694_runtime_preflight_worker_status.json",
    ])
    for name in selected_files:
        path = ROOT / name
        if not path.is_file():
            raise FileNotFoundError(name)
        files.append({"path": name, "bytes": path.stat().st_size, "sha256": digest(path)})
    native_spec = importlib.util.find_spec("scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise RuntimeError("M694 requires the loaded native extension")
    native = Path(native_spec.origin).resolve()
    lexicon = ROOT / "mitsake/lexicons/nwl23.txt"
    leave = ROOT / ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2"
    for path in (native, lexicon, leave):
        if not path.is_file():
            raise FileNotFoundError(path)
    payload = {
        "experiment": "M694", "status": "FROZEN_PRE_COLLECTION",
        "git_head": output(["git", "rev-parse", "HEAD"]),
        "frozen_files": files,
        "native_extension": str(native), "native_bytes": native.stat().st_size,
        "native_sha256": digest(native),
        "lexicon_path": str(lexicon.resolve()), "lexicon_bytes": lexicon.stat().st_size,
        "lexicon_sha256": digest(lexicon),
        "leave_table_path": str(leave.resolve()), "leave_table_bytes": leave.stat().st_size,
        "leave_table_sha256": digest(leave),
        "m684_generator_freeze_sha256": digest(EXP / "M-684_implementation_freeze.json"),
        "tier1_result_sha256": digest(tier1_path),
        "attempt": "retry1" if retry else "initial",
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "numpy": importlib.metadata.version("numpy")},
        "fixture_seed": 6940001,
        "seed_frames": {"development": [6940201, 6940450],
                        "heldout": [6941001, 6941250]},
        "training": {"root_support": 4, "simulations_per_repetition": 512,
                     "repetitions": 5},
        "heldout_worlds_per_root_repetition": 256,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out_path.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": payload["freeze_sha256"],
                      "frozen_source_count": len(files),
                      "native_sha256": payload["native_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
