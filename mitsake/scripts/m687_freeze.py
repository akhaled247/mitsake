"""Freeze exact-oracle feasibility implementation and roots before evaluation."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-687_implementation_freeze.json"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-687_exact_oracle_feasibility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-687_root_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-686_public_cohort.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-683_implementation_freeze.json",
    "mitsake/scripts/m687_freeze.py",
    "mitsake/scripts/m687_freeze_roots.py",
    "mitsake/scripts/m687_exact_worker.py",
    "mitsake/scripts/m687_run_exact_feasibility.py",
    "mitsake/scripts/m687_analyze_feasibility.py",
    "mitsake/scrabble_engine/m683_exact.py",
    "mitsake/scrabble_engine/m683_protocol.py",
    "mitsake/scrabble_engine/m683_runtime.py",
    "mitsake/scrabble_engine/m683_rollout.py",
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
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M687 implementation freeze: {OUT}")
    roots = json.loads((EXP / "M-687_root_freeze.json").read_text())
    if roots.get("status") != "ROOTS_AND_SUPPORT_FROZEN_PRE_EXACT":
        raise SystemExit("M687 root/support freeze is not ready")
    files = []
    for relative in FILES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(relative)
        files.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    spec = importlib.util.find_spec("scrabble_native")
    if spec is None or not spec.origin:
        raise RuntimeError("pinned scrabble_native extension unavailable")
    native = Path(spec.origin).resolve()
    lexicon = ROOT / "mitsake/lexicons/nwl23.txt"
    leave = ROOT / ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2"
    payload = {
        "experiment": "M687", "status": "FROZEN_PRE_EXACT_FEASIBILITY",
        "frozen_files": files,
        "root_freeze_file_sha256": digest(EXP / "M-687_root_freeze.json"),
        "native_extension": str(native), "native_bytes": native.stat().st_size,
        "native_sha256": digest(native),
        "lexicon_path": str(lexicon.resolve()), "lexicon_bytes": lexicon.stat().st_size,
        "lexicon_sha256": digest(lexicon), "leave_table_path": str(leave.resolve()),
        "leave_table_bytes": leave.stat().st_size, "leave_table_sha256": digest(leave),
        "per_root_caps": {"expansions": 250000, "seconds": 60, "rss_bytes": 2147483648},
        "required_complete_per_split": 8,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": payload["freeze_sha256"],
                      "source_count": len(files),
                      "root_freeze_file_sha256": payload["root_freeze_file_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
