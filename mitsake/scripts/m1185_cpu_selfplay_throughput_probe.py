"""Profile local CPU throughput for native-top-k NWL23 self-play generation."""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_topk_static_equity

EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXPERIMENTS / "M1185_cpu_selfplay_throughput_games.jsonl"
RESULT = EXPERIMENTS / "M1185_cpu_selfplay_throughput_results.json"
LEX = None


def _init_worker(path: str) -> None:
    global LEX
    LEX = Lexicon(Path(path).read_text(encoding="utf-8").splitlines(), name="NWL23", path=path)


def _run_game(arg: tuple[int, int]) -> dict:
    seed, style = arg
    rng = random.Random(seed ^ 0x4D31313835)
    game = Game.new(LEX, seed=seed)
    rows = []
    ply = 0
    while not game.over and ply < 180:
        view = game.public_view()
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=8)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if ranked:
            count = (2, 4, 8)[style]
            pool = ranked[:min(count, len(ranked))]
            if style == 0:
                move = pool[0][1]
            else:
                exponent = 0.65 + 0.25 * style
                move = rng.choices(
                    [candidate for _, candidate in pool],
                    weights=[1.0 / (index + 1) ** exponent for index in range(len(pool))],
                    k=1,
                )[0]
        elif exchanges:
            move = exchanges[rng.randrange(len(exchanges))]
        else:
            move = pass_move()
        actor = view.player
        leave = [tile.token() for tile in view.rack]
        if move.kind == "play":
            for placement in move.placements:
                token = "?" if placement.is_blank else placement.letter.upper()
                for index, tile in enumerate(leave):
                    if tile.upper() == token:
                        leave.pop(index)
                        break
        elif move.kind == "exchange":
            for letter in move.exchange:
                for index, tile in enumerate(leave):
                    if tile.upper() == letter:
                        leave.pop(index)
                        break
        game.apply(move)
        board = "".join("." if tile is None else tile.token()
                        for row in game.board.grid for tile in row)
        if not game.over:
            rows.append({
                "game_seed": seed, "ply": ply, "actor": actor,
                "board": board, "leave": leave,
                "rack": [tile.token() for tile in game.racks[actor]],
                "scores": list(game.scores), "bag": len(game.bag),
                "kind": move.kind, "move_score": int(getattr(move, "score", 0)),
            })
        ply += 1
    if not game.over:
        raise RuntimeError(f"game {seed} exceeded 180 plies")
    game.assert_tile_invariant()
    for row in rows:
        margin_now = row["scores"][row["actor"]] - row["scores"][1-row["actor"]]
        terminal = game.scores[row["actor"]] - game.scores[1-row["actor"]]
        row["residual"] = terminal - margin_now
        row["wdl"] = 1 if terminal > 0 else (0 if terminal == 0 else -1)
    return {
        "seed": seed,
        "style": style,
        "scores": list(game.scores),
        "plies": ply,
        "terminal": game.end_reason,
        "winner": None if game.scores[0] == game.scores[1] else int(game.scores[1] > game.scores[0]),
        "rows": rows,
    }


def main() -> int:
    if OUTPUT.exists() or RESULT.exists():
        raise FileExistsError("refusing to overwrite M1185 artifacts")
    lexicon_path = default_lexicon_path()
    lex_sha = hashlib.sha256(lexicon_path.read_bytes()).hexdigest()
    source_path = Path(__file__).resolve()
    source_sha = hashlib.sha256(source_path.read_bytes()).hexdigest()
    native_dir = ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = sorted(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError(f"expected one native extension, found {len(native_files)}")
    native_sha = hashlib.sha256(native_files[0].read_bytes()).hexdigest()
    work = [(118500000 + index, index % 3) for index in range(120)]
    started = time.perf_counter()
    completed = []
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps({
            "header": {
                "experiment_id": "M1185",
                "seed_start": 118500000,
                "games": 120,
                "workers": 4,
                "styles": {"0": "greedy_top2", "1": "stochastic_top4", "2": "stochastic_top8"},
                "lexicon_sha256": lex_sha,
                "native_binary_sha256": native_sha,
                "runner_sha256": source_sha,
            }
        }) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
        with ProcessPoolExecutor(max_workers=4, initializer=_init_worker, initargs=(str(lexicon_path),)) as pool:
            for result in pool.map(_run_game, work, chunksize=1):
                stream.write(json.dumps(result, separators=(",", ":")) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
                completed.append(result)
                if len(completed) % 20 == 0:
                    print(f"completed {len(completed)}/120 games", flush=True)
    elapsed = time.perf_counter() - started
    if len(completed) != 120:
        raise RuntimeError(f"completed {len(completed)} games, expected 120")
    positions = sum(len(result["rows"]) for result in completed)
    result = {
        "experiment_id": "M1185",
        "status": "COMPLETE_FEASIBILITY_PROBE",
        "seed_start": 118500000,
        "seed_end": 118500119,
        "games": len(completed),
        "positions": positions,
        "elapsed_seconds": elapsed,
        "games_per_hour": len(completed) / elapsed * 3600.0,
        "positions_per_hour": positions / elapsed * 3600.0,
        "mean_positions_per_game": positions / len(completed),
        "workers": 4,
        "lexicon_sha256": lex_sha,
        "native_binary_sha256": native_sha,
        "runner_sha256": source_sha,
        "games_artifact": str(OUTPUT.relative_to(ROOT)),
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
