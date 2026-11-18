"""Freeze M686 quota sampler before fresh seed invocation."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-686_implementation_freeze.json"
FILES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-686_quota_sampled_cohort_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-685_state_directed_cohort_scale_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-685_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-685_public_cohort.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-684_implementation_freeze.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-684_generation_cohort.json",
    "mitsake/scripts/m686_freeze.py",
    "mitsake/scripts/m686_quota_sample.py",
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
        raise FileExistsError(f"refusing to overwrite M686 freeze: {OUT}")
    m685 = json.loads((EXP / "M-685_public_cohort.json").read_text())
    if m685.get("eligible_counts") != {"development": 8, "heldout": 17}:
        raise SystemExit("M686 sampling rationale differs from frozen M685 result")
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
        "experiment": "M686", "status": "FROZEN_PRE_COLLECTION",
        "frozen_files": files, "native_extension": str(native),
        "native_bytes": native.stat().st_size, "native_sha256": digest(native),
        "lexicon_path": str(lexicon.resolve()), "lexicon_bytes": lexicon.stat().st_size,
        "lexicon_sha256": digest(lexicon), "m685_cohort_sha256": digest(EXP / "M-685_public_cohort.json"),
        "seed_frames": {"development": [6860001, 6860250],
                        "heldout": [6861001, 6861250]},
        "quota_per_split": 10,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": payload["freeze_sha256"],
                      "source_count": len(files)}, indent=2))


if __name__ == "__main__":
    main()
