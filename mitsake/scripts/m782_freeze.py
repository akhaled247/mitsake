"""Freeze M782 code, native extension, and inherited benchmark dependencies."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BASE = EXP / "M-780_source_freeze.json"
OUT = EXP / "M-782_source_freeze.json"
ADDITIONS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-782_two_budget_development_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-782_seed_reservation.json",
    "mitsake/scripts/m782_run_cluster.py",
    "mitsake/scripts/m782_run_all.py",
    "mitsake/scripts/m782_aggregate.py",
    "mitsake/scripts/m782_freeze.py",
    "mitsake/scripts/m782_panel_entry.py",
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
            raise SystemExit(f"inherited M780 source changed: {relative}")
    for relative in ADDITIONS:
        if relative in sources:
            raise SystemExit(f"duplicate freeze entry: {relative}")
        path = REPO / relative
        if not path.is_file():
            raise SystemExit(f"missing M782 freeze input: {relative}")
        sources[relative] = digest(path)
    reservation = json.loads((EXP / "M-782_seed_reservation.json").read_text(encoding="utf-8"))
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or len(reservation.get("cluster_seeds", [])) != 8:
        raise SystemExit("M782 reservation invalid")
    payload = {
        "experiment_id": "M-782", "status": "FROZEN_BEFORE_SEEDLESS_PREFLIGHT",
        "inherited_baseline": "M-780_source_freeze.json",
        "native_extension_loaded_by_child": ".tools/m780-native/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
        "preregistration": "M-782_two_budget_development_preregistration.md",
        "seed_reservation": "M-782_seed_reservation.json",
        "source_hash_count": len(sources), "source_hashes": dict(sorted(sources.items())),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-782", "source_hash_count": len(sources),
                      "freeze": str(OUT), "status": payload["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
