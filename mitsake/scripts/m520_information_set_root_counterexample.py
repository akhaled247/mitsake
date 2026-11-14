"""Exhaustive reduced Scrabble fixture for M520 information-set effects."""

from __future__ import annotations

import itertools
import json
import time
from collections import Counter
from pathlib import Path

import scrabble_native

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import _rack_counts, generate_plays
from scrabble_engine.native_bridge import (
    _ensure_trie,
    pack_board_cells,
    pack_cross_masks,
    scored_tuple_to_move,
)
from scrabble_engine.tiles import Tile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-520_root_action_oracle.json"
RESULTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-520_information_set_root_action_counterexample_results.md"
WORDS = ["AT", "TA", "CAT", "CATS", "AS", "SAT", "RAT", "RATS", "ART", "TAR", "STAR", "TARS", "CAR", "CARS", "SCAR"]
ROOT_RACK = list("ART")
OPPONENT_RACK = list("CS")
RESIDUAL = list("EINR")
WORLDS = [list(order) for order in itertools.permutations(RESIDUAL)]
TOLERANCE = 1e-9


def move_key(move) -> str:
    return ";".join(
        f"{p.row},{p.col},{p.letter},{int(p.is_blank)}" for p in move.placements
    ) or "PASS"


def board_after(board: Board, move) -> Board:
    result = board.copy()
    for placement in move.placements:
        result.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return result


def remaining_rack(rack: list[str], move) -> list[str]:
    counts = Counter(rack)
    for placement in move.placements:
        token = "?" if placement.is_blank else placement.letter
        if counts[token] <= 0:
            raise AssertionError(f"root move consumes unavailable tile {token}")
        counts[token] -= 1
    return [token for token, count in counts.items() for _ in range(count)]


def world_counter_score(board: Board, rack: list[str], world: list[str]) -> int:
    need = min(max(0, 7 - len(rack)), len(RESIDUAL))
    full_rack = rack + world[:need]
    return max((move.score for move in generate_plays(board, [Tile(t) for t in full_rack], LEX)), default=0)


LEX = Lexicon(WORDS)


def main() -> None:
    started = time.perf_counter()
    board = Board()
    for col, letter in enumerate("CAT", 7):
        board.place(7, col, Tile(letter))
    _ensure_trie(LEX)
    root_plays = generate_plays(board, [Tile(token) for token in ROOT_RACK], LEX)
    if len(root_plays) < 2:
        raise AssertionError("fixture must have at least two legal root plays")

    action_rows = []
    native_comparisons = 0
    for root_move in root_plays:
        after_root = board_after(board, root_move)
        own_after = remaining_rack(ROOT_RACK, root_move)
        native_rows = scrabble_native.counter_search_expected_reply_world_values(
            pack_board_cells(after_root),
            _rack_counts([Tile(token) for token in OPPONENT_RACK]),
            _rack_counts([Tile(token) for token in own_after]),
            [(token, 1) for token in RESIDUAL],
            pack_cross_masks(after_root, LEX),
            WORLDS,
        )
        if not native_rows:
            information_value = clairvoyant_value = float(root_move.score)
            chosen_reply = "PASS"
            action_rows.append({
                "root_move": move_key(root_move), "root_score": root_move.score,
                "information_set_value": information_value,
                "clairvoyant_value": clairvoyant_value,
                "selected_reply": chosen_reply, "reply_rows": [],
            })
            continue

        reply_rows = []
        for packed_reply, native_world_values, timings in native_rows:
            reply = scored_tuple_to_move(packed_reply)
            after_reply = board_after(after_root, reply)
            python_world_values = [
                world_counter_score(after_reply, own_after, world) - reply.score
                for world in WORLDS
            ]
            if len(native_world_values) != len(WORLDS) or len(timings) != len(WORLDS):
                raise AssertionError("native diagnostic did not evaluate every frozen world")
            if any(abs(float(a) - float(b)) > TOLERANCE for a, b in zip(native_world_values, python_world_values, strict=True)):
                raise AssertionError(f"native/Python world mismatch for reply {move_key(reply)}")
            native_comparisons += len(WORLDS)
            mean_value = sum(python_world_values) / len(WORLDS)
            reply_rows.append({
                "reply": move_key(reply),
                "reply_score": reply.score,
                "mean_root_counter_minus_reply": mean_value,
                "world_values": python_world_values,
            })

        # The opponent chooses one reply per observed private rack, before
        # learning which root-refill permutation occurred.
        selected = min(reply_rows, key=lambda row: (row["mean_root_counter_minus_reply"], row["reply"]))
        information_value = float(root_move.score) + selected["mean_root_counter_minus_reply"]
        clairvoyant_value = float(root_move.score) + sum(
            min(row["world_values"][i] for row in reply_rows) for i in range(len(WORLDS))
        ) / len(WORLDS)
        action_rows.append({
            "root_move": move_key(root_move),
            "root_score": root_move.score,
            "information_set_value": information_value,
            "clairvoyant_value": clairvoyant_value,
            "selected_reply": selected["reply"],
            "reply_rows": reply_rows,
        })

    legal_best = max(action_rows, key=lambda row: (row["information_set_value"], row["root_move"]))
    clairvoyant_best = max(action_rows, key=lambda row: (row["clairvoyant_value"], row["root_move"]))
    reversal = legal_best["root_move"] != clairvoyant_best["root_move"]
    elapsed = time.perf_counter() - started
    if elapsed > 120:
        raise TimeoutError(f"frozen M520 fixture budget exceeded: {elapsed:.3f}s")
    result = {
        "experiment_id": "M-520",
        "status": "MECHANISM_POSITIVE_ROOT_ACTION_REVERSAL" if reversal else "NO_ROOT_ACTION_REVERSAL_IN_FROZEN_FIXTURE",
        "interpretation": "Reduced deterministic Scrabble-kernel diagnostic; no strength claim.",
        "lexicon_words": WORDS,
        "board": "CAT at row 7, columns 7-9",
        "root_rack": "ART",
        "opponent_private_rack": "CS",
        "residual_multiset": RESIDUAL,
        "world_count": len(WORLDS),
        "world_probability_mass": 1.0,
        "worlds_equally_weighted": True,
        "legal_root_action_count": len(action_rows),
        "native_python_world_value_comparisons": native_comparisons,
        "tolerance": TOLERANCE,
        "information_set_best_root_move": legal_best["root_move"],
        "information_set_best_value": legal_best["information_set_value"],
        "clairvoyant_best_root_move": clairvoyant_best["root_move"],
        "clairvoyant_best_value": clairvoyant_best["clairvoyant_value"],
        "root_action_reversal": reversal,
        "elapsed_seconds": elapsed,
        "actions": action_rows,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M520 information-set root-action diagnostic results\n\n"
        f"**Status:** `{result['status']}`. This reduced deterministic fixture is not a strength estimate.\n\n"
        f"- Legal root actions: {len(action_rows)}; hidden root-refill worlds: {len(WORLDS)} (uniform exact enumeration).\n"
        f"- Native/Python per-reply world-value comparisons: {native_comparisons}, tolerance {TOLERANCE:g}.\n"
        f"- Information-set policy best root move: `{legal_best['root_move']}` ({legal_best['information_set_value']:.6f}).\n"
        f"- Clairvoyant policy best root move: `{clairvoyant_best['root_move']}` ({clairvoyant_best['clairvoyant_value']:.6f}).\n"
        f"- Root-action ranking reversal: {reversal}. Runtime: {elapsed:.3f}s.\n\n"
        "Full reply/world/action values are in `M-520_root_action_oracle.json`. The opponent response is fixed across the root's hidden refill worlds; the clairvoyant comparator is privileged and diagnostic only. No production behavior or benchmark criteria changed.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in result.items() if key != "actions"}, indent=2))


if __name__ == "__main__":
    main()
