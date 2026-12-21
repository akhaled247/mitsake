"""Generate local M1243 games with the frozen M1122 policy mixture."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
import m1122_leaf_selfplay as generator  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-seed", type=int, required=True)
    parser.add_argument("--games", type=int, required=True)
    parser.add_argument("--split", choices=("train", "validation", "heldout", "smoke"), required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lexicon", type=Path, default=generator.default_lexicon_path())
    args = parser.parse_args()
    if args.games < 1:
        raise SystemExit("games must be positive")
    if args.split == "smoke" and args.games != 1:
        raise SystemExit("smoke output must contain exactly one game")
    source = Path(generator.__file__)
    tasks = [(seed, args.split, (seed - args.start_seed) % 3)
             for seed in range(args.start_seed, args.start_seed + args.games)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        header = {
            "header": {
                "experiment": "M1243",
                "split": args.split,
                "seed_start": args.start_seed,
                "games": args.games,
                "generator": str(source.name),
                "generator_sha256": sha(source),
                "lexicon_sha256": sha(args.lexicon),
                "policy": "M1122 native top-2/top-4/top-8 mixture; deterministic per-game style",
                "schema": "M1122 post-action board, actor post-refill rack, actor-relative final WDL",
            }
        }
        out.write(json.dumps(header, separators=(",", ":")) + "\n")
        out.flush()
        with ProcessPoolExecutor(
            max_workers=args.workers,
            initializer=generator.init_worker,
            initargs=(str(args.lexicon),),
        ) as pool:
            for done, game in enumerate(pool.map(generator.run_game, tasks, chunksize=1), 1):
                if game["split"] != args.split:
                    raise RuntimeError("worker returned a different split")
                out.write(json.dumps(game, separators=(",", ":"), allow_nan=False) + "\n")
                out.flush()
                if done % 50 == 0 or done == args.games:
                    print(f"M1243 {args.split} {done}/{args.games}", flush=True)


if __name__ == "__main__":
    main()
