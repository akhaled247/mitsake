"""M644 exact native rank-one reply parity and runtime audit."""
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
from scrabble_engine.native_bridge import native_list_plays, native_rank_search_candidates
from scrabble_engine.tiles import Tile
from scrabble_engine.agents import _rank_search_candidates

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIXTURES = EXP / "M-644_reply_fixtures.json"
FREEZE = EXP / "M-644_implementation_freeze.json"
RESULT = EXP / "M-644_reply_argmax_results.json"
SEEDS = list(range(64410001, 64410013))
RACK_SEED_ROOT = 64420001
FIXTURE_COUNT = 12
REPEATS = 5
WALL_CAP_SECONDS = 900


def _id(move):
    return (move.kind, move.direction,
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
            move.score)


def _tile(token):
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _dump_board(board):
    return [[None if t is None else t.token() for t in row] for row in board.grid]


def _load_board(rows):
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
        policy_rng = random.Random(seed ^ 0x644A11)
        selected = None
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if ply >= 8 and view.bag_count >= 10 and len(view.rack) == 7 and len(plays) >= 40:
                root = max(plays, key=lambda m: _equity_key(view.board, view.rack, m, lex))
                reply_board = view.board.copy()
                for p in root.placements:
                    from scrabble_engine.tiles import Tile as TileType
                    reply_board.place(p.row, p.col, TileType(p.letter, p.is_blank))
                sample_rng = random.Random(RACK_SEED_ROOT + seed)
                tokens = [token for token, n in sorted(view.unseen.items()) for _ in range(n)]
                rack = [_tile(t) for t in sample_rng.sample(tokens, 7)]
                selected = {"fixture_id": f"m644-{seed}", "seed": seed, "ply": ply,
                            "board": _dump_board(reply_board), "rack": [t.token() for t in rack]}
                break
            if plays:
                ranked = sorted(plays, key=lambda m: _equity_key(view.board, view.rack, m, lex), reverse=True)
                game.apply(ranked[policy_rng.randrange(min(8, len(ranked)))])
            else:
                from scrabble_engine.moves import generate_exchanges, pass_move
                exchanges = generate_exchanges(view.rack, view.bag_count)
                game.apply(exchanges[0] if exchanges else pass_move())
        if selected is None:
            raise RuntimeError(f"fixture seed {seed} did not reach the fixed selector")
        fixtures.append(selected)
    data = {"experiment_id": "M-644", "stage": "FIXTURES_FROZEN_PENDING_SOURCE_FREEZE",
            "lexicon": {"name": lex.name, "path": lex.path}, "fixtures": fixtures,
            "seeds": SEEDS, "rack_seed_root": RACK_SEED_ROOT,
            "m643_inputs_used": False}
    FIXTURES.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fixtures": len(fixtures), "path": str(FIXTURES)}))


def freeze():
    if not FIXTURES.exists():
        raise SystemExit("collect fixtures first")
    data = json.loads(FIXTURES.read_text(encoding="utf-8"))
    if len(data["fixtures"]) != FIXTURE_COUNT or len({f["seed"] for f in data["fixtures"]}) != FIXTURE_COUNT:
        raise SystemExit("fixture count/identity gate failed")
    import scrabble_native
    paths = [Path(__file__), ROOT / "mitsake/scrabble_engine/agents.py",
             ROOT / "mitsake/scrabble_engine/evaluate.py", ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_native/src/search.rs", ROOT / "mitsake/scrabble_native/src/lib.rs",
             Path(scrabble_native.__file__)]
    hashes = {str(p.resolve().relative_to(ROOT.resolve())): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    result = {"experiment_id": "M-644", "status": "FROZEN_PRE_EVALUATION",
              "fixture_sha256": hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
              "source_sha256": hashes, "python": sys.version, "platform": sys.platform,
              "fixture_count": FIXTURE_COUNT, "repeats": REPEATS,
              "wall_cap_seconds": WALL_CAP_SECONDS, "m643_values_opened": False}
    FREEZE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "path": str(FREEZE)}))


def run():
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze["status"] != "FROZEN_PRE_EVALUATION" or hashlib.sha256(FIXTURES.read_bytes()).hexdigest() != freeze["fixture_sha256"]:
        raise SystemExit("fixture/source freeze mismatch")
    data = json.loads(FIXTURES.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(data["lexicon"]["path"])
    start = time.monotonic()
    records = []
    for fixture in data["fixtures"]:
        board = _load_board(fixture["board"])
        rack = tuple(_tile(t) for t in fixture["rack"])
        python_plays = generate_plays(board, rack, lex)
        rust_plays = native_list_plays(board, rack, lex)
        python_ids, rust_ids = {_id(m) for m in python_plays}, {_id(m) for m in rust_plays}
        if python_ids != rust_ids:
            raise RuntimeError(f"full legal generator parity failure: {fixture['fixture_id']}")
        if not rust_plays:
            raise RuntimeError("fixture has no legal reply; selector audit requires a play")
        reference = max(python_plays, key=lambda m: _equity_key(board, rack, m, lex))
        ranked = native_rank_search_candidates(
            type("ReplyView", (), {"board": board, "rack": rack, "lexicon": lex})(),
            candidates=1, candidate_pool="equity")
        if len(ranked) != 1:
            raise RuntimeError("native rank-one returned wrong candidate count")
        treatment = ranked[0]
        reference_value = equity(board, rack, reference, lexicon_name=lex.name)
        treatment_value = equity(board, rack, treatment, lexicon_name=lex.name)
        identity_match = _id(reference) == _id(treatment)
        value_match = reference_value == treatment_value

        # Warm both paths once; then collect five paired timings in alternating order.
        native_rank_search_candidates(type("ReplyView", (), {"board": board, "rack": rack, "lexicon": lex})(),
                                      candidates=1, candidate_pool="equity")
        native_list_plays(board, rack, lex)
        rank_ms, full_ms = [], []
        for i in range(REPEATS):
            if time.monotonic() - start > WALL_CAP_SECONDS:
                raise TimeoutError("M644 hard 900 second cap reached")
            order = ("rank", "full") if i % 2 == 0 else ("full", "rank")
            pair = {}
            for method in order:
                t0 = time.perf_counter()
                if method == "rank":
                    got = native_rank_search_candidates(
                        type("ReplyView", (), {"board": board, "rack": rack, "lexicon": lex})(),
                        candidates=1, candidate_pool="equity")
                    if len(got) != 1:
                        raise RuntimeError("native rank-one call failed")
                else:
                    moves = native_list_plays(board, rack, lex)
                    max(moves, key=lambda m: _equity_key(board, rack, m, lex))
                pair[method] = (time.perf_counter() - t0) * 1000
            rank_ms.append(pair["rank"])
            full_ms.append(pair["full"])
        ratio = statistics.median(full_ms) / statistics.median(rank_ms)
        records.append({"fixture_id": fixture["fixture_id"], "python_legal_count": len(python_plays),
                        "rust_legal_count": len(rust_plays), "full_legal_parity": True,
                        "rank_one_identity_match": identity_match, "rank_one_equity_match": value_match,
                        "reference_action": _id(reference), "rank_one_action": _id(treatment),
                        "reference_equity": reference_value, "rank_one_equity": treatment_value,
                        "rank_one_ms": rank_ms, "full_list_python_equity_ms": full_ms,
                        "fixture_speedup": ratio})
        if not identity_match or not value_match:
            raise RuntimeError(f"exact rank-one parity failure: {fixture['fixture_id']}")
        RESULT.write_text(json.dumps({"experiment_id": "M-644", "status": "PARTIAL",
                                     "fixture_sha256": freeze["fixture_sha256"], "records": records}, indent=2) + "\n", encoding="utf-8")
        print(f"{fixture['fixture_id']}: moves={len(rust_plays)} speedup={ratio:.2f}x parity=PASS")
    speedups = [r["fixture_speedup"] for r in records]
    final = {"experiment_id": "M-644", "status": "COMPLETE", "fixture_sha256": freeze["fixture_sha256"],
             "records": records, "median_fixture_speedup": statistics.median(speedups),
             "exact_identity_and_equity_parity": all(r["rank_one_identity_match"] and r["rank_one_equity_match"] for r in records),
             "full_python_rust_legal_parity": all(r["full_legal_parity"] for r in records),
             "parity_gate_pass": all(r["rank_one_identity_match"] and r["rank_one_equity_match"] for r in records),
             "runtime_gate_pass": statistics.median(speedups) >= 5.0,
             "m643_partial_values_opened": False, "elapsed_seconds": time.monotonic() - start}
    RESULT.write_text(json.dumps(final, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: final[k] for k in ("status", "median_fixture_speedup", "parity_gate_pass", "runtime_gate_pass", "elapsed_seconds")}, indent=2))


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("collect", "freeze", "run"):
        raise SystemExit("usage: m644_exact_reply_argmax_audit.py {collect|freeze|run}")
    {"collect": collect, "freeze": freeze, "run": run}[sys.argv[1]]()


if __name__ == "__main__":
    main()
