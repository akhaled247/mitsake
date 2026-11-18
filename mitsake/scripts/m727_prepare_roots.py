"""Split M727 raw turns and reconstruct public roots before labels are opened."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from scrabble_engine.m727_data import reconstruct_roots, split_public_and_sealed


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-turns", type=Path, required=True)
    parser.add_argument("--public-turns", type=Path, required=True)
    parser.add_argument("--sealed-racks", type=Path, required=True)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    outputs = (args.public_turns, args.sealed_racks, args.roots, args.manifest)
    if any(path.exists() for path in outputs):
        raise FileExistsError("M727 root-preparation output already exists")
    if not args.raw_turns.is_file():
        raise FileNotFoundError(args.raw_turns)
    events = [json.loads(line) for line in args.raw_turns.read_text(encoding="utf-8").splitlines()]
    public, sealed = split_public_and_sealed(events)
    roots = reconstruct_roots(public)
    sealed_keys = [tuple(row["root_key"]) for row in sealed]
    if len(sealed_keys) != len(set(sealed_keys)):
        raise ValueError("duplicate sealed rack root key")
    write_jsonl(args.public_turns, public)
    write_jsonl(args.sealed_racks, sealed)
    write_jsonl(args.roots, roots)
    manifest = {
        "experiment": "M727",
        "status": "PUBLIC_ROOTS_PREPARED_LABELS_SEALED",
        "raw_turns_sha256": sha256(args.raw_turns),
        "public_turns_sha256": sha256(args.public_turns),
        "sealed_racks_sha256": sha256(args.sealed_racks),
        "roots_sha256": sha256(args.roots),
        "public_event_count": len(public),
        "sealed_rack_count": len(sealed),
        "public_root_count": len(roots),
        "hidden_labels_opened_by_root_builder": False,
    }
    manifest["manifest_sha256"] = hashlib.sha256(
        json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
