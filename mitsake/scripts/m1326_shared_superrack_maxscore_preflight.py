"""M1326 ordinary-state shared-super-rack max-score feasibility screen."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1326_shared_superrack_maxscore_preflight_preregistration.md"
OUTPUT = EXP / "M1326_shared_superrack_maxscore_preflight.json"
GAME_SEEDS = tuple(range(13260001, 13260017))
WORLDS_PER_ROOT = 8
RACKS_PER_PAIR = 2
TIMED_REPEATS = 3
WORLD_NAMESPACE = "M13260210"

sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_best_play,
    native_list_plays,
    native_max_play_score_batch,
    native_softmax_action_probabilities_shared_superrack,
)
from scrabble_engine.tiles import Tile  # noqa: E402
from scrabble_engine.m683_rollout import physical_assignment  # noqa: E402


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(block)
    return hasher.hexdigest()


def source_freeze() -> dict:
    import scrabble_native

    paths = (
        Path(__file__).resolve(), PREREG,
        ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_engine/move_gen_context.py",
        ROOT / "scrabble_engine/m683_rollout.py",
        REPO / "mitsake/scrabble_native/src/evaluate.rs",
        REPO / "mitsake/scrabble_native/src/lib.rs",
        REPO / "mitsake/scrabble_native/src/movegen.rs",
    )
    extension = Path(scrabble_native.__file__).resolve()
    return {
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, check=True,
            capture_output=True, text=True,
        ).stdout.strip(),
        "source_sha256": {p.relative_to(REPO).as_posix(): digest(p) for p in paths},
        "native_extension": {"filename": extension.name, "sha256": digest(extension)},
    }


def token(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def to_tiles(tokens) -> tuple[Tile, ...]:
    return tuple(Tile("?", True) if value == "?" else Tile(value) for value in tokens)


def collect_post_root(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            best = native_best_play(view.board, view.rack, lexicon).best
            if best is None:
                return None
            game.apply(best)
            return view, game.board.copy()
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None


def super_rack(racks: list[tuple[Tile, ...]]) -> tuple[tuple[Tile, ...], int]:
    counts = [Counter(token(tile) for tile in rack) for rack in racks]
    tokens = sorted(set(counts[0]) | set(counts[1]))
    overlap = sum(min(counts[0][item], counts[1][item]) for item in tokens)
    result = tuple(
        Tile("?", True) if item == "?" else Tile(item)
        for item in tokens for _ in range(max(counts[0][item], counts[1][item]))
    )
    return result, overlap


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)]


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    if not PREREG.is_file():
        raise SystemExit("M1326 preregistration missing")
    started = time.perf_counter()
    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    for seed in GAME_SEEDS:
        collected = collect_post_root(seed, lexicon)
        if collected is None:
            raise RuntimeError("could not collect a qualifying post-root board")
        view, board = collected
        rack_samples = []
        for world in range(WORLDS_PER_ROOT):
            seed_bytes = hashlib.sha256(f"{WORLD_NAMESPACE}:{seed}:{world}".encode()).digest()[:8]
            assignment_seed = int.from_bytes(seed_bytes, "big")
            opponent_rack, _ = physical_assignment(
                view.unseen, view.opponent_rack_size, assignment_seed
            )
            rack_samples.append(to_tiles(opponent_rack))
        for pair_start in range(0, WORLDS_PER_ROOT, RACKS_PER_PAIR):
            racks = rack_samples[pair_start:pair_start + RACKS_PER_PAIR]
            superset, overlap = super_rack(racks)
            if len(superset) > 15:
                raise RuntimeError("two-rack super-rack exceeded registered 15-tile bound")
            generated_started = time.perf_counter_ns()
            generated = native_list_plays(board, superset, lexicon)
            generated_ms = (time.perf_counter_ns() - generated_started) / 1e6
            reference = native_max_play_score_batch(board, racks, lexicon)
            expected_counts = [int(item.count) for item in reference]
            if generated:
                observed = generated[0]
                shared = native_softmax_action_probabilities_shared_superrack(
                    board, racks, observed, lexicon, 6.0
                )
            else:
                shared = [(0.0, 0) for _ in racks]
            shared_counts = [int(item[1]) for item in shared]
            if shared_counts != expected_counts:
                raise RuntimeError("shared likelihood legal counts differ from max-score batch")

            reference_times = []
            shared_times = []
            # Warm both paths before the three alternating paired repetitions.
            native_max_play_score_batch(board, racks, lexicon)
            if generated:
                native_softmax_action_probabilities_shared_superrack(board, racks, observed, lexicon, 6.0)
            for repetition in range(TIMED_REPEATS):
                order = ("shared", "reference") if (len(rows) + repetition) % 2 else ("reference", "shared")
                for path in order:
                    before = time.perf_counter_ns()
                    if path == "reference":
                        native_max_play_score_batch(board, racks, lexicon)
                        reference_times.append((time.perf_counter_ns() - before) / 1e6)
                    else:
                        if generated:
                            native_softmax_action_probabilities_shared_superrack(
                                board, racks, observed, lexicon, 6.0
                            )
                            shared_times.append((time.perf_counter_ns() - before) / 1e6)
                        else:
                            shared_times.append(0.0)
            ref_median = statistics.median(reference_times)
            shared_median = statistics.median(shared_times)
            independent_moves = sum(expected_counts)
            rows.append({
                "root_seed": seed,
                "pair_index": pair_start // RACKS_PER_PAIR,
                "super_rack_tiles": len(superset),
                "overlap_tiles": overlap,
                "super_rack_generated_plays": len(generated),
                "independent_legal_move_sum": independent_moves,
                "expansion_ratio": len(generated) / max(1, independent_moves),
                "reference_ms_median": ref_median,
                "shared_likelihood_ms_median": shared_median,
                "shared_to_reference_ratio": shared_median / max(ref_median, 1e-9),
                "legal_count_mismatches": 0,
            })

    ratios = [float(row["shared_to_reference_ratio"]) for row in rows]
    expansions = [float(row["expansion_ratio"]) for row in rows]
    rack_sizes = [float(row["super_rack_tiles"]) for row in rows]
    total_mismatches = sum(int(row["legal_count_mismatches"]) for row in rows)
    passed = (
        total_mismatches == 0
        and max(rack_sizes) <= 15
        and statistics.median(expansions) <= 2.0
        and percentile(expansions, 0.90) <= 4.0
        and statistics.median(ratios) <= 1.5
        and percentile(ratios, 0.90) <= 3.0
    )
    result = {
        "experiment": "M1326",
        "status": "PREFLIGHT_PASS" if passed else "CLOSED_PREFLIGHT_FAIL",
        "source_freeze": source_freeze(),
        "roots": len(GAME_SEEDS),
        "pairs": len(rows),
        "opponent_racks_per_root": WORLDS_PER_ROOT,
        "rack_size": RACKS_PER_PAIR,
        "all_pair_super_racks_at_most_15": max(rack_sizes) <= 15,
        "legal_count_mismatches": total_mismatches,
        "median_super_rack_tiles": statistics.median(rack_sizes),
        "p90_super_rack_tiles": percentile(rack_sizes, 0.90),
        "median_superset_expansion_ratio": statistics.median(expansions),
        "p90_superset_expansion_ratio": percentile(expansions, 0.90),
        "median_reference_batch_ms": statistics.median(float(r["reference_ms_median"]) for r in rows),
        "median_shared_likelihood_ms": statistics.median(float(r["shared_likelihood_ms_median"]) for r in rows),
        "median_shared_to_reference_ratio": statistics.median(ratios),
        "p90_shared_to_reference_ratio": percentile(ratios, 0.90),
        "details": rows,
        "elapsed_seconds": time.perf_counter() - started,
        "rack_and_board_data_written": False,
        "strength_inference": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "details"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
