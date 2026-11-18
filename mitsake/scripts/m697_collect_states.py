"""One-shot local state generator for M697; emits public rows and a label sidecar."""
from __future__ import annotations

import hashlib
import json
import secrets
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MANIFEST = EXP / "M-697_state_collection_manifest.json"
PUBLIC = EXP / "M-697_public_states.jsonl"
LABELS = EXP / "M-697_hidden_rack_labels.jsonl"
DEV_RANGE = range(6976001, 6976501)
HELDOUT_RANGE = range(6977001, 6977501)
QUOTAS = {"development": {1: 13, 2: 13, 3: 14}, "heldout": {1: 20, 2: 20, 3: 20}}
WALL_CAP_SECONDS = 1800
MAX_TURNS = 300


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def board_token(board) -> list[str]:
    return ["".join("." if tile is None else tile.letter.lower() if tile.is_blank else tile.letter
                    for tile in row) for row in board.grid]


def rack_counts(rack) -> dict[str, int]:
    return dict(sorted(Counter("?" if tile.is_blank else tile.letter for tile in rack).items()))


def phase_quota_open(open_quotas: dict[int, int], bag_count: int) -> bool:
    return open_quotas.get(bag_count, 0) > 0


def select_state(seed: int, split: str, open_quotas: dict[int, int], lexicon):
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.tiles import rack_token

    game = Game.new(lexicon, seed=seed)
    agents = [RandomAgent(seed=seed * 2 + side + 1) for side in (0, 1)]
    for turn_index in range(MAX_TURNS):
        if game.over:
            break
        player = game.turn
        bag_count = len(game.bag)
        rack = tuple(game.racks[player])
        if (phase_quota_open(open_quotas, bag_count)
                and len(rack) == 7):
            legal = generate_plays(game.board, rack, lexicon)
            if legal:
                observer = 1 - player
                public_view = game.public_view(observer)
                state_id = f"{split}-state-{secrets.token_hex(16)}"
                public = {
                    "schema_version": 1, "experiment_id": "M-697", "state_id": state_id,
                    "split": split,
                    "board": board_token(game.board), "unseen": dict(sorted(public_view.unseen.items())),
                    "bag_count": bag_count, "hidden_rack_size": len(rack),
                }
                label = {"state_id": state_id, "rack": rack_token(rack), "observer": observer,
                         "actor": player, "split": split, "source_seed": seed,
                         "turn_index": turn_index}
                move = agents[player].choose(game.public_view(player))
                return public, label, move, bag_count
        move = agents[player].choose(game.public_view(player))
        game.apply(move)
    return None


def main() -> int:
    if MANIFEST.exists() or PUBLIC.exists() or LABELS.exists():
        raise SystemExit("M697 state collection is write-once")
    freeze_path = EXP / "M-697_retry3_implementation_freeze.json"
    if not freeze_path.is_file():
        raise SystemExit("M697 implementation freeze is required before local seed use")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M697 freeze status is not active")
    for item in freeze["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"]:
            raise SystemExit(f"frozen M697 source/input changed: {path}")

    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.monotonic()
    manifest = {"experiment_id": "M-697", "status": "RUNNING", "wall_cap_seconds": WALL_CAP_SECONDS,
                "freeze_sha256": digest(freeze_path), "splits": []}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    completed_splits: list[dict] = []
    try:
        with PUBLIC.open("x", encoding="utf-8", newline="\n") as public_stream, \
                LABELS.open("x", encoding="utf-8", newline="\n") as label_stream:
            for split, seeds in (("development", DEV_RANGE), ("heldout", HELDOUT_RANGE)):
                remaining = dict(QUOTAS[split])
                attempted = 0
                accepted: list[dict] = []
                for seed in seeds:
                    if not any(remaining.values()):
                        break
                    if time.monotonic() - started >= WALL_CAP_SECONDS:
                        raise TimeoutError("M697 source-generation wall cap exceeded")
                    attempted += 1
                    selected = select_state(seed, split, remaining, lexicon)
                    if selected is not None:
                        public, label, source_move, bag_count = selected
                        if remaining[bag_count] <= 0:
                            raise AssertionError(("collector selected a full phase quota", bag_count))
                        remaining[bag_count] -= 1
                        public_stream.write(json.dumps(public, separators=(",", ":")) + "\n")
                        label_stream.write(json.dumps(label, separators=(",", ":")) + "\n")
                        public_stream.flush()
                        label_stream.flush()
                        accepted.append({"state_id": public["state_id"], "bag_count": bag_count,
                                         "source_seed": seed})
                    current_split = {"split": split, "seed_range": [seeds.start, seeds.stop - 1],
                                     "seeds_attempted": attempted, "quota": QUOTAS[split],
                                     "remaining_quota": remaining, "accepted": accepted}
                    manifest["splits"] = [*completed_splits, current_split]
                    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                completed_splits.append(current_split)
        complete = all(not any(row["remaining_quota"].values()) for row in manifest["splits"])
        manifest.update(status="COMPLETE" if complete else "INFEASIBLE_COVERAGE",
                        elapsed_seconds=time.monotonic() - started,
                        public_states={"path": str(PUBLIC.relative_to(ROOT)), "sha256": digest(PUBLIC),
                                       "bytes": PUBLIC.stat().st_size},
                        hidden_labels={"path": str(LABELS.relative_to(ROOT)), "sha256": digest(LABELS),
                                       "bytes": LABELS.stat().st_size})
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(manifest, indent=2))
        return 0 if complete else 2
    except Exception as error:
        manifest.update(status="INCOMPLETE", failure=f"{type(error).__name__}: {error}",
                        elapsed_seconds=time.monotonic() - started)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise


if __name__ == "__main__":
    raise SystemExit(main())
