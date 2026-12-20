"""M1215 bounded feasibility check of the exact M742 public reply cache."""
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
SEED = 12_150_001
PLIES = 10
PARENT_CAP_SECONDS = 120.0
PROGRESS = EXP / "M1215_m742_cached_reply_feasibility_progress.jsonl"
OUT = EXP / "M1215_m742_cached_reply_feasibility_results.json"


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
            raise RuntimeError("M1215 deterministic fixture ended before the root")
        legal = generate_plays(game.board, game.racks[game.turn], lexicon)
        if not legal:
            raise RuntimeError("M1215 deterministic fixture has no legal source move")
        game.apply(max(legal, key=lambda move: (move.score, tie_key(move))))
    if game.over:
        raise RuntimeError("M1215 deterministic fixture is terminal")
    view = game.public_view()
    roots = tuple(generate_plays(view.board, view.rack, lexicon))
    if len(roots) < adapter.ROOT_CANDIDATES:
        raise RuntimeError("M1215 public root has insufficient legal support")
    if game.tile_total() != 100 or game.blank_total() != 2:
        raise RuntimeError("M1215 fixture violates physical tile inventory")
    return game, roots, {
        "fixture_seed": SEED,
        "source_plies": len(game.history),
        "board_tile_count": game.board.tile_count(),
        "bag_count": len(game.bag),
        "root_legal_action_count": len(roots),
        "fixture_public_sha256": adapter._public_digest(game),
        "lexicon_sha256": _sha256(lex_path),
    }


def _run_profile() -> None:
    started = time.perf_counter()
    _progress({"stage": "fixture_build_started", "fixture_seed": SEED, "source_plies": PLIES})
    game, roots, public = _fixture()
    setup_seconds = time.perf_counter() - started
    _progress({
        "stage": "fixture_ready",
        "fixture_public_sha256": public["fixture_public_sha256"],
        "board_tile_count": public["board_tile_count"],
        "bag_count": public["bag_count"],
        "root_legal_action_count": public["root_legal_action_count"],
        "setup_seconds": setup_seconds,
    })

    tree_started = time.perf_counter()
    tree, structure = adapter.build_sampled_scrabble_subgame(game, roots)
    tree_seconds = time.perf_counter() - tree_started
    if structure["reply_support_requests"] != 6:
        raise AssertionError("M1215 did not build all six registered reply supports")
    if structure["reply_generation_calls"] != 4 or structure["reply_cache_hits"] != 2:
        raise AssertionError(f"unexpected exact-state cache activation: {structure}")
    if not all(structure[key] for key in (
        "worlds_0_1_same_opponent_rack",
        "world_2_opponent_rack_distinct",
        "root_action_support_identical",
    )):
        raise AssertionError(f"M1215 hidden-world structure failed: {structure}")
    _progress({
        "stage": "tree_built",
        "tree_seconds": tree_seconds,
        "reply_support_requests": structure["reply_support_requests"],
        "reply_generation_calls": structure["reply_generation_calls"],
        "reply_cache_hits": structure["reply_cache_hits"],
        "information_set_count": structure["information_set_count"],
        "decision_edge_count": structure["decision_edge_count"],
    })

    compile_started = time.perf_counter()
    compiled = subgame.compile_game(tree)
    compile_seconds = time.perf_counter() - compile_started
    arrays_finite = all(np.isfinite(getattr(compiled, name)).all() for name in (
        "payoff", "row_constraints", "row_rhs", "col_constraints", "col_rhs"))
    if not arrays_finite:
        raise ArithmeticError("M1215 sequence-form arrays contain non-finite values")
    _progress({
        "stage": "tree_compiled",
        "compile_seconds": compile_seconds,
        "matrix_shape": list(compiled.payoff.shape),
        "information_set_count": compiled.information_sets,
        "terminal_path_count": compiled.terminal_paths,
    })

    solve_started = time.perf_counter()
    value, _, _ = subgame._maximin(compiled)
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
    solve_seconds = time.perf_counter() - solve_started
    duality_gap = abs(value + opponent_value)
    if duality_gap > 1e-8:
        raise ArithmeticError(f"M1215 sequence-form duality gap {duality_gap}")

    result = {
        "experiment_id": "M1215",
        "status": "CACHED_FEASIBILITY_PASS",
        "fixture": public,
        "setup_seconds": setup_seconds,
        "tree_build_seconds": tree_seconds,
        "compile_seconds": compile_seconds,
        "two_lp_solve_seconds": solve_seconds,
        "reply_support_requests": structure["reply_support_requests"],
        "reply_generation_calls": structure["reply_generation_calls"],
        "reply_cache_hits": structure["reply_cache_hits"],
        "information_set_count": structure["information_set_count"],
        "terminal_path_count": compiled.terminal_paths,
        "matrix_shape": list(compiled.payoff.shape),
        "sequence_form_arrays_finite": arrays_finite,
        "duality_gap": duality_gap,
        "parent_wall_cap_seconds": PARENT_CAP_SECONDS,
        "hashes": {
            "m1215_runner.py": _sha256(Path(__file__)),
            "m1215_preregistration.md": _sha256(
                EXP / "M1215_m742_public_reply_cache_implementation_preregistration.md"),
            "m742_scrabble_adapter.py": _sha256(
                ROOT / "mitsake" / "scrabble_engine" / "m742_scrabble_adapter.py"),
            "m742_subgame.py": _sha256(
                ROOT / "mitsake" / "scrabble_engine" / "m742_subgame.py"),
        },
        "hidden_worlds_payoffs_policies_and_regrets": "not persisted",
        "strength_inference": "none; candidate-only adapter feasibility",
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _progress({"stage": "complete", "status": result["status"]})
    print(json.dumps(result, indent=2))


def main() -> None:
    if "--worker" in sys.argv:
        _run_profile()
        return
    if PROGRESS.exists() or OUT.exists():
        raise FileExistsError("refusing to overwrite M1215 progress or results")
    process = subprocess.Popen(
        [sys.executable, "-m", "scripts.m1215_m742_cached_reply_feasibility", "--worker"],
        cwd=Path(__file__).resolve().parents[1],
    )
    started = time.perf_counter()
    while process.poll() is None:
        if time.perf_counter() - started > PARENT_CAP_SECONDS:
            process.kill()
            process.wait()
            raise TimeoutError(f"M1215 exceeded parent wall cap {PARENT_CAP_SECONDS}s")
        time.sleep(0.05)
    if process.returncode != 0:
        raise RuntimeError(f"M1215 worker exited with code {process.returncode}")


if __name__ == "__main__":
    main()
