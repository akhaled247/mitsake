"""One-shot M683 label-blind local public-root collector."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-683_implementation_freeze.json"
OUT = EXP / "M-683_public_cohort.json"
SEEDS = tuple(range(6830201, 6830241))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M683 implementation freeze is not active")
    for item in frozen["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M683 frozen source changed: {item['path']}")
    for path_key, size_key, hash_key in (
        ("native_extension", "native_bytes", "native_sha256"),
        ("lexicon_path", "lexicon_bytes", "lexicon_sha256"),
        ("leave_table_path", "leave_table_bytes", "leave_table_sha256"),
    ):
        path = Path(frozen[path_key])
        if path.stat().st_size != frozen[size_key] or digest(path) != frozen[hash_key]:
            raise SystemExit(f"M683 frozen input changed: {path_key}")
    if digest(EXP / "M-683_tier1_results.json") != frozen["tier1_result_sha256"]:
        raise SystemExit("M683 Tier 1 result artifact changed")
    if digest(EXP / "M-683_runtime_preflight.json") != frozen["runtime_preflight_sha256"]:
        raise SystemExit("M683 runtime preflight artifact changed")
    return frozen


class CaptureRandom:
    def __init__(self, game, delegate, seed, rows, captured):
        self.game = game
        self.delegate = delegate
        self.seed = seed
        self.rows = rows
        self.captured = captured

    def choose(self, view):
        game = self.game
        if (not self.captured[0] and not game.over and len(view.rack) == 7
                and 1 <= view.bag_count <= 3 and view.opponent_rack_size > 0):
            game.assert_tile_invariant()
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 4 <= len(plays) <= 40:
                self.rows.append({
                    "source_seed": self.seed,
                    "turn_index": len(game.history),
                    "player": view.player,
                    "scores": list(view.scores),
                    "consecutive_zeros": game.consecutive_zeros,
                    "board": [[None if cell is None else cell.token() for cell in line]
                              for line in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {k: int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": view.opponent_rack_size,
                    "bag_count": view.bag_count,
                    "legal_play_count": len(plays),
                    "public_history": [
                        {"player": event["player"], "notation": event["notation"],
                         "score": event["score"], "scores": list(event["scores"])}
                        for event in game.history
                    ],
                })
                self.captured[0] = True
        return self.delegate.choose(view)


def collect() -> None:
    frozen = verify_freeze()
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M683 public cohort: {OUT}")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    rows = []
    captured_seeds = set()
    started = time.monotonic()
    for index, seed in enumerate(SEEDS):
        game = Game.new(lexicon, seed=seed)
        captured = [False]
        agents = [
            CaptureRandom(game, RandomAgent(seed=seed * 2 + player), seed, rows, captured)
            for player in range(2)
        ]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over or game.end_reason == "turn_limit":
            raise RuntimeError(f"M683 source game incomplete at seed {seed}; retire full block")
        if captured[0]:
            captured_seeds.add(seed)
        if (index + 1) % 10 == 0:
            print(f"M683 collection {index+1}/40; eligible={len(captured_seeds)}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M683",
        "kind": "local NWL23 RandomAgent public roots; hidden racks and bag order excluded",
        "seed_range": [SEEDS[0], SEEDS[-1]],
        "development_seed_range": [SEEDS[0], SEEDS[19]],
        "heldout_seed_range": [SEEDS[20], SEEDS[-1]],
        "generator_policy": "two deterministic RandomAgent(mode=plays) seats",
        "lexicon_name": lexicon.name,
        "lexicon_sha256": digest(Path(lexicon.path)),
        "implementation_freeze_sha256": digest(FREEZE),
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "eligible_game_count": len(captured_seeds),
        "rows": rows,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["cohort_sha256"] = hashlib.sha256(canonical).hexdigest()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    collect()
