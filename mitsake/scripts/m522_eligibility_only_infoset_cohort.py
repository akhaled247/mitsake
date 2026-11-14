"""Exact information-set root-action diagnostics on 12 frozen tile fixtures."""

from __future__ import annotations

import itertools
import json
import random
import time
from collections import Counter
from functools import lru_cache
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
from scrabble_engine.tiles import Tile, make_bag


ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-522_diverse_infoset_root_action.json"
RESULTS = EXP / "M-522_diverse_infoset_root_action_results.md"
WORDS = ["AT", "TA", "CAT", "CATS", "AS", "SAT", "RAT", "RATS", "ART", "TAR", "STAR", "TARS", "CAR", "CARS", "SCAR"]
BOARD_WORDS = ["CAT", "RAT", "SAT", "CAR", "TAR", "CATS", "RATS", "STAR", "TARS", "SCAR", "AT", "TA"]
FIXTURE_SEED = 520_522
FIXTURE_COUNT = 30
MAX_ATTEMPTS = 120
ROOT_CANDIDATES = 4
REPLY_CANDIDATES = 3
TOLERANCE = 1e-9
LEX = Lexicon(WORDS)
_ensure_trie(LEX)


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token)


def _key(move) -> str:
    return ";".join(f"{p.row},{p.col},{p.letter},{int(p.is_blank)}" for p in move.placements) or "PASS"


def _board(word: str) -> Board:
    result = Board()
    for col, letter in enumerate(word, 7):
        result.place(7, col, Tile(letter))
    return result


def _board_after(board: Board, move) -> Board:
    result = board.copy()
    for p in move.placements:
        result.place(p.row, p.col, Tile(p.letter, p.is_blank))
    return result


def _remove_rack(rack: list[str], move) -> list[str]:
    counts = Counter(rack)
    for p in move.placements:
        token = "?" if p.is_blank else p.letter
        if counts[token] == 0:
            raise AssertionError(f"move uses absent tile {token}")
        counts[token] -= 1
    return sorted(token for token, count in counts.items() for _ in range(count))


def _draw_worlds(residual: list[str]) -> list[list[str]]:
    # Duplicate face permutations retain their multiplicity as distinct deals.
    return [list(order) for order in itertools.permutations(residual)]


def _fixtures() -> tuple[list[dict], list[dict]]:
    rng = random.Random(FIXTURE_SEED)
    fixtures = []
    attempts = []
    while len(fixtures) < FIXTURE_COUNT and len(attempts) < MAX_ATTEMPTS:
        index = len(attempts)
        word = BOARD_WORDS[index % len(BOARD_WORDS)]
        bag = make_bag()
        for letter in word:
            tile_index = next(i for i, tile in enumerate(bag) if not tile.is_blank and tile.letter == letter)
            bag.pop(tile_index)
        rng.shuffle(bag)
        root = [tile.token() for tile in bag[:7]]
        opponent = [tile.token() for tile in bag[7:14]]
        residual = [tile.token() for tile in bag[14:20]]
        legal_count = len(generate_plays(_board(word), [_tile(t) for t in root], LEX))
        accepted = legal_count >= 2
        attempt = {"attempt": index, "board_word": word, "root_rack": root,
                   "opponent_rack": opponent, "residual": residual,
                   "legal_root_action_count": legal_count, "accepted": accepted}
        attempts.append(attempt)
        if accepted:
            fixtures.append({**attempt, "id": len(fixtures)})
    return fixtures, attempts


@lru_cache(maxsize=250_000)
def _counter_score(board_rows: tuple[str, ...], rack: tuple[str, ...], refill: tuple[str, ...]) -> int:
    board = Board()
    for row, encoded in enumerate(board_rows):
        for col, token in enumerate(encoded):
            if token != ".":
                board.place(row, col, Tile(token.upper(), token.islower()))
    need = min(max(0, 7 - len(rack)), len(refill))
    full_rack = list(rack) + list(refill[:need])
    return max((move.score for move in generate_plays(board, [_tile(t) for t in full_rack], LEX)), default=0)


def _board_key(board: Board) -> tuple[str, ...]:
    return tuple("".join(cell.token() if cell else "." for cell in row) for row in board.grid)


def main() -> None:
    started = time.perf_counter()
    fixtures, attempts = _fixtures()
    action_results = []
    parity_count = 0
    eligible_fixtures = 0
    sensitive_fixtures = 0

    for fixture in fixtures:
        board = _board(fixture["board_word"])
        rack = fixture["root_rack"]
        opponent = fixture["opponent_rack"]
        residual = fixture["residual"]
        worlds = _draw_worlds(residual)
        root_plays = sorted(generate_plays(board, [_tile(t) for t in rack], LEX),
                            key=lambda m: (-m.score, _key(m)))[:ROOT_CANDIDATES]
        if len(root_plays) >= 2:
            eligible_fixtures += 1
        root_rows = []
        fixture_sensitive = False

        for root_move in root_plays:
            after_root = _board_after(board, root_move)
            own_after = _remove_rack(rack, root_move)
            native_rows = scrabble_native.counter_search_expected_reply_world_values(
                pack_board_cells(after_root),
                _rack_counts([_tile(t) for t in opponent]),
                _rack_counts([_tile(t) for t in own_after]),
                [(token, residual.count(token)) for token in sorted(set(residual))],
                pack_cross_masks(after_root, LEX),
                worlds,
            )
            if len(native_rows) > REPLY_CANDIDATES:
                raise AssertionError("native diagnostic exceeded frozen top-three reply slate")

            reply_rows = []
            after_root_key = _board_key(after_root)
            for packed_reply, native_values, timings in native_rows:
                reply = scored_tuple_to_move(packed_reply)
                after_reply = _board_after(after_root, reply)
                after_reply_key = _board_key(after_reply)
                python_values = []
                for world in worlds:
                    need = min(max(0, 7 - len(own_after)), len(residual))
                    refill = tuple(world[:need])
                    python_values.append(
                        _counter_score(after_reply_key, tuple(own_after), refill) - reply.score
                    )
                if len(native_values) != len(worlds) or len(timings) != len(worlds):
                    raise AssertionError("native world evaluator omitted a frozen refill order")
                if any(abs(float(a) - float(b)) > TOLERANCE
                       for a, b in zip(native_values, python_values, strict=True)):
                    raise AssertionError(f"native/Python mismatch in fixture {fixture['id']}")
                parity_count += len(worlds)
                if len(set(python_values)) > 1:
                    fixture_sensitive = True
                reply_rows.append({"reply": _key(reply), "reply_score": reply.score,
                                   "mean_value": sum(python_values) / len(python_values),
                                   "world_values": python_values})

            if reply_rows:
                selected = min(reply_rows, key=lambda r: (r["mean_value"], r["reply"]))
                info_value = root_move.score + selected["mean_value"]
                clairvoyant_value = root_move.score + sum(
                    min(r["world_values"][wi] for r in reply_rows) for wi in range(len(worlds))
                ) / len(worlds)
                selected_reply = selected["reply"]
            else:
                info_value = clairvoyant_value = float(root_move.score)
                selected_reply = "PASS"
            root_rows.append({"root_move": _key(root_move), "root_score": root_move.score,
                              "information_set_value": info_value,
                              "clairvoyant_value": clairvoyant_value,
                              "selected_reply": selected_reply, "reply_rows": reply_rows})

        if fixture_sensitive:
            sensitive_fixtures += 1
        info_best = max(root_rows, key=lambda r: (r["information_set_value"], r["root_move"])) if root_rows else None
        clair_best = max(root_rows, key=lambda r: (r["clairvoyant_value"], r["root_move"])) if root_rows else None
        root_rows_out = {
            "fixture": fixture,
            "world_count": len(worlds),
            "legal_root_action_count": len(root_plays),
            "root_action_reversal": bool(info_best and clair_best and info_best["root_move"] != clair_best["root_move"]),
            "information_set_best": info_best,
            "clairvoyant_best": clair_best,
            "actions": root_rows,
        }
        action_results.append(root_rows_out)

    elapsed = time.perf_counter() - started
    cohort_pass = eligible_fixtures == FIXTURE_COUNT
    sensitivity_pass = sensitive_fixtures >= 20
    correctness_pass = parity_count > 0
    reversals = sum(bool(row["root_action_reversal"]) for row in action_results)
    if elapsed > 300:
        raise TimeoutError(f"M522 exceeded 300s: {elapsed:.2f}s")
    status = ("INCOMPLETE_COHORT" if not cohort_pass else
              "SENSITIVITY_FAIL" if not sensitivity_pass else
              "CORRECTNESS_FAIL" if not correctness_pass else
              "ROOT_ACTION_REVERSALS_FOUND" if reversals else "NO_ROOT_REVERSALS_WITH_SENSITIVITY")
    result = {
        "experiment_id": "M-522",
        "status": status,
        "interpretation": "Exact reduced Scrabble-kernel diagnostic; no strength claim.",
        "fixture_seed": FIXTURE_SEED,
        "fixture_count": len(fixtures),
        "attempt_count": len(attempts),
        "attempts": attempts,
        "eligible_fixtures": eligible_fixtures,
        "sensitive_fixtures": sensitive_fixtures,
        "cohort_gate": cohort_pass,
        "sensitivity_gate": sensitivity_pass,
        "native_python_value_comparisons": parity_count,
        "correctness_gate": correctness_pass,
        "root_action_reversals": reversals,
        "elapsed_seconds": elapsed,
        "fixtures": action_results,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    RESULTS.write_text(
        "# M522 diverse-position information-set diagnostic results\n\n"
        f"**Status:** `{status}`. This is mechanism evidence, not strength evidence.\n\n"
        f"- Eligible fixtures: {eligible_fixtures}/30 in {len(attempts)}/120 attempts.\n"
        f"- Fixtures with nonzero hidden-world response-value variation: {sensitive_fixtures}/30.\n"
        f"- Native/Python exact per-world values checked: {parity_count}; tolerance {TOLERANCE:g}.\n"
        f"- Information-set vs clairvoyant best-root reversals: {reversals}/{len(fixtures)}.\n"
        f"- Runtime: {elapsed:.3f}s.\n\n"
        "All attempted fixtures and policy values are archived in `M-522_diverse_infoset_root_action.json`. The clairvoyant selector is only a privileged diagnostic bound. No production or champion changes.\n",
        encoding="utf-8",
    )
    print(json.dumps({k: v for k, v in result.items() if k != "fixtures"}, indent=2))


if __name__ == "__main__":
    main()
