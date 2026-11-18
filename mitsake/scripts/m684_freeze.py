"""Freeze M684 public-root generation feasibility inputs pre-collection."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-684_implementation_freeze.json"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-684_state_directed_cohort_feasibility_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-683_public_cohort.json",
    "mitsake/scripts/m684_freeze.py",
    "mitsake/scripts/m684_generation_feasibility.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/lexicon.py",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M684 freeze: {OUT}")
    m683_path = EXP / "M-683_public_cohort.json"
    context = json.loads(m683_path.read_text())
    if context.get("eligible_game_count") != 2 or context.get("cohort_sha256") is None:
        raise SystemExit("M684 selection premise (M683 two-root cohort) does not match")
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
    payload = {
        "experiment": "M684", "status": "FROZEN_PRE_COLLECTION",
        "frozen_files": files,
        "native_extension": str(native), "native_bytes": native.stat().st_size,
        "native_sha256": digest(native), "lexicon_path": str(lexicon.resolve()),
        "lexicon_bytes": lexicon.stat().st_size, "lexicon_sha256": digest(lexicon),
        "m683_context_sha256": digest(m683_path),
        "seed_blocks": {"random": [6840201, 6840240],
                        "state_directed": [6840241, 6840280]},
        "maximum_plies": 120,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": payload["freeze_sha256"],
                      "source_count": len(files), "m683_context_sha256": payload["m683_context_sha256"]},
                     indent=2))


if __name__ == "__main__":
    main()
