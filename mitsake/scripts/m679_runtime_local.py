"""One-shot M679 local paired likelihood timing on fresh public transitions."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import statistics
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-679_runtime_freeze.json"
OUT = EXP / "M-679_local_runtime.json"
SEEDS = tuple(range(6790001, 6790021))

from scrabble_engine.agents import RandomAgent
from scrabble_engine.exact_rack_belief import _submultisets
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.native_bridge import (
    native_list_plays,
    native_softmax_action_probabilities,
    native_softmax_action_probabilities_shared_superrack,
)
from scrabble_engine.opponent_belief import (
    _counter_rack,
    _difference,
    _placement_counter,
    _placements_from_board_delta,
    _subtract,
)
from scrabble_engine.rules import score_placements
from scrabble_engine.tiles import Tile


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_LOCAL_RUNTIME":
        raise SystemExit("M679 runtime source is not frozen")
    for row in frozen["sources"]:
        path = ROOT / row["path"]
        if path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
            raise SystemExit(f"M679 frozen source changed: {row['path']}")
    extension = Path(frozen["native_extension"])
    if digest(extension) != frozen["native_extension_sha256"]:
        raise SystemExit("M679 native extension changed after freeze")


def prepare(view_before, own_move, view_after):
    board = view_before.board.copy()
    for placement in own_move.placements:
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    opponent_placements = _placements_from_board_delta(board, view_after.board)
    if not opponent_placements:
        raise ValueError("last opponent action was not a play")
    played = _placement_counter(opponent_placements)
    own_remaining = _subtract(
        _counter_rack(view_before.rack), _placement_counter(own_move.placements)
    )
    if own_remaining is None:
        raise ValueError("observer previous rack/move mismatch")
    own_draw = _difference(_counter_rack(view_after.rack), own_remaining)
    if own_draw is None:
        raise ValueError("observer rack transition mismatch")
    after_draw = _subtract(Counter(view_before.unseen), own_draw)
    if after_draw is None or _subtract(after_draw, played) != Counter(view_after.unseen):
        raise ValueError("public unseen transition mismatch")
    own_draw_count = sum(own_draw.values())
    refill_count = min(
        sum(played.values()), max(0, view_before.bag_count - own_draw_count)
    )
    if view_after.bag_count != view_before.bag_count - own_draw_count - refill_count:
        raise ValueError("public bag transition mismatch")
    if view_after.opponent_rack_size != (
        view_before.opponent_rack_size - sum(played.values()) + refill_count
    ):
        raise ValueError("public opponent rack size mismatch")
    pool = _subtract(after_draw, played)
    if pool is None:
        raise ValueError("played tiles exceed unseen pool")
    residual_size = view_before.opponent_rack_size - sum(played.values())
    worlds = _submultisets(pool, residual_size, max_worlds=250_000)
    racks = [
        [Tile("?", True) if token == "?" else Tile(token) for token in sorted(
            (*residual, *(tile for tile, n in played.items() for _ in range(n)))
        )]
        for residual, _ in worlds
    ]
    scored = score_placements(board, opponent_placements, view_after.lexicon)
    observed = Move(
        kind="play", placements=opponent_placements, score=scored.score,
        words=scored.words, main_word=scored.main_word,
        direction=scored.direction, row=scored.row, col=scored.col,
    )
    return board, racks, observed


class ProbeAgent:
    def __init__(self, game, seat, seed, rows):
        self.game = game
        self.delegate = RandomAgent(seed=seed)
        self.rows = rows
        self.previous_view = None
        self.previous_move = None
        self.checked = False

    def choose(self, view):
        if (not self.checked and self.previous_view is not None
                and view.bag_count in (1, 2, 3) and self.game.history
                and not self.game.history[-1]["notation"].startswith(("EXCH", "PASS"))):
            row = {"seed": self.game.seed, "turn_index": len(self.game.history),
                   "bag_count": view.bag_count}
            try:
                board, racks, observed = prepare(
                    self.previous_view, self.previous_move, view
                )
                started = time.perf_counter()
                reference = native_softmax_action_probabilities(
                    board, racks, observed, view.lexicon, 6.0
                )
                reference_ms = (time.perf_counter() - started) * 1000
                started = time.perf_counter()
                shared = native_softmax_action_probabilities_shared_superrack(
                    board, racks, observed, view.lexicon, 6.0
                )
                shared_ms = (time.perf_counter() - started) * 1000
                count_mismatches = sum(a[1] != b[1] for a, b in zip(reference, shared))
                max_probability_delta = max(
                    (abs(a[0] - b[0]) for a, b in zip(reference, shared)), default=0.0
                )
                super_counts = Counter()
                for rack in racks:
                    rack_counts = _counter_rack(rack)
                    for token, count in rack_counts.items():
                        super_counts[token] = max(super_counts[token], count)
                super_rack = [
                    Tile("?", True) if token == "?" else Tile(token)
                    for token, count in sorted(super_counts.items()) for _ in range(count)
                ]
                generated = native_list_plays(board, super_rack, view.lexicon)
                row.update({
                    "support_racks": len(racks),
                    "virtual_rack_tiles": len(super_rack),
                    "virtual_generated_plays": len(generated),
                    "compatible_pairs": sum(result[1] for result in shared),
                    "reference_ms": reference_ms,
                    "shared_ms": shared_ms,
                    "count_mismatches": count_mismatches,
                    "max_probability_delta": max_probability_delta,
                    "error": None,
                })
            except Exception as exc:
                row.update({"error": f"{type(exc).__name__}: {exc}"})
            self.rows.append(row)
            self.checked = True
        move = self.delegate.choose(view)
        self.previous_view, self.previous_move = view, move
        return move


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite M679 local output: {OUT}")
    verify_freeze()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.monotonic()
    rows, failed_games = [], []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        agents = [ProbeAgent(game, seat, seed * 2 + seat, rows) for seat in range(2)]
        while not game.over and len(game.history) < 120:
            game.apply(agents[game.turn].choose(game.public_view()))
        if not game.over:
            failed_games.append(seed)
    ratios = [row["shared_ms"] / row["reference_ms"] for row in rows
              if row.get("error") is None and row["reference_ms"] > 0]
    payload = {
        "experiment_id": "M-679",
        "status": "COMPLETE_LABEL_BLIND_LOCAL_RUNTIME",
        "seeds": [SEEDS[0], SEEDS[-1]],
        "state_count": len(rows),
        "eligible_game_count": len({row["seed"] for row in rows}),
        "elapsed_seconds": time.monotonic() - started,
        "parity_failures": sum(
            row.get("error") is not None or row.get("count_mismatches") != 0
            or row.get("max_probability_delta", float("inf")) > 1e-12
            for row in rows
        ),
        "paired_shared_faster": sum(ratio < 1.0 for ratio in ratios),
        "paired_ratio_median": statistics.median(ratios) if ratios else None,
        "paired_shared_faster_fraction": sum(ratio < 1.0 for ratio in ratios) / len(ratios) if ratios else None,
        "shared_within_1200ms": sum(row.get("shared_ms", float("inf")) <= 1200 for row in rows),
        "shared_within_2000ms": sum(row.get("shared_ms", float("inf")) <= 2000 for row in rows),
        "shared_max_ms": max((row["shared_ms"] for row in rows if row.get("error") is None), default=None),
        "failed_games": failed_games,
        "hidden_labels_read": False,
        "rack_contents_or_action_scores_persisted": False,
        "source_freeze_sha256": digest(FREEZE),
        "rows": rows,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
