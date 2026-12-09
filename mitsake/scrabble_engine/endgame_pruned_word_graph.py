"""Read-only endgame pruned-word-set diagnostic (independent of GPL sources).

Builds a completeness-safe *superset* of words formable from both racks plus
the board via a line-constrained Python-trie walk. Does not mutate native
trie state, lexicon files, or M951 traces. Never returns word strings in
public report dicts.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Iterable

from .board import BOARD_SIZE, Board
from .lexicon import Lexicon, load_wordlist, serialize_trie_for_native
from .moves import Move, generate_plays
from .tiles import DISTRIBUTION, Tile

SCHEMA = "endgame-pruned-word-graph-diagnostic-v1"
MACONDO_PIN = "8a2a24b89445e52162b37ff850e2c1f944fca797"
MACONDO_MODULE = "github.com/domino14/macondo@v0.13.9"

M951_ELIGIBLE: tuple[tuple[str, int], ...] = (
    ("20298092", 22),
    ("20298093", 22),
    ("20298094", 22),
    ("20298095", 24),
    ("20298104", 24),
    ("20298107", 20),
    ("20298109", 24),
    ("20298110", 20),
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_M951_ROOT = (
    _REPO_ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-951" / "data"
)
DEFAULT_LEXICON_PATH = Path(__file__).resolve().parents[1] / "lexicons" / "nwl23.txt"

SYNTHETIC_WORDS = ("AT", "TA", "QI", "QAT", "IT", "TI")


class MissingInputError(RuntimeError):
    """Required in-place file or reconstructed public state is absent/inconsistent."""


def _rack_counts(tiles: Iterable[Tile]) -> list[int]:
    counts = [0] * 27
    for tile in tiles:
        if tile.letter == "?" or (tile.is_blank and tile.letter == "?"):
            counts[26] += 1
        else:
            counts[ord(tile.letter) - 65] += 1
    return counts


def _combine_racks(rack0: Iterable[Tile], rack1: Iterable[Tile]) -> list[int]:
    counts = _rack_counts(rack0)
    extra = _rack_counts(rack1)
    for index, value in enumerate(extra):
        counts[index] += value
    return counts


def _lines(board: Board) -> list[list[str | None]]:
    rows: list[list[str | None]] = []
    for row in range(BOARD_SIZE):
        rows.append(
            [
                None if (tile := board.get(row, col)) is None else tile.letter
                for col in range(BOARD_SIZE)
            ]
        )
    for col in range(BOARD_SIZE):
        rows.append(
            [
                None if (tile := board.get(row, col)) is None else tile.letter
                for row in range(BOARD_SIZE)
            ]
        )
    return rows


def _walk_line(line: list[str | None], lexicon: Lexicon, rack: list[int], out: set[str]) -> None:
    def dfs(index: int, node, used: int, word: str) -> None:
        if node.terminal and used > 0 and len(word) >= 2:
            out.add(word)
        if index >= BOARD_SIZE:
            return
        cell = line[index]
        if cell is not None:
            child = node.children.get(cell)
            if child is None:
                return
            dfs(index + 1, child, used, word + cell)
            return
        for letter, child in node.edges:
            slot = ord(letter) - 65
            if rack[slot] > 0:
                rack[slot] -= 1
                dfs(index + 1, child, used + 1, word + letter)
                rack[slot] += 1
            elif rack[26] > 0:
                rack[26] -= 1
                dfs(index + 1, child, used + 1, word + letter)
                rack[26] += 1

    for start in range(BOARD_SIZE):
        dfs(start, lexicon.root, 0, "")


def pruned_word_set(
    board: Board,
    rack0: Iterable[Tile],
    rack1: Iterable[Tile],
    lexicon: Lexicon,
) -> set[str] | None:
    """Return a superset of playable words, or None when prune must not apply."""
    if board.is_empty():
        return None
    rack = _combine_racks(rack0, rack1)
    out: set[str] = set()
    for line in _lines(board):
        _walk_line(line, lexicon, rack, out)
    return out


def _move_words(move: Move) -> set[str]:
    found: set[str] = set()
    if move.kind != "play":
        return found
    if move.main_word and len(move.main_word) >= 2:
        found.add(move.main_word.upper())
    for word in move.words:
        if word and len(word) >= 2:
            found.add(word.upper())
    return found


def legal_play_words(board: Board, rack: Iterable[Tile], lexicon: Lexicon) -> set[str]:
    found: set[str] = set()
    for move in generate_plays(board, tuple(rack), lexicon):
        found.update(_move_words(move))
    return found


def _trie_bytes(words: Iterable[str]) -> int:
    local = Lexicon(list(words), name="diagnostic-local")
    return len(serialize_trie_for_native(local.root))


def evaluate_position(
    board: Board,
    rack0: Iterable[Tile],
    rack1: Iterable[Tile],
    lexicon: Lexicon,
    *,
    position_id: str,
) -> dict:
    rack0_t = tuple(rack0)
    rack1_t = tuple(rack1)
    full_count = len(lexicon.words)
    full_bytes = len(serialize_trie_for_native(lexicon.root))
    pruned = pruned_word_set(board, rack0_t, rack1_t, lexicon)
    legal = legal_play_words(board, rack0_t, lexicon) | legal_play_words(board, rack1_t, lexicon)
    if pruned is None:
        if not board.is_empty():
            raise RuntimeError("prune returned None on a non-empty board")
        return {
            "position_id": position_id,
            "prune_applicable": False,
            "empty_board": True,
            "full_lexicon_word_count": full_count,
            "full_trie_bytes": full_bytes,
            "pruned_word_count": None,
            "pruned_trie_bytes": None,
            "pruned_over_full_word_ratio": None,
            "legal_play_word_count": len(legal),
            "missing_legal_play_word_count": 0,
            "completeness_ok": True,
            "empty_board_ok": True,
        }
    missing = len(legal - pruned)
    pruned_count = len(pruned)
    pruned_bytes = _trie_bytes(pruned)
    return {
        "position_id": position_id,
        "prune_applicable": True,
        "empty_board": False,
        "full_lexicon_word_count": full_count,
        "full_trie_bytes": full_bytes,
        "pruned_word_count": pruned_count,
        "pruned_trie_bytes": pruned_bytes,
        "pruned_over_full_word_ratio": (pruned_count / full_count) if full_count else None,
        "legal_play_word_count": len(legal),
        "missing_legal_play_word_count": missing,
        "completeness_ok": missing == 0,
        "empty_board_ok": True,
    }


def synthetic_lexicon() -> Lexicon:
    return Lexicon(list(SYNTHETIC_WORDS), name="synthetic-miniature")


def synthetic_empty_board() -> Board:
    return Board()


def synthetic_q_center_board() -> Board:
    board = Board()
    board.place(7, 7, Tile("Q", False))
    return board


def run_synthetic_fixture() -> dict:
    lexicon = synthetic_lexicon()
    empty = evaluate_position(
        synthetic_empty_board(),
        (Tile("A", False),),
        (Tile("T", False),),
        lexicon,
        position_id="synthetic-empty",
    )
    occupied = evaluate_position(
        synthetic_q_center_board(),
        (Tile("I", False),),
        (Tile("A", False), Tile("T", False)),
        lexicon,
        position_id="synthetic-q-center",
    )
    completeness_ok = bool(empty["empty_board_ok"] and occupied["completeness_ok"])
    empty_ok = empty["prune_applicable"] is False
    return {
        "fixture": "synthetic-miniature",
        "lexicon_name": lexicon.name,
        "full_lexicon_word_count": len(lexicon.words),
        "empty_board": empty,
        "occupied_board": occupied,
        "completeness_ok": completeness_ok and empty_ok,
        "empty_board_ok": empty_ok,
    }


def _board_from_rows(rows: list[str]) -> Board:
    if len(rows) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in rows):
        raise MissingInputError("board_before is not 15x15 public rows")
    board = Board()
    for row_i, row in enumerate(rows):
        for col_i, token in enumerate(row):
            if token != ".":
                board.place(row_i, col_i, Tile(token.upper(), token.islower()))
    return board


def _rack_from_token(token: str) -> tuple[Tile, ...]:
    if not isinstance(token, str):
        raise MissingInputError("acting_rack_before is not a public rack string")
    tiles: list[Tile] = []
    for char in token:
        if char == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(char.upper(), char.islower()))
    return tuple(tiles)


def _public_unseen(board_rows: list[str], rack: tuple[Tile, ...]) -> Counter:
    unseen = Counter(DISTRIBUTION)
    for row in board_rows:
        for token in row:
            if token != ".":
                unseen["?"] -= int(token.islower())
                unseen[token.upper()] -= int(token.isupper())
    for tile in rack:
        unseen[tile.token()] -= 1
    if any(count < 0 for count in unseen.values()):
        raise MissingInputError("public board and acting rack exceed the tile distribution")
    return Counter({token: count for token, count in unseen.items() if count})


def _tiles_from_counter(counts: Counter) -> tuple[Tile, ...]:
    tiles: list[Tile] = []
    for token, count in sorted(counts.items()):
        for _ in range(int(count)):
            if token == "?":
                tiles.append(Tile("?", True))
            else:
                tiles.append(Tile(token.upper(), False))
    return tuple(tiles)


def _m951_trace_path(root: Path, trace_id: str) -> Path:
    return root / trace_id / "independent_sampling" / "turns.jsonl"


def _load_m951_row(path: Path, turn_index: int) -> dict:
    if not path.is_file():
        raise MissingInputError(f"missing frozen M951 trace: {path}")
    found = None
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            if int(raw.get("turn_index", -1)) != turn_index:
                continue
            if raw.get("agent_id") != "search":
                continue
            if int(raw.get("player", -1)) != int(raw.get("search_seat", -2)):
                continue
            found = raw
            break
    if found is None:
        raise MissingInputError(f"missing search-seat row turn {turn_index} in {path}")
    required = (
        "board_before",
        "acting_rack_before",
        "bag_count_before",
        "rack_sizes_before",
        "player",
    )
    missing = [key for key in required if key not in found]
    if missing:
        raise MissingInputError(f"trace row missing public keys: {missing}")
    return found


def load_m951_position(root: Path, trace_id: str, turn_index: int) -> tuple[Board, tuple[Tile, ...], tuple[Tile, ...]]:
    raw = _load_m951_row(_m951_trace_path(root, trace_id), turn_index)
    if int(raw["bag_count_before"]) != 0:
        raise MissingInputError(f"{trace_id}:{turn_index} bag_count_before is not 0")
    board_rows = raw["board_before"]
    if not isinstance(board_rows, list):
        raise MissingInputError("board_before is not a list")
    acting = _rack_from_token(raw["acting_rack_before"])
    sizes = raw["rack_sizes_before"]
    if not isinstance(sizes, (list, tuple)) or len(sizes) != 2:
        raise MissingInputError("rack_sizes_before is not a 2-length pair")
    player = int(raw["player"])
    own_size = int(sizes[player])
    opp_size = int(sizes[1 - player])
    if len(acting) != own_size:
        raise MissingInputError("acting rack size disagrees with rack_sizes_before")
    unseen = _public_unseen(board_rows, acting)
    if sum(unseen.values()) != opp_size:
        raise MissingInputError("empty-bag unseen remainder disagrees with opponent rack size")
    opponent = _tiles_from_counter(unseen)
    board = _board_from_rows(board_rows)
    if player == 0:
        return board, acting, opponent
    return board, opponent, acting


def require_in_place_inputs(
    m951_root: Path | None = None,
    lexicon_path: Path | None = None,
) -> tuple[Path, Path]:
    root = Path(m951_root) if m951_root is not None else DEFAULT_M951_ROOT
    lex_path = Path(lexicon_path) if lexicon_path is not None else DEFAULT_LEXICON_PATH
    if not lex_path.is_file():
        raise MissingInputError(f"missing in-place lexicon: {lex_path}")
    missing = [tid for tid, _ in M951_ELIGIBLE if not _m951_trace_path(root, tid).is_file()]
    if missing:
        raise MissingInputError(f"missing frozen M951 traces: {missing}")
    return root, lex_path


def run_m951_diagnostic(
    m951_root: Path | None = None,
    lexicon_path: Path | None = None,
) -> dict:
    try:
        root, lex_path = require_in_place_inputs(m951_root, lexicon_path)
    except MissingInputError as error:
        return {
            "inputs_ok": False,
            "fail_closed": True,
            "reason": str(error),
            "positions": [],
            "completeness_ok": False,
        }
    lexicon = load_wordlist(lex_path)
    positions: list[dict] = []
    all_ok = True
    for trace_id, turn_index in M951_ELIGIBLE:
        board, rack0, rack1 = load_m951_position(root, trace_id, turn_index)
        row = evaluate_position(
            board,
            rack0,
            rack1,
            lexicon,
            position_id=f"{trace_id}:{turn_index}",
        )
        positions.append(row)
        if not row["completeness_ok"] or not row["empty_board_ok"]:
            all_ok = False
    word_ratios = [
        row["pruned_over_full_word_ratio"]
        for row in positions
        if row["pruned_over_full_word_ratio"] is not None
    ]
    return {
        "inputs_ok": True,
        "fail_closed": False,
        "lexicon_path_name": lex_path.name,
        "lexicon_bytes": lex_path.stat().st_size,
        "full_lexicon_word_count": len(lexicon.words),
        "position_count": len(positions),
        "positions": positions,
        "completeness_ok": all_ok and len(positions) == len(M951_ELIGIBLE),
        "min_pruned_over_full_word_ratio": min(word_ratios) if word_ratios else None,
        "max_pruned_over_full_word_ratio": max(word_ratios) if word_ratios else None,
    }


def provenance(git_rev: str, dirty: bool) -> dict:
    return {
        "schema": SCHEMA,
        "macondo_pin": MACONDO_PIN,
        "macondo_module": MACONDO_MODULE,
        "implementation": "independent-line-constrained-trie-overlay",
        "gpl_copy": False,
        "native_trie_mutated": False,
        "official_seeds": "none",
        "nwl23_transfer": False,
        "strength_claim": False,
        "git_rev": git_rev,
        "git_dirty": dirty,
    }
