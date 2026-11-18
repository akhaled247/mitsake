"""Write the M633 source and unchanged M603 benchmark input freeze."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-633_implementation_freeze.json"
INPUTS = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/match_eval.py",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/tests/test_rust_union_candidate_parity.py",
    "mitsake/scripts/m603_streaming_reply_microbench.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-603_reply_fixtures.json",
)


def main() -> None:
    files = {}
    for relative in INPUTS:
        path = ROOT / relative
        data = path.read_bytes()
        files[relative] = {
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }
    document = {
        "experiment_id": "M-633",
        "freeze_kind": "bridge implementation and unchanged M603 runtime fixtures/protocol",
        "files": files,
    }
    OUTPUT.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "files": len(files), "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
