"""Freeze M633 runtime harness, fixtures, source manifest, and installed binary."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import scrabble_native

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-633_runtime_freeze.json"


def digest(path: Path) -> dict[str, int | str]:
    data = path.read_bytes()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def main() -> None:
    extension = Path(scrabble_native.scrabble_native.__file__)
    inputs = {
        "runtime_harness": ROOT / "mitsake/scripts/m633_streaming_reply_microbench.py",
        "exact_T4_runtime_harness": ROOT / "mitsake/scripts/m633_streaming_reply_microbench_t4.py",
        "original_M603_harness": ROOT / "mitsake/scripts/m603_streaming_reply_microbench.py",
        "fixture": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-603_reply_fixtures.json",
        "implementation_freeze": ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-633_implementation_freeze.json",
        "installed_release_extension": extension,
    }
    document = {
        "experiment_id": "M-633",
        "freeze_kind": "runtime harness, unchanged fixture, implementation manifest, installed release extension",
        "files": {name: {"path": str(path), **digest(path)} for name, path in inputs.items()},
    }
    OUTPUT.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "files": len(inputs), "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
