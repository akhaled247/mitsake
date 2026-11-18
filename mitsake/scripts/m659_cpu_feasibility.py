"""Frozen CPU feasibility probe for M659's factorized root/action evaluator."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import psutil
import torch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
LEXICON_PATH = ROOT / "lexicons" / "nwl23.txt"
PREREG = VAULT / "M-659_factorized_cpu_feasibility_preregistration.md"
AMENDMENT = VAULT / "M-659_factorized_cpu_freeze_amendment.md"
MODEL_SOURCE = ROOT / "scrabble_engine" / "factorized_value.py"
FEATURE_SOURCE = ROOT / "scripts" / "m657_dataset.py"
NATIVE_BRIDGE = ROOT / "scrabble_engine" / "native_bridge.py"
NATIVE_MOVEGEN = ROOT / "scrabble_native" / "src" / "movegen.rs"
NATIVE_LIB = ROOT / "scrabble_native" / "src" / "lib.rs"
SEEDS = tuple(range(65900001, 65900009))
PLY_TARGETS = (0, 5, 10, 15, 20, 25, 30, 35)
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sources() -> dict[str, Path]:
    paths = [Path(__file__).resolve(), MODEL_SOURCE, FEATURE_SOURCE, NATIVE_BRIDGE,
             NATIVE_MOVEGEN, NATIVE_LIB, PREREG, AMENDMENT, LEXICON_PATH]
    spec = importlib.util.find_spec("scrabble_native")
    if spec and spec.origin:
        paths.append(Path(spec.origin))
        if spec.submodule_search_locations:
            paths.extend(Path(spec.submodule_search_locations[0]).glob("scrabble_native*.pyd"))
    return {p.name: p for p in paths}


def freeze(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite freeze: {path}")
    manifest = {
        "experiment": "M659-factorized-cpu-feasibility",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seeds": list(SEEDS), "sampled_plies": list(PLY_TARGETS),
        "sources_sha256": {name: sha256(source) for name, source in sources().items()},
        "measurement": {"threads": 1, "warmups": 5, "repetitions": 30, "hard_cap_seconds": 1800},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def verify_freeze(path: Path) -> dict:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    current = {name: sha256(source) for name, source in sources().items()}
    if current != manifest["sources_sha256"]:
        raise RuntimeError("source hash differs from frozen manifest")
    return manifest


def action_tensors(view, actions):
    from scrabble_engine.evaluate import remaining_letters
    from scrabble_engine.tiles import Tile

    n = len(actions)
    squares = np.full((1, n, 7), -1, dtype=np.int64)
    letter_ids = np.zeros((1, n, 7), dtype=np.int64)
    blanks = np.zeros((1, n, 7), dtype=np.int64)
    features = np.zeros((1, n, 32), dtype=np.float32)
    for ai, move in enumerate(actions):
        if move.kind == "play":
            leave = remaining_letters(view.rack, move.placements)
            for j, placement in enumerate(move.placements):
                squares[0, ai, j] = placement.row * 15 + placement.col
                letter_ids[0, ai, j] = LETTERS.index(placement.letter)
                blanks[0, ai, j] = int(placement.is_blank)
            kind = 0
        elif move.kind == "exchange":
            leave = list(t.token() if not t.is_blank else "?" for t in view.rack)
            for letter in move.exchange:
                leave.remove(letter)
            kind = 1
            for j, letter in enumerate(move.exchange):
                squares[0, ai, j] = -2  # active physical tile slot, no board square
                letter_ids[0, ai, j] = LETTERS.index(letter)
                blanks[0, ai, j] = int(letter == "?")
        else:
            leave = ["?" if t.is_blank else t.letter for t in view.rack]
            kind = 2
        features[0, ai, kind] = 1.0
        features[0, ai, 3] = move.score / 100.0
        features[0, ai, 4] = len(move.placements if move.kind == "play" else move.exchange) / 7.0
        # The physical tile leave is represented as 27 normalized counts.
        for letter in leave:
            features[0, ai, 5 + LETTERS.index(letter)] += 1.0 / 7.0
    return tuple(torch.from_numpy(x) for x in (squares, letter_ids, blanks, features))


def make_positions(deadline: float):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    greedy = GreedyAgent()
    positions = []
    per_game = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        got = 0
        while not game.over and len(game.history) < 100:
            if time.monotonic() >= deadline:
                raise TimeoutError("hard cap while generating synthetic positions")
            ply = len(game.history)
            if ply in PLY_TARGETS:
                positions.append((seed, ply, game.public_view()))
                got += 1
            game.apply(greedy.choose(game.public_view()))
        per_game.append({"seed": seed, "sampled_positions": got, "plies": len(game.history)})
    if len(positions) < 32 or sum(x["sampled_positions"] > 0 for x in per_game) < 6:
        raise RuntimeError("did not meet preregistered minimum position coverage")
    return positions, per_game


def build_input(view, ply):
    from scrabble_engine.moves import generate_exchanges, pass_move
    from scrabble_engine.native_bridge import native_list_plays
    from scripts.m657_dataset import _features

    unseen = view.unseen
    start = time.perf_counter()
    planes, tile_counts, scalars = _features(
        view.board, list(view.rack), unseen, list(view.scores), view.player,
        view.bag_count, ply, view.consecutive_zeros, view.lexicon,
    )
    root_feature_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    actions = plays + generate_exchanges(view.rack, view.bag_count) + [pass_move()]
    move_generation_ms = (time.perf_counter() - start) * 1000
    if not actions:
        raise AssertionError("legal-action generator returned empty support")
    start = time.perf_counter()
    action_batch = action_tensors(view, actions)
    candidate_feature_ms = (time.perf_counter() - start) * 1000
    root = (torch.from_numpy(planes).float().unsqueeze(0),
            torch.from_numpy(tile_counts).float().unsqueeze(0),
            torch.from_numpy(scalars).float().unsqueeze(0))
    stages = {"root_feature_ms": root_feature_ms,
              "move_generation_ms": move_generation_ms,
              "candidate_feature_ms": candidate_feature_ms}
    return root, actions, action_batch, stages


def assert_native_legal_parity(view):
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_list_plays

    def signature(move):
        return (move.placement_key(), move.score)
    py_plays = generate_plays(view.board, view.rack, view.lexicon)
    native_plays = native_list_plays(view.board, view.rack, view.lexicon)
    py_set = {signature(move) for move in py_plays}
    native_set = {signature(move) for move in native_plays}
    if py_set != native_set or len(native_set) != len(native_plays):
        raise AssertionError(f"Python/native legal-play mismatch: {len(py_set)} vs {len(native_set)}")


def run(freeze_path: Path, out_path: Path, cap: float) -> None:
    if out_path.exists():
        raise FileExistsError(f"refusing to overwrite result: {out_path}")
    manifest = verify_freeze(freeze_path)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(65901)
    np.random.seed(65901)
    from scrabble_engine.factorized_value import FactorizedValueModel

    model = FactorizedValueModel().eval()
    param_count = sum(p.numel() for p in model.parameters())
    if param_count > 1_500_000:
        raise RuntimeError(f"parameter gate failed: {param_count}")
    deadline = time.monotonic() + cap
    positions, per_game = make_positions(deadline)
    # Initialize the already-built Rust trie once, as model/runtime loading is
    # outside per-decision latency; parity is checked on every frozen position.
    from scrabble_engine.native_bridge import native_list_plays
    native_list_plays(positions[0][2].board, positions[0][2].rack, positions[0][2].lexicon)
    process = psutil.Process()
    rows = []
    elapsed_start = time.monotonic()
    timed_out = False
    for seed, ply, view in positions:
        if time.monotonic() >= deadline:
            timed_out = True
            break
        assert_native_legal_parity(view)
        prep_start = time.perf_counter()
        root, actions, action_batch, stages = build_input(view, ply)
        prep_seconds = time.perf_counter() - prep_start
        with torch.inference_mode():
            for _ in range(5):
                if time.monotonic() >= deadline:
                    timed_out = True
                    break
                rc, sc = model.encode_root(*root)
                logits = model.score_actions(rc, sc, *action_batch)
            if timed_out:
                break
            scores = logits[:, 2] - logits[:, 0]
            expected = scores.detach().clone()
            if scores.shape != (len(actions),) or not torch.isfinite(scores).all():
                raise AssertionError("candidate output shape/finiteness failure")
            repeat_logits = model.score_actions(rc, sc, *action_batch)
            repeat = repeat_logits[:, 2] - repeat_logits[:, 0]
            if not torch.equal(expected, repeat):
                raise AssertionError("fixed-input model output is not deterministic")
            samples = []
            context_samples = []
            candidate_samples = []
            for repetition in range(30):
                if time.monotonic() >= deadline:
                    timed_out = True
                    break
                start = time.perf_counter()
                root_context, square_context = model.encode_root(*root)
                context_samples.append((time.perf_counter() - start) * 1000)
                start = time.perf_counter()
                action_logits = model.score_actions(root_context, square_context, *action_batch)
                candidate_samples.append((time.perf_counter() - start) * 1000)
                values = action_logits[:, 2] - action_logits[:, 0]
                if values.shape != (len(actions),) or not torch.isfinite(values).all():
                    raise AssertionError("inference output shape/finiteness failure")
                samples.append(context_samples[-1] + candidate_samples[-1])
            if timed_out:
                break
        rows.append({"seed": seed, "ply": ply, "legal_actions": len(actions),
                     "legal_plays": sum(a.kind == "play" for a in actions),
                     "prep_ms": prep_seconds * 1000, **stages,
                     "context_encoding_ms": context_samples,
                     "candidate_head_ms": candidate_samples, "inference_ms": samples,
                     "total_path_ms": [x + prep_seconds * 1000 for x in samples]})
    all_ms = [x for row in rows for x in row["total_path_ms"]]
    infer_ms = [x for row in rows for x in row["inference_ms"]]
    result = {
        "experiment": "M659-factorized-cpu-feasibility", "status": "INCOMPLETE" if timed_out else "COMPLETE",
        "elapsed_seconds": time.monotonic() - elapsed_start, "process_cap_seconds": cap,
        "freeze_sha256": sha256(freeze_path), "seed_summaries": per_game,
        "valid_positions": len(rows), "positions_generated": len(positions),
        "param_count": param_count,
        "peak_rss_bytes": getattr(process.memory_info(), "peak_wset", process.memory_info().rss),
        "python": sys.version, "pytorch": torch.__version__, "numpy": np.__version__,
        "platform": platform.platform(), "cpu": platform.processor(), "thread_count": 1,
        "timing_rows": rows,
        "total_path_ms": ({"p50": statistics.median(all_ms), "p95": float(np.percentile(all_ms, 95)), "max": max(all_ms)} if all_ms else None),
        "inference_only_ms": ({"p50": statistics.median(infer_ms), "p95": float(np.percentile(infer_ms, 95)), "max": max(infer_ms)} if infer_ms else None),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "timing_rows"}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("freeze", "run"))
    parser.add_argument("--freeze", type=Path, default=VAULT / "M-659_factorized_cpu_freeze_v9.json")
    parser.add_argument("--output", type=Path, default=VAULT / "M-659_factorized_cpu_results_v9.json")
    parser.add_argument("--cap-seconds", type=float, default=1800.0)
    args = parser.parse_args()
    if args.mode == "freeze":
        freeze(args.freeze)
    else:
        run(args.freeze, args.output, args.cap_seconds)


if __name__ == "__main__":
    main()
