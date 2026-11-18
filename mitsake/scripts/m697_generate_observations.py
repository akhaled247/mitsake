"""Generate paired public actions from hidden racks under frozen T4/T8 policies."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PUBLIC_STATES = EXP / "M-697_public_states.jsonl"
RACK_LABELS = EXP / "M-697_hidden_rack_labels.jsonl"
OBSERVATIONS = EXP / "M-697_synthetic_observations.jsonl"
ACTION_LABELS = {
    "development": EXP / "M-697_development_synthetic_action_labels.jsonl",
    "heldout": EXP / "M-697_heldout_synthetic_action_labels.jsonl",
}
TEMPERATURES = (("equity_t4", 4.0), ("equity_t8", 8.0))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def board_from_rows(rows: list[str]):
    from scrabble_engine.board import Board
    from scrabble_engine.tiles import Tile

    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise AssertionError("public board must be 15x15")
    board = Board()
    for r, row in enumerate(rows):
        for c, char in enumerate(row):
            if char == ".":
                continue
            if char.islower():
                board.place(r, c, Tile(char.upper(), True))
            else:
                board.place(r, c, Tile(char))
    return board


def rack_from_token(token: str):
    from scrabble_engine.tiles import Tile

    return tuple(Tile("?", True) if ch == "?" else Tile(ch) for ch in token)


def main() -> int:
    if OBSERVATIONS.exists() or any(path.exists() for path in ACTION_LABELS.values()):
        raise SystemExit("M697 synthetic observation generation is write-once")
    freeze_path = EXP / "M-697_retry3_implementation_freeze.json"
    manifest_path = EXP / "M-697_state_collection_manifest.json"
    if not freeze_path.is_file() or not manifest_path.is_file():
        raise SystemExit("M697 source freeze and state collection are required")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION" or manifest.get("status") != "COMPLETE":
        raise SystemExit("M697 state source cohort is incomplete")
    for item in freeze["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"]:
            raise SystemExit(f"M697 frozen input changed: {path}")
    if digest(PUBLIC_STATES) != manifest["public_states"]["sha256"]:
        raise SystemExit("public state file differs from collection manifest")
    if digest(RACK_LABELS) != manifest["hidden_labels"]["sha256"]:
        raise SystemExit("rack label file differs from collection manifest")

    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_sample_softmax_reply

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = [json.loads(line) for line in PUBLIC_STATES.read_text(encoding="utf-8").splitlines()]
    labels = {row["state_id"]: row for row in
              (json.loads(line) for line in RACK_LABELS.read_text(encoding="utf-8").splitlines())}
    if len(states) != len(labels) or len({row["state_id"] for row in states}) != len(states):
        raise AssertionError("state and rack-label identities are not one-to-one")

    with OBSERVATIONS.open("x", encoding="utf-8", newline="\n") as observations, \
            ACTION_LABELS["development"].open("x", encoding="utf-8", newline="\n") as dev_labels, \
            ACTION_LABELS["heldout"].open("x", encoding="utf-8", newline="\n") as heldout_labels:
        for state in states:
            state_id = state["state_id"]
            label = labels[state_id]
            board = board_from_rows(state["board"])
            rack = rack_from_token(label["rack"])
            unseen = {str(key): int(value) for key, value in state["unseen"].items()}
            if sum(unseen.values()) != state["hidden_rack_size"] + state["bag_count"]:
                raise AssertionError(("public unseen conservation", state_id))
            if not all(unseen.get(token, 0) >= count for token, count in
                       Counter(
                           "?" if tile.is_blank else tile.letter for tile in rack
                       ).items()):
                raise AssertionError(("actual rack outside public unseen pool", state_id))
            legal = generate_plays(board, rack, lexicon)
            if not legal:
                raise AssertionError(("source state legal-play support changed", state_id, len(legal)))
            seed_hex = hashlib.sha256(f"M697-common-rng:{state_id}".encode()).hexdigest()[:16]
            sample_seed = int(seed_hex, 16) & ((1 << 63) - 1)
            order_bit = hashlib.sha256(f"M697-style-order:{state_id}".encode()).digest()[0] & 1
            styles = (TEMPERATURES if order_bit == 0 else tuple(reversed(TEMPERATURES)))
            for slot, (style, temperature) in enumerate(styles):
                move, legal_count = native_sample_softmax_reply(
                    board, rack, lexicon, temperature=temperature, seed=sample_seed
                )
                if (legal_count != len(legal) or move is None or move.kind != "play"
                        or move.placement_key() not in {
                    candidate.placement_key() for candidate in legal
                }):
                    raise AssertionError(("sampler returned illegal action", state_id, style))
                observation_id = f"{state_id}-{slot}"
                public_row = {
                    "schema_version": 1, "experiment_id": "M-697", "observation_id": observation_id,
                    "state_id": state_id, "pair_slot": slot, "split": state["split"],
                    "bag_count": state["bag_count"],
                    "board": state["board"], "unseen": state["unseen"],
                    "hidden_rack_size": state["hidden_rack_size"],
                    "move_placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
                    "move_score": move.score,
                }
                observations.write(json.dumps(public_row, separators=(",", ":")) + "\n")
                label_row = {"observation_id": observation_id, "state_id": state_id,
                             "style": style, "split": state["split"],
                             "source_seed": label["source_seed"], "rack": label["rack"]}
                label_stream = dev_labels if state["split"] == "development" else heldout_labels
                label_stream.write(json.dumps(label_row, separators=(",", ":")) + "\n")
        observations.flush()
        dev_labels.flush()
        heldout_labels.flush()
    output_manifest = {
        "experiment_id": "M-697", "status": "COMPLETE",
        "source_freeze_sha256": digest(freeze_path),
        "state_collection_manifest_sha256": digest(manifest_path),
        "public_observations": {"path": str(OBSERVATIONS.relative_to(ROOT)),
                                "sha256": digest(OBSERVATIONS), "bytes": OBSERVATIONS.stat().st_size,
                                "rows": len(states) * 2},
        "private_action_labels": {
            split: {"path": str(path.relative_to(ROOT)), "sha256": digest(path),
                    "bytes": path.stat().st_size,
                    "rows": sum(row["split"] == split for row in states) * 2}
            for split, path in ACTION_LABELS.items()
        },
        "styles_per_state": 2, "temperature_models": [4.0, 8.0],
        "common_random_numbers": "same native sampler seed for the paired T4/T8 actions per state",
    }
    out_path = EXP / "M-697_observation_manifest.json"
    if out_path.exists():
        raise SystemExit("M697 observation manifest already exists")
    out_path.write_text(json.dumps(output_manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output_manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
