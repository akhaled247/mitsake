"""M1214 bounded profile of exact public-state caching for M742 reply movegen."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from scrabble_engine import m742_scrabble_adapter as adapter
from scrabble_engine import m742_subgame as subgame
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key


ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEED = 12_140_001
PLIES = 10
PROGRESS = EXP / "M1214_m742_information_set_reply_cache_progress.jsonl"
OUT = EXP / "M1214_m742_information_set_reply_cache_results.json"
WALL_CAP_SECONDS = 120.0


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _progress(record: dict) -> None:
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")


def _fixture() -> tuple[Game, tuple, dict]:
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lex_path))
    game = Game.new(lexicon, seed=SEED)
    for _ in range(PLIES):
        if game.over:
            raise RuntimeError("M1214 deterministic fixture ended before the root")
        legal = generate_plays(game.board, game.racks[game.turn], lexicon)
        if not legal:
            raise RuntimeError("M1214 deterministic fixture has no legal source move")
        game.apply(max(legal, key=lambda move: (move.score, tie_key(move))))
    if game.over:
        raise RuntimeError("M1214 deterministic fixture is terminal")
    view = game.public_view()
    root_plays = tuple(generate_plays(view.board, view.rack, lexicon))
    if len(root_plays) < adapter.ROOT_CANDIDATES:
        raise RuntimeError("M1214 public root has insufficient legal support")
    public = {
        "fixture_seed": SEED,
        "source_plies": len(game.history),
        "board_tile_count": game.board.tile_count(),
        "bag_count": len(game.bag),
        "root_legal_action_count": len(root_plays),
        "fixture_public_sha256": adapter._public_digest(game),
        "lexicon_sha256": _sha256(lex_path),
    }
    return game, root_plays, public


def _solve_parts(tree):
    started = time.perf_counter()
    compiled = subgame.compile_game(tree)
    compile_seconds = time.perf_counter() - started

    started = time.perf_counter()
    value, row_plan, _ = subgame._maximin(compiled)
    swapped = subgame.CompiledGame(
        payoff=-compiled.payoff.T,
        row_sequences=compiled.col_sequences,
        col_sequences=compiled.row_sequences,
        row_constraints=compiled.col_constraints,
        row_rhs=compiled.col_rhs,
        col_constraints=compiled.row_constraints,
        col_rhs=compiled.row_rhs,
        information_sets=compiled.information_sets,
        terminal_paths=compiled.terminal_paths,
    )
    opponent_value, _, _ = subgame._maximin(swapped)
    lp_seconds = time.perf_counter() - started
    gap = abs(value + opponent_value)
    if gap > 1e-8:
        raise ArithmeticError(f"M1214 sequence-form duality gap {gap}")
    return compiled, value, row_plan, gap, compile_seconds, lp_seconds


def _build_once(game: Game, root_plays: tuple, *, cached: bool) -> dict:
    original_generate = adapter.generate_plays
    calls = 0
    hits = 0
    cache: dict[tuple, tuple] = {}

    def counted(board, rack, lexicon):
        nonlocal calls
        calls += 1
        return original_generate(board, rack, lexicon)

    def memoized(board, rack, lexicon):
        nonlocal calls, hits
        calls += 1
        key = (
            board.fingerprint(),
            tuple(sorted(adapter._token(tile) for tile in rack)),
            id(lexicon),
        )
        moves = cache.get(key)
        if moves is not None:
            hits += 1
            return list(moves)
        moves = tuple(original_generate(board, rack, lexicon))
        cache[key] = moves
        return list(moves)

    adapter.generate_plays = memoized if cached else counted
    try:
        started = time.perf_counter()
        tree, structure = adapter.build_sampled_scrabble_subgame(game, root_plays)
        build_seconds = time.perf_counter() - started
        compiled, value, row_plan, gap, compile_seconds, lp_seconds = _solve_parts(tree)
    finally:
        adapter.generate_plays = original_generate
    return {
        "tree": tree,
        "compiled": compiled,
        "value": value,
        "row_plan": row_plan,
        "duality_gap": gap,
        "structure": structure,
        "build_seconds": build_seconds,
        "compile_seconds": compile_seconds,
        "two_lp_seconds": lp_seconds,
        "movegen_calls": calls,
        "cache_hits": hits,
    }


def _semantic_equal(left: dict, right: dict) -> bool:
    a, b = left["compiled"], right["compiled"]
    arrays_equal = all(np.array_equal(getattr(a, name), getattr(b, name)) for name in (
        "payoff", "row_constraints", "row_rhs", "col_constraints", "col_rhs"))
    structure_equal = (
        a.row_sequences == b.row_sequences
        and a.col_sequences == b.col_sequences
        and a.information_sets == b.information_sets
        and a.terminal_paths == b.terminal_paths
        and left["structure"] == right["structure"]
        and abs(left["value"] - right["value"]) <= 1e-8
        and left["duality_gap"] <= 1e-8
        and right["duality_gap"] <= 1e-8
    )
    return arrays_equal and structure_equal


def _run_profile() -> None:
    started = time.perf_counter()
    _progress({"stage": "fixture_build_started", "fixture_seed": SEED, "source_plies": PLIES})
    game, root_plays, public = _fixture()
    setup_seconds = time.perf_counter() - started
    _progress({
        "stage": "fixture_ready",
        "fixture_public_sha256": public["fixture_public_sha256"],
        "board_tile_count": public["board_tile_count"],
        "bag_count": public["bag_count"],
        "root_legal_action_count": public["root_legal_action_count"],
        "setup_seconds": setup_seconds,
    })
    order = (False, True, True, False, False, True)
    pairs = []
    semantic_parity = True
    for index in range(0, len(order), 2):
        arms = []
        for cached in order[index:index + 2]:
            result = _build_once(game, root_plays, cached=cached)
            arms.append(result)
            record = {
                "pair": index // 2,
                "arm": "cached" if cached else "baseline",
                "build_seconds": result["build_seconds"],
                "compile_seconds": result["compile_seconds"],
                "two_lp_seconds": result["two_lp_seconds"],
                "movegen_calls": result["movegen_calls"],
                "cache_hits": result["cache_hits"],
                "information_sets": result["compiled"].information_sets,
                "terminal_paths": result["compiled"].terminal_paths,
                "duality_gap": result["duality_gap"],
            }
            _progress(record)
        base, candidate = (arms[0], arms[1]) if not order[index] else (arms[1], arms[0])
        equal = _semantic_equal(base, candidate)
        semantic_parity = semantic_parity and equal
        pairs.append({
            "pair": index // 2,
            "order": ["cached" if order[index] else "baseline",
                      "cached" if order[index + 1] else "baseline"],
            "semantic_parity": equal,
            "baseline_build_seconds": base["build_seconds"],
            "cached_build_seconds": candidate["build_seconds"],
            "baseline_compile_seconds": base["compile_seconds"],
            "cached_compile_seconds": candidate["compile_seconds"],
            "baseline_two_lp_seconds": base["two_lp_seconds"],
            "cached_two_lp_seconds": candidate["two_lp_seconds"],
            "baseline_movegen_calls": base["movegen_calls"],
            "cached_movegen_calls": candidate["movegen_calls"],
            "cached_hits": candidate["cache_hits"],
        })
    ratios = [pair["cached_build_seconds"] / pair["baseline_build_seconds"] for pair in pairs]
    ordered = sorted(ratios)
    median_ratio = ordered[len(ordered) // 2]
    cache_hits = sum(pair["cached_hits"] for pair in pairs)
    wall = time.perf_counter() - started
    passed = semantic_parity and cache_hits > 0 and median_ratio <= 0.90
    result = {
        "experiment_id": "M1214",
        "status": "PERFORMANCE_KEEP" if passed else "NO_PERFORMANCE_ADVANCE",
        "fixture": public,
        "fixture_setup_seconds": setup_seconds,
        "pairs": pairs,
        "cached_to_baseline_build_wall_ratios": ratios,
        "median_cached_to_baseline_build_wall_ratio": median_ratio,
        "all_semantics_equal": semantic_parity,
        "total_cache_hits": cache_hits,
        "performance_gate": "exact semantic parity, at least one cache hit, median build ratio <= 0.90",
        "total_wall_seconds": wall,
        "results_sha256": {
            "m1214_profile.py": _sha256(Path(__file__)),
            "m1214_preregistration.md": _sha256(
                EXP / "M1214_m742_information_set_reply_cache_preregistration.md"),
            "m742_scrabble_adapter.py": _sha256(
                ROOT / "mitsake" / "scrabble_engine" / "m742_scrabble_adapter.py"),
            "m742_subgame.py": _sha256(
                ROOT / "mitsake" / "scrabble_engine" / "m742_subgame.py"),
        },
        "hidden_worlds_payoffs_policies_and_regrets": "not persisted",
        "strength_inference": "none; one-fixture adapter performance diagnostic",
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def main() -> None:
    if "--worker" in sys.argv:
        _run_profile()
        return
    if PROGRESS.exists() or OUT.exists():
        raise FileExistsError("refusing to overwrite M1214 progress or results")
    process = subprocess.Popen(
        [sys.executable, "-m", "scripts.m1214_m742_information_set_reply_cache_profile", "--worker"],
        cwd=Path(__file__).resolve().parents[1],
    )
    started = time.perf_counter()
    while process.poll() is None:
        elapsed = time.perf_counter() - started
        if elapsed > WALL_CAP_SECONDS:
            process.kill()
            process.wait()
            raise TimeoutError(f"M1214 profile exceeded parent wall cap {WALL_CAP_SECONDS}s")
        time.sleep(0.05)
    if process.returncode != 0:
        raise RuntimeError(f"M1214 profile worker exited {process.returncode}")


if __name__ == "__main__":
    main()
