"""M645 streaming exact best-equity reply parity and runtime audit."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_best_play_static_equity, native_list_plays
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIXTURES = EXP / "M-645_reply_fixtures.json"
FREEZE = EXP / "M-645_implementation_freeze.json"
RESULT = EXP / "M-645_streaming_reply_results.json"
SEEDS = list(range(64510001, 64510013))
RACK_SEED_ROOT = 64520001
REPEATS = 5
HARD_CAP_SECONDS = 900


def _tile(token):
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _move_id(move):
    return (move.kind, move.direction,
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
            move.score)


def _board_tokens(board):
    return [[None if tile is None else tile.token() for tile in row] for row in board.grid]


def _board_from_tokens(rows):
    from scrabble_engine.board import Board
    board = Board()
    for r, row in enumerate(rows):
        for c, token in enumerate(row):
            if token is not None:
                board.grid[r][c] = _tile(token)
    board.sync_placed_count()
    return board


def _equity_key(board, rack, move, lex):
    return (equity(board, rack, move, lexicon_name=lex.name), move.score, tie_key(move))


def collect():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    fixtures = []
    for seed in SEEDS:
        game = Game.new(lex, seed=seed)
        policy_rng = random.Random(seed ^ 0x645A11)
        fixture = None
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if ply >= 8 and view.bag_count >= 10 and len(view.rack) == 7 and len(plays) >= 40:
                root = max(plays, key=lambda m: _equity_key(view.board, view.rack, m, lex))
                reply_board = view.board.copy()
                for p in root.placements:
                    reply_board.place(p.row, p.col, Tile(p.letter, p.is_blank))
                rack_rng = random.Random(RACK_SEED_ROOT + seed)
                tile_pool = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
                sampled_rack = [_tile(t) for t in rack_rng.sample(tile_pool, 7)]
                fixture = {"fixture_id": f"m645-{seed}", "seed": seed, "ply": ply,
                           "board": _board_tokens(reply_board), "rack": [t.token() for t in sampled_rack]}
                break
            if plays:
                ranked = sorted(plays, key=lambda m: _equity_key(view.board, view.rack, m, lex), reverse=True)
                game.apply(ranked[policy_rng.randrange(min(8, len(ranked)))])
            else:
                from scrabble_engine.moves import generate_exchanges, pass_move
                options = generate_exchanges(view.rack, view.bag_count)
                game.apply(options[0] if options else pass_move())
        if fixture is None:
            raise RuntimeError(f"M645 fixture selector failed for {seed}")
        fixtures.append(fixture)
    data = {"experiment_id": "M-645", "stage": "FIXTURES_FROZEN_PENDING_SOURCE_FREEZE",
            "lexicon": {"name": lex.name, "path": lex.path}, "fixtures": fixtures,
            "seeds": SEEDS, "rack_seed_root": RACK_SEED_ROOT, "m643_m644_inputs_used": False}
    FIXTURES.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fixtures": len(fixtures), "path": str(FIXTURES)}))


def freeze():
    data = json.loads(FIXTURES.read_text(encoding="utf-8"))
    if len(data.get("fixtures", [])) != 12 or len({f["seed"] for f in data["fixtures"]}) != 12:
        raise SystemExit("M645 fixture count/seed integrity failure")
    import scrabble_native
    paths = [Path(__file__), ROOT / "mitsake/scrabble_engine/evaluate.py",
             ROOT / "mitsake/scrabble_engine/game.py", ROOT / "mitsake/scrabble_engine/moves.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/movegen.rs",
             ROOT / "mitsake/scrabble_native/src/lib.rs", Path(scrabble_native.__file__)]
    source_hashes = {str(p.resolve().relative_to(ROOT.resolve())): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    payload = {"experiment_id": "M-645", "status": "FROZEN_PRE_EVALUATION",
               "fixture_sha256": hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
               "source_sha256": source_hashes, "python": sys.version, "platform": sys.platform,
               "fixture_count": 12, "repeats": REPEATS, "hard_cap_seconds": HARD_CAP_SECONDS,
               "m643_m644_outcomes_opened": False}
    FREEZE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "path": str(FREEZE)}))


def run():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["status"] != "FROZEN_PRE_EVALUATION" or hashlib.sha256(FIXTURES.read_bytes()).hexdigest() != frozen["fixture_sha256"]:
        raise SystemExit("M645 fixture freeze mismatch")
    data = json.loads(FIXTURES.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(data["lexicon"]["path"])
    started = time.monotonic()
    records = []
    for fixture in data["fixtures"]:
        board = _board_from_tokens(fixture["board"])
        rack = tuple(_tile(t) for t in fixture["rack"])
        python_plays = generate_plays(board, rack, lex)
        native_plays = native_list_plays(board, rack, lex)
        python_ids, native_ids = {_move_id(m) for m in python_plays}, {_move_id(m) for m in native_plays}
        if python_ids != native_ids:
            raise RuntimeError(f"Python/Rust legal identity mismatch: {fixture['fixture_id']}")
        if not python_plays:
            raise RuntimeError(f"empty reply fixture: {fixture['fixture_id']}")
        reference = max(python_plays, key=lambda m: _equity_key(board, rack, m, lex))
        streaming = native_best_play_static_equity(board, rack, lex).best
        if streaming is None:
            raise RuntimeError(f"streaming argmax returned no action: {fixture['fixture_id']}")
        reference_equity = equity(board, rack, reference, lexicon_name=lex.name)
        streaming_equity = equity(board, rack, streaming, lexicon_name=lex.name)
        identity_ok = _move_id(reference) == _move_id(streaming)
        equity_ok = reference_equity == streaming_equity
        if not identity_ok or not equity_ok:
            raise RuntimeError(f"streaming exact argmax parity failed: {fixture['fixture_id']}")

        native_best_play_static_equity(board, rack, lex)
        native_list_plays(board, rack, lex)
        treatment_ms, baseline_ms = [], []
        for repeat in range(REPEATS):
            if time.monotonic() - started > HARD_CAP_SECONDS:
                raise TimeoutError("M645 hard 900-second cap reached")
            order = ("stream", "full") if repeat % 2 == 0 else ("full", "stream")
            elapsed = {}
            for method in order:
                t0 = time.perf_counter()
                if method == "stream":
                    result = native_best_play_static_equity(board, rack, lex)
                    if result.best is None:
                        raise RuntimeError("streaming native call returned no action")
                else:
                    all_moves = native_list_plays(board, rack, lex)
                    max(all_moves, key=lambda m: _equity_key(board, rack, m, lex))
                elapsed[method] = (time.perf_counter() - t0) * 1000.0
            treatment_ms.append(elapsed["stream"])
            baseline_ms.append(elapsed["full"])
        speedup = statistics.median(baseline_ms) / statistics.median(treatment_ms)
        records.append({"fixture_id": fixture["fixture_id"], "legal_count": len(python_plays),
                        "python_rust_legal_parity": True, "exact_action_parity": identity_ok,
                        "exact_equity_parity": equity_ok, "reference_action": _move_id(reference),
                        "streaming_action": _move_id(streaming), "reference_equity": reference_equity,
                        "streaming_equity": streaming_equity, "streaming_ms": treatment_ms,
                        "full_list_python_equity_ms": baseline_ms, "fixture_speedup": speedup})
        RESULT.write_text(json.dumps({"experiment_id": "M-645", "status": "PARTIAL",
                                     "fixture_sha256": frozen["fixture_sha256"], "records": records}, indent=2) + "\n", encoding="utf-8")
        print(f"{fixture['fixture_id']}: moves={len(python_plays)} speedup={speedup:.2f}x parity=PASS")
    ratios = [r["fixture_speedup"] for r in records]
    median_speedup = statistics.median(ratios)
    final = {"experiment_id": "M-645", "status": "COMPLETE", "fixture_sha256": frozen["fixture_sha256"],
             "records": records, "median_fixture_speedup": median_speedup,
             "exact_action_and_equity_parity": all(r["exact_action_parity"] and r["exact_equity_parity"] for r in records),
             "full_python_rust_legal_parity": all(r["python_rust_legal_parity"] for r in records),
             "parity_gate_pass": all(r["exact_action_parity"] and r["exact_equity_parity"] for r in records),
             "runtime_gate_pass": median_speedup >= 5.0,
             "m643_m644_outcomes_opened": False, "elapsed_seconds": time.monotonic() - started}
    RESULT.write_text(json.dumps(final, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: final[k] for k in ("status", "median_fixture_speedup", "parity_gate_pass", "runtime_gate_pass", "elapsed_seconds")}, indent=2))


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("collect", "freeze", "run"):
        raise SystemExit("usage: m645_streaming_exact_reply_audit.py {collect|freeze|run}")
    {"collect": collect, "freeze": freeze, "run": run}[sys.argv[1]]()


if __name__ == "__main__":
    main()
