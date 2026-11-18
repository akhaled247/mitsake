"""M693 deterministic fixture collection and warmed-worker protocol preflight."""
from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FIXTURE = EXP / "M-693_fixture_6930001_retry1.json"
OUT = EXP / "M-693_worker_preflight.json"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))

from scrabble_engine.agents import RandomAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import (  # noqa: E402
    assert_public_row, public_transition_hash, serialize_move, serialize_view,
)
from m693_prediction_worker import predict  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402


def _fixture() -> dict:
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=6930001)
    agents = [RandomAgent(seed=6930001 * 2 + seat) for seat in (0, 1)]
    prior = {}
    row = None
    plies = 0
    while not game.over and plies < 120:
        actor = game.turn
        view = game.public_view(actor)
        old = prior.get(actor)
        if (old and old["move"].kind == "play" and view.bag_count in (1, 2, 3)
                and old["post_move_board"] != serialize_view(view)["board"]):
            row = {"source_seed": 6930001, "turn_index": plies,
                   "observer_seat": actor, "previous_view": old["view"],
                   "previous_move": serialize_move(old["move"]),
                   "current_view": serialize_view(view)}
            row["root_sha256"] = public_transition_hash(row)
            break
        move = agents[actor].choose(view)
        if move.kind == "play":
            board = view.board.copy()
            for p in move.placements:
                board.place(p.row, p.col, Tile(p.letter, p.is_blank))
            post_board = [[None if tile is None else tile.token() for tile in line]
                          for line in board.grid]
        else:
            post_board = None
        prior[actor] = {"view": serialize_view(view), "move": move,
                        "post_move_board": post_board}
        game.apply(move)
        plies += 1
    if row is None:
        raise RuntimeError("fixed M693 fixture seed yielded no eligible public transition")
    assert_public_row(row)
    if FIXTURE.exists():
        raise FileExistsError(FIXTURE)
    FIXTURE.write_text(json.dumps(row, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return row


async def _worker(arm: str, row: dict) -> dict:
    proc = await asyncio.create_subprocess_exec(
        sys.executable, str(ENGINE / "scripts/m693_prediction_worker.py"), arm,
        cwd=ENGINE, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        creationflags=getattr(__import__("subprocess"), "CREATE_NO_WINDOW", 0),
    )
    try:
        ready = await asyncio.wait_for(proc.stdout.readline(), timeout=30)
        ready_obj = json.loads(ready)
        if ready_obj != {"type": "READY", "arm": arm}:
            raise RuntimeError(f"bad READY handshake: {ready_obj}")
        limit = 1.2 if arm == "exact" else 0.5
        results = []
        for i in range(5):
            request = {"request_id": f"{arm}-{i}", "row": row}
            proc.stdin.write((json.dumps(request, sort_keys=True) + "\n").encode())
            await proc.stdin.drain()
            started = time.perf_counter()
            line = await asyncio.wait_for(proc.stdout.readline(), timeout=2.0)
            parent_ms = (time.perf_counter() - started) * 1000
            result = json.loads(line)
            if result.get("type") != "RESULT" or result.get("request_id") != request["request_id"]:
                raise RuntimeError(f"worker response mismatch: {result}")
            if result["arm"] != arm or result["elapsed_ms"] > limit:
                raise RuntimeError(f"registered call limit failed: {arm} {result['elapsed_ms']}")
            results.append({"request_id": result["request_id"],
                            "state_id": result["state_id"],
                            "elapsed_ms": result["elapsed_ms"],
                            "parent_after_dispatch_ms": parent_ms,
                            "probabilities": result["probabilities"]})
        proc.stdin.close()
        await asyncio.wait_for(proc.wait(), timeout=5)
        return {"arm": arm, "ready": True, "sequential_results": results}
    except BaseException:
        proc.kill()
        await proc.wait()
        raise


async def main_async() -> None:
    if OUT.exists():
        raise FileExistsError(OUT)
    row = _fixture()
    lexicon = get_cached_lexicon(default_lexicon_path())
    direct = {arm: predict(row, arm, lexicon) for arm in ("exact", "particle")}
    started = time.perf_counter()
    workers = {arm: await _worker(arm, row) for arm in ("exact", "particle")}
    # Full response vectors must be deterministic and stable for the repeated fixture.
    for arm, worker in workers.items():
        vectors = [x["probabilities"] for x in worker["sequential_results"]]
        if any(vector != vectors[0] for vector in vectors[1:]) or vectors[0] != direct[arm]["probabilities"]:
            raise RuntimeError(f"warmed {arm} output differs from direct-call fixture output")
    poisoned = dict(row, opponent_rack=["A"])
    try:
        predict(poisoned, "particle", lexicon)
    except ValueError:
        hidden_rejected = True
    else:
        raise RuntimeError("worker predictor accepted a hidden-state field")
    payload = {"experiment": "M693", "fixture_seed": 6930001,
               "fixture_sha256": __import__("hashlib").sha256(FIXTURE.read_bytes()).hexdigest(),
               "ready_handshake": True, "workers": workers,
               "direct_call_parity": True, "hidden_field_rejected": hidden_rejected,
               "status": "PASS", "elapsed_seconds": time.perf_counter() - started,
               "source_seed_frame_reserved": False}
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "workers"}, indent=2))


if __name__ == "__main__":
    asyncio.run(main_async())
