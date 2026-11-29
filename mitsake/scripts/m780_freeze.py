"""Freeze M780 code, native extension, and inherited benchmark dependencies."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BASE = EXP / "M-779_source_freeze_02.json"
OUT = EXP / "M-780_source_freeze.json"
ADDITIONS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-779_disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-779_source_freeze_02.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-780_empirical_winprob_transfer_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-780_amendment01_m779_runner_route.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-780_seed_reservation.json",
    "mitsake/scripts/m780_run_cluster.py",
    "mitsake/scripts/m780_run_all.py",
    "mitsake/scripts/m780_aggregate.py",
    "mitsake/scripts/m780_freeze.py",
    "mitsake/scripts/m780_panel_entry.py",
    ".tools/m780-native/scrabble_native/__init__.py",
    ".tools/m780-native/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.parse_args()
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite source freeze: {OUT}")
    previous = json.loads(BASE.read_text(encoding="utf-8"))
    sources = dict(previous["source_hashes"])
    for relative, expected in sources.items():
        if digest(REPO / relative) != expected:
            raise SystemExit(f"inherited M779 source changed: {relative}")
    for relative in ADDITIONS:
        if relative in sources:
            raise SystemExit(f"duplicate freeze entry: {relative}")
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing M780 freeze input: {relative}")
        sources[relative] = digest(path)
    reservation = json.loads((EXP / "M-780_seed_reservation.json").read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or len(reservation.get("cluster_seeds", [])) != 28:
        raise SystemExit("M780 reservation invalid")
    payload = {
        "experiment_id": "M-780", "status": "FROZEN_BEFORE_SEEDLESS_PREFLIGHT",
        "inherited_baseline": "M-779_source_freeze_02.json",
        "native_extension_loaded_by_child": ".tools/m780-native/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
        "preregistration": "M-780_empirical_winprob_transfer_preregistration.md",
        "seed_reservation": "M-780_seed_reservation.json",
        "source_hash_count": len(sources), "source_hashes": dict(sorted(sources.items())),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-780", "source_hash_count": len(sources),
                      "freeze": str(OUT), "status": payload["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
