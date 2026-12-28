"""Python ↔ Rust bridge for EX-008 max-score move generation."""

from __future__ import annotations

import math
import sys
import time
from contextvars import ContextVar
from functools import wraps
from pathlib import Path

from .board import BOARD_SIZE
from .klv2_reader import NATIVE_STATE_LOCK, native_generations
from .lexicon import Lexicon, serialize_trie_for_native
from .move_gen_context import get_board_gen_context
from .game import PublicView
from .moves import BestPlayResult, Move, PlaySearchSummary, _rack_counts
from .rules import Placement, ScoredPlay
from .tiles import Tile

_TRIE_KEY: tuple[int, int] | None = None
_GADDAG_KEY: tuple[int, int] | None = None
_KWG_PATH: tuple[Path, int, int, int, int] | None = None
_NATIVE_DEADLINE = ContextVar("native_deadline", default=None)


def _native_call(operation):
    """Keep asset selection, use, and diagnostics in one critical section.

    Bounded solvers charge lock wait, initialization, and packing against
    their relative allowance. The native clock is cooperative. SearchAgent
    also accounts for work done before entering the bridge.
    """
    @wraps(operation)
    def call(*args, **kwargs):
        budget = kwargs.get("time_budget_ms", kwargs.get("budget_ms"))
        token = None
        if budget is not None:
            if not math.isfinite(budget):
                raise ValueError("non-finite native budget")
            deadline = time.monotonic_ns() + max(0, int(budget * 1_000_000))
            parent = _NATIVE_DEADLINE.get()
            token = _NATIVE_DEADLINE.set(deadline if parent is None else min(parent, deadline))
        try:
            with NATIVE_STATE_LOCK:
                return operation(*args, **kwargs)
        finally:
            if token is not None:
                _NATIVE_DEADLINE.reset(token)
    return call


def _remaining_native_ms() -> int:
    deadline = _NATIVE_DEADLINE.get()
    if deadline is None:
        raise ValueError("bounded solver requires a time budget")
    return max(0, (deadline - time.monotonic_ns()) // 1_000_000)


def _native_reply_policy_args(agent) -> tuple[int, float]:
    """Return separate native mode and temperature arguments for reply sampling."""
    mode = agent.reply_eval
    if mode == "equity_softmax_all":
        return 2 * sys.maxsize + 1, 4.0
    if mode == "equity_softmax_stream":
        return sys.maxsize, float(agent.depth2_reply_tau)
    if mode == "equity_softmax_phase_stream":
        # Rust resolves this private sentinel from the public projected bag.
        return sys.maxsize, -1.0
    if mode == "equity_softmax_hasty_stream":
        return sys.maxsize, -2.0
    if mode == "equity_softmax_simming_stream":
        return sys.maxsize, -3.0
    return int(agent.depth2_reply_topk), float(agent.depth2_reply_tau)


def _placement_key_for_native(key: tuple | None) -> list[tuple[int, int, int, bool]] | None:
    if not key:
        return None
    from .tiles import LETTERS

    out: list[tuple[int, int, int, bool]] = []
    for row, col, letter, is_blank in key:
        out.append((row, col, LETTERS.index(letter), is_blank))
    return out


@_native_call
def _sync_macondo_klv2(lexicon: Lexicon) -> None:
    """Keep Rust leave table aligned with lexicon (global static in native code)."""
    import scrabble_native

    from .klv2_reader import ensure_rust_klv2

    if not ensure_rust_klv2(lexicon.name) and hasattr(scrabble_native, "clear_nwl23_klv2"):
        scrabble_native.clear_nwl23_klv2()


@_native_call
def _ensure_trie(lexicon: Lexicon) -> None:
    """Reload the native trie when the Lexicon object changes.

    Name and path are not enough: in-memory lists share `memory` / None.
    ``id(lexicon)`` is not enough either: a collected object can give its id
    to the next lexicon, and the trie from the dead list would stay installed.
    """
    global _TRIE_KEY
    import scrabble_native

    key = lexicon.cache_token()
    if _TRIE_KEY != (key, native_generations(scrabble_native)[0]):
        scrabble_native.init_trie(serialize_trie_for_native(lexicon.root))
        _TRIE_KEY = (key, native_generations(scrabble_native)[0])
    _sync_macondo_klv2(lexicon)


@_native_call
def _ensure_gaddag(lexicon: Lexicon) -> None:
    """Build the opt-in wide GADDAG when the active lexicon changes."""
    global _GADDAG_KEY
    import scrabble_native

    key = lexicon.cache_token()
    if _GADDAG_KEY != (key, native_generations(scrabble_native)[3]):
        scrabble_native.init_gaddag_from_words(sorted(lexicon.words))
        _GADDAG_KEY = (key, native_generations(scrabble_native)[3])


def pack_board_cells(board) -> bytes:
    cells = bytearray(BOARD_SIZE * BOARD_SIZE)
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            tile = board.grid[row][col]
            if tile is None:
                continue
            if tile.is_blank and tile.letter == "?":
                raise ValueError("rack blank cannot appear on board")
            letter_idx = ord(tile.letter) - 64
            val = letter_idx | (0x80 if tile.is_blank else 0)
            cells[row * BOARD_SIZE + col] = val
    return bytes(cells)


def pack_cross_masks(board, lexicon: Lexicon) -> list[int]:
    ctx = get_board_gen_context(board, lexicon)
    masks: list[int] = []
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            for horizontal in (True, False):
                if board.grid[row][col] is not None:
                    masks.append(0)
                else:
                    masks.append(ctx.cross_mask(board, lexicon, row, col, horizontal))
    return masks


@_native_call
def native_max_play_score(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> PlaySearchSummary:
    import scrabble_native

    _ensure_trie(lexicon)
    counts = _rack_counts(rack)
    max_score, count = scrabble_native.max_play_score(
        pack_board_cells(board),
        counts,
        pack_cross_masks(board, lexicon),
    )
    return PlaySearchSummary(max_score=max_score, count=count)


@_native_call
def native_max_play_score_profiled(
    board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon
) -> dict:
    """Opt-in max-score PROFILE diagnostic. Requires --features maxscore-profile."""
    import scrabble_native

    if not hasattr(scrabble_native, "max_play_score_profiled"):
        raise RuntimeError(
            "scrabble_native.max_play_score_profiled is absent; "
            "rebuild with maturin --features maxscore-profile"
        )
    _ensure_trie(lexicon)
    return dict(
        scrabble_native.max_play_score_profiled(
            pack_board_cells(board),
            _rack_counts(rack),
            pack_cross_masks(board, lexicon),
        )
    )


@_native_call
def native_max_play_score_batch(
    board, racks: list[tuple[Tile, ...] | list[Tile]], lexicon: Lexicon
) -> list[PlaySearchSummary]:
    """Evaluate max-score replies for many racks with one board/trie bridge call."""
    import scrabble_native

    _ensure_trie(lexicon)
    board_cells = pack_board_cells(board)
    cross_masks = pack_cross_masks(board, lexicon)
    rack_counts = [_rack_counts(rack) for rack in racks]
    results = scrabble_native.max_play_score_batch(board_cells, rack_counts, cross_masks)
    return [PlaySearchSummary(max_score=max_score, count=count) for max_score, count in results]


@_native_call
def native_best_play(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> BestPlayResult:
    import scrabble_native

    _ensure_trie(lexicon)
    counts = _rack_counts(rack)
    packed = scrabble_native.best_play(
        pack_board_cells(board),
        counts,
        pack_cross_masks(board, lexicon),
    )
    if packed is None:
        return BestPlayResult(best=None, count=0)
    score, main_word, row, col, direction, placements_raw, count = packed
    placements = tuple(
        Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
        for row_i, col_i, letter_idx, is_blank in placements_raw
    )
    move = Move(
        kind="play",
        placements=placements,
        score=score,
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )
    return BestPlayResult(best=move, count=count)


@_native_call
def native_bingo_access_residuals(
    view,
    moves,
    seed: int,
    *,
    time_budget_ms: float | None = None,
) -> tuple[list[float], bool]:
    """Per-candidate incremental bingo-access probability (O02/E04 opt-in)."""
    import scrabble_native
    from .tiles import LETTERS

    _ensure_trie(view.lexicon)
    placements = [
        [
            (
                int(p.row),
                int(p.col),
                LETTERS.index(p.letter.upper()),
                bool(p.is_blank),
            )
            for p in move.placements
        ]
        for move in moves
    ]
    unseen = [
        (str(token), int(count))
        for token, count in sorted(view.unseen.items())
        if int(count) > 0
    ]
    residuals, completed = scrabble_native.bingo_access_residuals(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        int(view.opponent_rack_size),
        placements,
        int(seed),
        time_budget_ms=time_budget_ms,
    )
    return list(residuals), bool(completed)


@_native_call
def native_mlmc_turn_pair_values(
    view,
    moves,
    seed: int,
    *,
    time_budget_ms: float | None = None,
    level1_worlds: int | None = None,
    level2_worlds: int | None = None,
) -> tuple[list[float], list[float], list[float], list[float], bool, float, float, int, int]:
    """Native multilevel turn-pair rollout values for candidate moves (S02)."""
    import scrabble_native
    from .tiles import LETTERS

    _ensure_trie(view.lexicon)
    placements = [
        [
            (
                int(p.row),
                int(p.col),
                LETTERS.index(p.letter.upper()),
                bool(p.is_blank),
            )
            for p in move.placements
        ]
        for move in moves
    ]
    scores = [int(move.score) for move in moves]
    unseen = [
        (str(token), int(count))
        for token, count in sorted(view.unseen.items())
        if int(count) > 0
    ]
    kwargs = {}
    if level1_worlds is not None:
        kwargs["level1_worlds"] = int(level1_worlds)
    if level2_worlds is not None:
        kwargs["level2_worlds"] = int(level2_worlds)
    (
        values,
        v1_means,
        paired_v1_means,
        paired_v2_means,
        completed,
        level1_ms,
        level2_ms,
        worlds1,
        worlds2,
    ) = scrabble_native.mlmc_turn_pair_values(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        int(view.opponent_rack_size),
        placements,
        scores,
        int(seed),
        time_budget_ms=time_budget_ms,
        **kwargs,
    )
    return (
        list(values),
        list(v1_means),
        list(paired_v1_means),
        list(paired_v2_means),
        bool(completed),
        float(level1_ms),
        float(level2_ms),
        int(worlds1),
        int(worlds2),
    )


@_native_call
def native_g01_geometry_alternative(
    view,
    base_move,
    seed: int,
    *,
    time_budget_ms: float | None = None,
):
    """Native G01 same-score/same-tile geometry alternative selector."""
    import scrabble_native
    from .tiles import LETTERS

    _ensure_trie(view.lexicon)
    placements = [
        (
            int(p.row),
            int(p.col),
            LETTERS.index(p.letter.upper()),
            bool(p.is_blank),
        )
        for p in base_move.placements
    ]
    unseen = [
        (str(token), int(count))
        for token, count in sorted(view.unseen.items())
        if int(count) > 0
    ]
    (
        packed,
        completed,
        other_available,
        distinct_boards,
        incumbent_mean,
        selected_mean,
        improvement,
        shrunk,
        rack_draws,
        elapsed_ms,
    ) = scrabble_native.g01_geometry_alternative(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        int(view.opponent_rack_size),
        placements,
        int(base_move.score),
        int(seed),
        time_budget_ms=time_budget_ms,
    )
    selected = scored_tuple_to_move(packed) if packed is not None else None
    return (
        selected,
        bool(completed),
        bool(other_available),
        int(distinct_boards),
        float(incumbent_mean),
        float(selected_mean),
        float(improvement),
        float(shrunk),
        int(rack_draws),
        float(elapsed_ms),
    )


@_native_call
def native_board_has_legal_bingos(
    board, racks: list[tuple[Tile, ...] | list[Tile]], lexicon: Lexicon
) -> list[bool]:
    """Check racks on one board while sharing legal bingo-pattern generation."""
    import scrabble_native

    _ensure_trie(lexicon)
    return list(
        scrabble_native.board_has_legal_bingo_batch(
            pack_board_cells(board), [_rack_counts(rack) for rack in racks]
        )
    )


@_native_call
def native_best_play_gaddag(board, rack, lexicon: Lexicon) -> BestPlayResult:
    """Diagnostic best-score search by wide-GADDAG enumeration and exact tie reduction."""
    import scrabble_native

    _ensure_trie(lexicon)
    _ensure_gaddag(lexicon)
    packed = scrabble_native.best_play_gaddag(
        pack_board_cells(board), _rack_counts(rack), pack_cross_masks(board, lexicon)
    )
    if packed is None:
        return BestPlayResult(best=None, count=0)
    score, main_word, row, col, direction, placements_raw, count = packed
    placements = tuple(
        Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
        for row_i, col_i, letter_idx, is_blank in placements_raw
    )
    move = Move(
        kind="play",
        placements=placements,
        score=score,
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )
    return BestPlayResult(best=move, count=count)


@_native_call
def native_best_play_gaddag_best_only(board, rack, lexicon: Lexicon) -> BestPlayResult:
    """Diagnostic best-only wide-GADDAG collector; does not materialize all plays."""
    import scrabble_native

    _ensure_trie(lexicon)
    _ensure_gaddag(lexicon)
    packed = scrabble_native.best_play_gaddag_best_only(
        pack_board_cells(board), _rack_counts(rack), pack_cross_masks(board, lexicon)
    )
    if packed is None:
        return BestPlayResult(best=None, count=0)
    score, main_word, row, col, direction, placements_raw, count = packed
    placements = tuple(
        Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
        for row_i, col_i, letter_idx, is_blank in placements_raw
    )
    move = Move(
        kind="play",
        placements=placements,
        score=score,
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )
    return BestPlayResult(best=move, count=count)


@_native_call
def native_best_play_static_equity(
    board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon
) -> BestPlayResult:
    """Best play by score + leave(remaining rack) (EX-206 inner static-equity)."""
    import scrabble_native

    _ensure_trie(lexicon)
    counts = _rack_counts(rack)
    packed = scrabble_native.best_play_static_equity(
        pack_board_cells(board),
        counts,
        pack_cross_masks(board, lexicon),
    )
    if packed is None:
        return BestPlayResult(best=None, count=0)
    score, main_word, row, col, direction, placements_raw, count = packed
    placements = tuple(
        Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
        for row_i, col_i, letter_idx, is_blank in placements_raw
    )
    move = Move(
        kind="play",
        placements=placements,
        score=score,
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )
    return BestPlayResult(best=move, count=count)


@_native_call
def native_softmax_action_probability(
    board, rack: tuple[Tile, ...] | list[Tile], observed_move: Move, lexicon: Lexicon, temperature: float
) -> tuple[float, int]:
    """Probability of one observed legal action under an all-legal-move equity softmax."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return 0.0, 0
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (placement.row, placement.col, LETTERS.index(placement.letter), bool(placement.is_blank))
        for placement in observed_move.placements
    ]
    probability, legal_count = scrabble_native.softmax_action_probability(
        pack_board_cells(board),
        _rack_counts(rack),
        pack_cross_masks(board, lexicon),
        placements,
        float(temperature),
    )
    return float(probability), int(legal_count)


@_native_call
def native_softmax_action_probabilities(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float
) -> list[tuple[float, int]]:
    """Evaluate one observed-action softmax likelihood over a rack batch."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (placement.row, placement.col, LETTERS.index(placement.letter), bool(placement.is_blank))
        for placement in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probabilities(
        pack_board_cells(board),
        [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon),
        placements,
        float(temperature),
    )
    return [(float(probability), int(legal_count)) for probability, legal_count in raw]


@_native_call
def native_softmax_action_probabilities_budgeted(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float, budget_seconds: float,
) -> tuple[list[tuple[float, int]], bool]:
    """Evaluate rack likelihoods in one native call, stopping between racks."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return ([(0.0, 0) for _ in racks], True)
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (placement.row, placement.col, LETTERS.index(placement.letter), bool(placement.is_blank))
        for placement in observed_move.placements
    ]
    raw, complete = scrabble_native.softmax_action_probabilities_budgeted(
        pack_board_cells(board),
        [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon),
        placements,
        float(temperature),
        float(budget_seconds),
    )
    return ([(float(probability), int(legal_count)) for probability, legal_count in raw], bool(complete))


@_native_call
def native_leave_weighted_softmax_action_probability(
    board, rack: tuple[Tile, ...] | list[Tile], observed_move: Move,
    lexicon: Lexicon, temperature: float, leave_coefficient: float,
) -> tuple[float, int]:
    """Probability under a full legal-action softmax with an explicit leave coefficient."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return 0.0, 0
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    probability, count = scrabble_native.softmax_action_probability_leave_weighted(
        pack_board_cells(board), _rack_counts(rack), pack_cross_masks(board, lexicon),
        placements, float(temperature), float(leave_coefficient),
    )
    return float(probability), int(count)


@_native_call
def native_leave_weighted_softmax_action_probabilities_multi(
    board, rack: tuple[Tile, ...] | list[Tile], observed_move: Move,
    lexicon: Lexicon, temperature: float, leave_coefficients: tuple[float, ...],
) -> list[tuple[float, int]]:
    """Evaluate several leave coefficients after one native legal-move generation."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0) for _ in leave_coefficients]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probability_leave_weighted_multi(
        pack_board_cells(board), _rack_counts(rack), pack_cross_masks(board, lexicon),
        placements, float(temperature), [float(x) for x in leave_coefficients],
    )
    return [(float(probability), int(count)) for probability, count in raw]


@_native_call
def native_leave_weighted_softmax_action_probabilities(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float, leave_coefficient: float,
) -> list[tuple[float, int]]:
    """Evaluate explicit leave-weighted action likelihoods for a rack batch."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probabilities_leave_weighted(
        pack_board_cells(board), [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon), placements,
        float(temperature), float(leave_coefficient),
    )
    return [(float(probability), int(count)) for probability, count in raw]


@_native_call
def native_leave_weighted_softmax_action_probabilities_budgeted(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float, leave_coefficient: float, budget_seconds: float,
) -> tuple[list[tuple[float, int]], bool]:
    """Evaluate leave-weighted rack likelihoods, stopping between racks at the deadline."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return ([(0.0, 0) for _ in racks], True)
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    raw, complete = scrabble_native.softmax_action_probabilities_leave_weighted_budgeted(
        pack_board_cells(board), [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon), placements,
        float(temperature), float(leave_coefficient), float(budget_seconds),
    )
    return ([(float(probability), int(count)) for probability, count in raw], bool(complete))


@_native_call
def native_gaddag_softmax_action_probabilities(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float,
) -> list[tuple[float, int]]:
    """Experimental exact softmax backed by the isolated wide-pointer GADDAG."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    _ensure_gaddag(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probabilities_gaddag(
        pack_board_cells(board),
        [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon),
        placements,
        float(temperature),
    )
    return [(float(probability), int(count)) for probability, count in raw]


@_native_call
def native_compare_gaddag_plays(
    board, racks: list[tuple[Tile, ...] | list[Tile]], lexicon: Lexicon,
) -> list[bool]:
    """Compare complete baseline/GADDAG action identities for each rack."""
    import scrabble_native

    _ensure_trie(lexicon)
    _ensure_gaddag(lexicon)
    return [
        bool(value)
        for value in scrabble_native.compare_gaddag_movegen(
            pack_board_cells(board),
            [_rack_counts(rack) for rack in racks],
            pack_cross_masks(board, lexicon),
        )
    ]


@_native_call
def native_softmax_action_probabilities_topk(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float, k: int, *,
    include_observed_if_outside: bool = False,
) -> list[tuple[float, int, int]]:
    """Experimental top-K softmax; outside-K numerator inclusion is query-conditioned."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0, 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probabilities_topk(
        pack_board_cells(board), [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon), placements,
        observed_move.direction == "H", float(temperature), int(k),
        bool(include_observed_if_outside),
    )
    return [(float(probability), int(retained), int(observed_in_top))
            for probability, retained, observed_in_top in raw]


@_native_call
def native_softmax_action_probabilities_streaming(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float, *, compact_dedup: bool = False,
) -> list[tuple[float, int]]:
    """Exact all-legal softmax accumulated during move generation."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probabilities_streaming(
        pack_board_cells(board), [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon), placements, float(temperature), bool(compact_dedup),
    )
    return [(float(probability), int(legal_count)) for probability, legal_count in raw]


@_native_call
def native_softmax_action_probabilities_shared_superrack(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperature: float,
) -> list[tuple[float, int]]:
    """Exact rack-batch softmax via one coordinatewise super-rack generation."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(0.0, 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (placement.row, placement.col, LETTERS.index(placement.letter), bool(placement.is_blank))
        for placement in observed_move.placements
    ]
    raw = scrabble_native.softmax_action_probabilities_shared_superrack(
        pack_board_cells(board), [_rack_counts(rack) for rack in racks],
        pack_cross_masks(board, lexicon), placements, float(temperature),
    )
    return [(float(probability), int(legal_count)) for probability, legal_count in raw]


@_native_call
def native_softmax_action_probabilities_shared_superrack_multi_temperature(
    board, racks: list[tuple[Tile, ...] | list[Tile]], observed_move: Move,
    lexicon: Lexicon, temperatures: list[float] | tuple[float, ...],
) -> list[tuple[tuple[float, ...], int]]:
    """Exact multi-temperature softmaxes, chunked to the 15-tile super-rack bound."""
    import scrabble_native

    if observed_move.kind != "play" or not observed_move.placements:
        return [(tuple(0.0 for _ in temperatures), 0) for _ in racks]
    from .tiles import LETTERS

    _ensure_trie(lexicon)
    placements = [
        (placement.row, placement.col, LETTERS.index(placement.letter), bool(placement.is_blank))
        for placement in observed_move.placements
    ]
    rack_counts = [_rack_counts(rack) for rack in racks]
    temperature_values = [float(x) for x in temperatures]
    board_bytes = pack_board_cells(board)
    masks = pack_cross_masks(board, lexicon)
    output: list[tuple[tuple[float, ...], int] | None] = [None] * len(rack_counts)
    chunk_indices: list[int] = []
    chunk_racks: list[list[int]] = []
    super_rack = [0] * 27

    def flush() -> None:
        nonlocal chunk_indices, chunk_racks, super_rack
        if not chunk_racks:
            return
        raw = scrabble_native.softmax_action_probabilities_shared_superrack_multi_temperature(
            board_bytes, chunk_racks, masks, placements, temperature_values,
        )
        if len(raw) != len(chunk_indices):
            raise RuntimeError("native multi-temperature rack batch length mismatch")
        for index, (probabilities, legal_count) in zip(chunk_indices, raw):
            output[index] = (tuple(float(value) for value in probabilities), int(legal_count))
        chunk_indices = []
        chunk_racks = []
        super_rack = [0] * 27

    for index, counts in enumerate(rack_counts):
        expanded = [max(current, incoming) for current, incoming in zip(super_rack, counts)]
        if sum(expanded) > 15 and chunk_racks:
            flush()
            expanded = list(counts)
        if sum(expanded) > 15:
            raise ValueError("one rack exceeds the native 15-tile super-rack bound")
        chunk_indices.append(index)
        chunk_racks.append(counts)
        super_rack = expanded
    flush()
    if any(item is None for item in output):
        raise RuntimeError("native multi-temperature chunking left missing rack rows")
    return [item for item in output if item is not None]


@_native_call
def native_topk_static_equity(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon, k: int = 3):
    """Return deterministic top-k plays by static equity for opponent belief filtering."""
    import scrabble_native

    _ensure_trie(lexicon)
    raw = scrabble_native.topk_plays_static_equity(
        pack_board_cells(board), _rack_counts(rack), pack_cross_masks(board, lexicon), int(k)
    )
    out = []
    for value, score, main_word, row, col, direction, placements_raw in raw:
        placements = tuple(
            Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
            for row_i, col_i, letter_idx, is_blank in placements_raw
        )
        out.append((float(value), Move(
            kind="play", placements=placements, score=score, main_word=main_word,
            direction=direction, row=row, col=col,
        )))
    return out


@_native_call
def native_sample_softmax_reply(board, rack, lexicon: Lexicon, *, temperature: float, seed: int):
    """Sample one full-support native reply; returns the move and legal-action count."""
    import scrabble_native

    _ensure_trie(lexicon)
    raw, count = scrabble_native.sample_softmax_play(
        pack_board_cells(board),
        _rack_counts(rack),
        pack_cross_masks(board, lexicon),
        float(temperature),
        int(seed),
    )
    return (None if raw is None else scored_tuple_to_move(raw)), int(count)


def _normalize_rng_state(rng_state):
    if isinstance(rng_state, list) and len(rng_state) == 3:
        version, state, gauss = rng_state
        return (version, tuple(state), gauss)
    return rng_state


def scored_tuple_to_move(raw) -> Move:
    score, main_word, row, col, direction, placements_raw, words = raw
    placements = tuple(
        Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
        for row_i, col_i, letter_idx, is_blank in placements_raw
    )
    return Move(
        kind="play",
        placements=placements,
        score=score,
        words=tuple(words),
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )


@_native_call
def native_rank_search_candidates(
    view: PublicView,
    *,
    candidates: int,
    candidate_pool: str,
) -> list[Move]:
    import scrabble_native

    _ensure_trie(view.lexicon)
    packed = scrabble_native.rank_search_candidates_py(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        pack_cross_masks(view.board, view.lexicon),
        candidates,
        candidate_pool,
    )
    return [scored_tuple_to_move(item) for item in packed]


@_native_call
def native_list_plays(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> list[Move]:
    import scrabble_native

    _ensure_trie(lexicon)
    packed = scrabble_native.list_plays(
        pack_board_cells(board),
        _rack_counts(rack),
        pack_cross_masks(board, lexicon),
    )
    return [scored_tuple_to_move(item) for item in packed]


@_native_call
def native_list_plays_gaddag(
    board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon
) -> list[Move]:
    """Enumerate the complete legal move list through the experimental wide GADDAG."""
    import scrabble_native

    _ensure_trie(lexicon)
    _ensure_gaddag(lexicon)
    packed = scrabble_native.list_plays_gaddag(
        pack_board_cells(board),
        _rack_counts(rack),
        pack_cross_masks(board, lexicon),
    )
    return [scored_tuple_to_move(item) for item in packed]


@_native_call
def native_diagnostic_depth2_trial_value(
    view: PublicView,
    move: Move,
    sampled,
    *,
    seed: int,
    consecutive_zeros: int | None = None,
    transition: str = "legal_state",
    reply_model: str = "max_score",
) -> float:
    """Evaluate one fixed public-consistent opponent world with the Rust depth-2 model."""
    import random
    import scrabble_native

    from .tiles import LETTERS

    if transition not in ("legacy", "legal_state"):
        raise ValueError("transition must be 'legacy' or 'legal_state'")
    if transition != "legacy" and reply_model != "max_score":
        raise ValueError("diagnostic reply models are supported only for legacy depth-2")
    if reply_model == "max_score":
        reply_topk, reply_score_uniform, reply_tau = 0, False, 10.0
    elif reply_model == "score_top3_uniform":
        reply_topk, reply_score_uniform, reply_tau = 3, True, 10.0
    elif reply_model == "equity_softmax_all":
        reply_topk, reply_score_uniform, reply_tau = 2 * sys.maxsize + 1, False, 4.0
    else:
        raise ValueError(f"unsupported diagnostic reply model: {reply_model}")
    _ensure_trie(view.lexicon)
    root_placements = [
        (p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank))
        for p in move.placements
    ]
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    return float(
        scrabble_native.diagnostic_depth2_trial_value(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            unseen,
            [tile.token() if isinstance(tile, Tile) else str(tile) for tile in sampled],
            root_placements,
            random.Random(int(seed)).getstate(),
            transition,
            view.endgame_mode,
            int(view.consecutive_zeros if consecutive_zeros is None else consecutive_zeros),
            reply_topk,
            reply_tau,
            reply_score_uniform,
        )
    )


@_native_call
def native_diagnostic_depth2_trial_values(
    view: PublicView,
    moves,
    worlds,
    *,
    transition: str = "legal_state",
    endgame_mode: str = "wespa_double",
) -> list[list[float]]:
    """Evaluate an action-by-world matrix while sharing the Rust root frontier."""
    import random
    import scrabble_native

    from .tiles import LETTERS

    if transition != "legal_state":
        raise ValueError("M736 batch evaluation supports legal_state only")
    if not moves or not worlds:
        raise ValueError("M736 batch evaluation needs moves and worlds")
    _ensure_trie(view.lexicon)
    root_keys = [
        [(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
        for move in moves
    ]
    sampled_worlds = [
        [tile.token() if isinstance(tile, Tile) else str(tile) for tile in world["rack"]]
        for world in worlds
    ]
    rng_states = [random.Random(int(world["evaluator_seed"])).getstate() for world in worlds]
    unseen = sorted((str(token), int(count)) for token, count in view.unseen.items() if count)
    matrix = scrabble_native.diagnostic_depth2_trial_values(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        sampled_worlds,
        root_keys,
        rng_states,
        endgame_mode,
        int(view.consecutive_zeros),
    )
    output = [list(map(float, row)) for row in matrix]
    if len(output) != len(moves) or any(len(row) != len(worlds) for row in output):
        raise RuntimeError("M736 native batch returned an invalid matrix shape")
    return output


@_native_call
def init_kwg_from_path(path: Path | str) -> None:
    """Load Macondo ``.kwg`` bytes into the native GADDAG static."""
    global _KWG_PATH
    import scrabble_native

    resolved = Path(path).resolve()
    status = resolved.stat()
    key = (resolved, status.st_size, status.st_mtime_ns, status.st_ino)
    if _KWG_PATH != (*key, native_generations(scrabble_native)[2]):
        scrabble_native.init_kwg(resolved.read_bytes())
        _KWG_PATH = (*key, native_generations(scrabble_native)[2])


@_native_call
def native_list_plays_kwg(
    board,
    rack: tuple[Tile, ...] | list[Tile],
    lexicon: Lexicon,
    *,
    kwg_path: Path | str,
) -> list[Move]:
    import scrabble_native

    _ensure_trie(lexicon)
    init_kwg_from_path(kwg_path)
    packed = scrabble_native.list_plays_kwg(
        pack_board_cells(board),
        _rack_counts(rack),
        pack_cross_masks(board, lexicon),
    )
    return [scored_tuple_to_move(item) for item in packed]


def native_heuristic_choose(view: PublicView) -> Move | None:
    from .evaluate import equity
    from .moves import tie_key

    plays = native_list_plays(view.board, view.rack, view.lexicon)
    if not plays:
        return None
    return max(
        plays,
        key=lambda move: (
            equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
            move.score,
            tie_key(move),
        ),
    )


@_native_call
def native_search_choose(
    view: PublicView, agent, stats=None, *, trie_ensured: bool = False
) -> Move | None:
    """Champion depth-1 rollout in Rust (`search_choose`); one PyO3 round-trip per choose."""
    import time

    import scrabble_native

    # A caller's trie_ensured hint can go stale before we acquire the lock.
    _ensure_trie(view.lexicon)
    unseen = sorted(
        (str(letter), int(count))
        for letter, count in view.unseen.items()
        if int(count) > 0
    )
    started = time.perf_counter()
    board_cells = pack_board_cells(view.board)
    rack_counts = _rack_counts(view.rack)
    cross_masks = pack_cross_masks(view.board, view.lexicon)
    decision_deadline_ms = None
    decision_budget = getattr(agent, "total_decision_deadline_ms", None)
    if decision_budget is not None:
        elapsed_ms = (
            (time.perf_counter() - agent._active_decision_started) * 1000.0
            if agent._active_decision_started is not None
            else 0.0
        )
        decision_deadline_ms = agent._remaining_decision_budget_ms(
            decision_budget,
            decision_budget,
            elapsed_ms,
            agent.search_decision_deadline_reserve_ms,
        )
    (
        packed,
        new_rng,
        completed_trials,
        candidate_estimates,
        selected_index,
        immediate_rackout_override,
        counter_stats,
    ) = scrabble_native.search_choose(
        board_cells,
        rack_counts,
        cross_masks,
        unseen,
        view.opponent_rack_size,
        agent._search_seed,
        agent.candidates,
        agent.trials,
        agent.reject_score_sacrifice_override,
        agent.rng.getstate(),
        agent.candidate_pool,
        deadline_ms=decision_deadline_ms,
        pair_trial_samples=bool(getattr(agent, "pair_trial_samples", False)),
        pair_trial_extra_roots=int(getattr(agent, "pair_trial_extra_roots", 0)),
        equity_lead_floor=agent.equity_lead_floor,
        skip_sole_feasible_guard=bool(getattr(agent, "skip_sole_feasible_guard", False)),
        endgame_aware_eval=bool(getattr(agent, "endgame_aware_eval", False)),
        pre_endgame_aware_eval=bool(getattr(agent, "pre_endgame_aware_eval", False)),
        root_score_diff=view.scores[view.player] - view.scores[1 - view.player],
        enable_immediate_rackout=bool(getattr(agent, "immediate_rackout_override", False)),
        double_rackout=view.endgame_mode == "wespa_double",
        reply_equity=bool(getattr(agent, "reply_eval", "max_score") == "max_equity"),
        reply_equity_legacy_utility=bool(
            getattr(agent, "rollout_utility", "legacy") == "max_equity_reply_legacy"
        ),
        reply_counter_exposure=bool(
            getattr(agent, "reply_counter_exposure", False)
        ),
    )
    (
        ce_active,
        ce_reply_trials,
        ce_reply_switches,
        ce_root_comparisons,
        ce_root_switches,
        ce_counter_racks,
        ce_elapsed_ms,
        ce_fallback,
    ) = counter_stats
    elapsed = time.perf_counter() - started
    agent.last_native_rollout_candidate_estimates = candidate_estimates
    agent.last_native_rollout_selected_index = selected_index
    agent.last_native_immediate_rackout_override = immediate_rackout_override
    agent.rng.setstate(_normalize_rng_state(new_rng))
    if stats is not None:
        stats.root_generations += 1
        stats.root_gen_seconds += elapsed
        stats.native_search_call_ms = elapsed * 1000.0
        stats.opponent_reply_max_score_calls = 0
        stats.opponent_reply_generations = completed_trials
        stats.simulations = completed_trials
        stats.immediate_rackout_override = immediate_rackout_override
        stats.counter_exposure_active = bool(ce_active)
        stats.counter_exposure_reply_trials = int(ce_reply_trials)
        stats.counter_exposure_reply_switches = int(ce_reply_switches)
        stats.counter_exposure_root_comparisons = int(ce_root_comparisons)
        stats.counter_exposure_root_switches = int(ce_root_switches)
        stats.counter_exposure_counter_racks = int(ce_counter_racks)
        stats.counter_exposure_elapsed_ms = float(ce_elapsed_ms)
        stats.counter_exposure_fallback = bool(ce_fallback)
    elif agent.last_stats is not None:
        agent.last_stats.root_generations += 1
        agent.last_stats.root_gen_seconds += elapsed
        agent.last_stats.native_search_call_ms = elapsed * 1000.0
        agent.last_stats.opponent_reply_max_score_calls = 0
        agent.last_stats.opponent_reply_generations = completed_trials
        agent.last_stats.simulations = completed_trials
        agent.last_stats.immediate_rackout_override = immediate_rackout_override
        agent.last_stats.counter_exposure_active = bool(ce_active)
        agent.last_stats.counter_exposure_reply_trials = int(ce_reply_trials)
        agent.last_stats.counter_exposure_reply_switches = int(ce_reply_switches)
        agent.last_stats.counter_exposure_root_comparisons = int(ce_root_comparisons)
        agent.last_stats.counter_exposure_root_switches = int(ce_root_switches)
        agent.last_stats.counter_exposure_counter_racks = int(ce_counter_racks)
        agent.last_stats.counter_exposure_elapsed_ms = float(ce_elapsed_ms)
        agent.last_stats.counter_exposure_fallback = bool(ce_fallback)
    if packed is None:
        return None
    return scored_tuple_to_move(packed)


_BAI_STOP_REASONS = {1: "gk16", 2: "budget", 3: "deadline", 4: "trial_error"}


def _bai_stop_reason_from_code(stop_code) -> str:
    try:
        code = int(stop_code)
    except (TypeError, ValueError):
        return ""
    return _BAI_STOP_REASONS.get(code, "")


def _require_native_serial_bai(agent, native_mod) -> None:
    """Fail closed: serial BAI must use the native Rust path, never Python uniform."""
    if str(getattr(agent, "search_depth2_allocator", "uniform")) != "serial_top_two_ids_gk16":
        return
    if not hasattr(native_mod, "search_choose_depth2") or not hasattr(
        native_mod, "last_depth2_bai_telemetry"
    ):
        raise ValueError(
            "serial_top_two_ids_gk16 requires native Rust BAI "
            "(search_choose_depth2 and last_depth2_bai_telemetry)"
        )


def _require_native_serial_bai_result(
    agent, scheduled, folded, full, fallback, stop_code
) -> str:
    """Fail closed after native return: never treat missing BAI telemetry as uniform."""
    reason = _bai_stop_reason_from_code(stop_code)
    if str(getattr(agent, "search_depth2_allocator", "uniform")) != "serial_top_two_ids_gk16":
        return reason
    try:
        scheduled_i = int(scheduled)
        folded_i = int(folded)
        full_i = int(full)
        fallback_i = int(fallback)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "serial_top_two_ids_gk16 requires valid native BAI telemetry"
        ) from exc
    # Native BAI folds only complete trials into both `folded` and `full`.
    # Deadline/trial_error may leave folded << scheduled and fallback 0 or 1.
    if (
        not reason
        or scheduled_i < 0
        or folded_i < 0
        or full_i < 0
        or fallback_i < 0
        or folded_i != full_i
        or folded_i > scheduled_i
        or fallback_i > scheduled_i - folded_i
    ):
        raise ValueError(
            "serial_top_two_ids_gk16 requires valid native BAI telemetry "
            f"(stop_reason={reason!r}, scheduled={scheduled_i}, folded={folded_i}, "
            f"full={full_i}, fallback={fallback_i})"
        )
    return reason


@_native_call
def native_search_choose_depth2(
    view: PublicView,
    agent,
    stats=None,
    *,
    rollout_depth_override: int | None = None,
    trie_ensured: bool = False,
) -> Move | None:
    """Depth-2 legacy rollout in Rust (S3-D2); mirrors ``SearchAgent._evaluate_depth2``."""
    import time

    import scrabble_native

    _require_native_serial_bai(agent, scrabble_native)
    # A caller's trie_ensured hint can go stale before we acquire the lock.
    _ensure_trie(view.lexicon)
    unseen = sorted(
        (str(letter), int(count))
        for letter, count in view.unseen.items()
        if int(count) > 0
    )
    weight = agent.match_margin_weight
    if weight is None or weight == 0.0:
        margin_bias = 0.0
    else:
        spread = view.scores[view.player] - view.scores[1 - view.player]
        margin_bias = weight * spread
    started = time.perf_counter()
    pv_key = _placement_key_for_native(agent._last_chosen_placement_key)
    posterior = getattr(agent, "_current_rack_posterior", None)
    posterior_racks = (
        [(list(rack), float(weight)) for rack, weight in posterior.particles]
        if posterior is not None and posterior.updated
        else None
    )
    native_call_started = time.perf_counter()
    packed, new_rng, cap_hit, trials_full, trials_fallback, equity_gated, effective_cap_ms, candidate_visit_data, bingo_extension_trials, cross_mask_entries_updated, diagnostics, peg1_preendgame_diagnostics = (
        scrabble_native.search_choose_depth2(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            pack_cross_masks(view.board, view.lexicon),
            unseen,
            view.opponent_rack_size,
            view.bag_count,
            agent.candidates,
            agent.trials,
            agent._remaining_decision_budget_ms(
                agent.rollout_depth_ms_cap,
                agent.total_decision_deadline_ms,
                (time.perf_counter() - agent._active_decision_started) * 1000.0
                if agent.total_decision_deadline_ms is not None
                and agent._active_decision_started is not None
                else 0.0,
                agent.search_decision_deadline_reserve_ms,
            ),
            agent.reject_score_sacrifice_override,
            agent.rng.getstate(),
            agent.candidate_pool,
            agent.pair_trial_samples,
            agent.depth2_equity_gap_max,
            margin_bias,
            agent.depth2_trial_rebalance_top_k,
            agent.leave_weighted_rack_sample,
            pv_key,
            agent.depth2_pv_candidate_first,
            agent.depth2_inner_eval,
            agent.depth2_sequential_halving,
            agent.depth2_peg1_worlds,
            int(agent.rollout_depth if rollout_depth_override is None else rollout_depth_override),
            agent.depth2_stop99,
            *_native_reply_policy_args(agent),
            bool(agent.depth2_reply_score_uniform),
            bool(agent.depth2_pure_trials),
            posterior_racks,
            str(getattr(agent, "depth2_objective", "spread")),
            float(view.scores[view.player] - view.scores[1 - view.player]),
            str(getattr(agent, "depth2_transition", "legacy")),
            view.endgame_mode,
            int(view.consecutive_zeros),
            bool(getattr(agent, "depth2_rack_sampling", "uniform") == "bingo_stratified"),
            bool(getattr(agent, "depth2_rack_sampling", "uniform") == "board_bingo_stratified"),
            str(getattr(agent, "search_clock_policy", "flat")),
            str(getattr(agent, "search_depth2_allocator", "uniform")),
            bool(getattr(agent, "bingo_quiescence_extension", False)),
            bool(getattr(agent, "incremental_cross_masks", False)),
            bool(getattr(agent, "search_depth2_rave_rack_leave", False)),
            bool(getattr(agent, "search_parallel_rollouts", False)),
            str(getattr(agent, "search_parallel_root_policy", "legacy_fixed")),
            bool(getattr(agent, "search_parallel_root_movegen", False)),
            bool(getattr(agent, "search_rack_point_control_variate", False)),
            bool(getattr(agent, "search_antithetic_rack_pairs", False)),
            bool(getattr(agent, "search_complete_game_rollouts", False)),
            bool(getattr(agent, "search_depth2_mccfr_rack_response", False)),
            bool(getattr(agent, "search_depth2_ismcts_rack_response", False)),
            bool(getattr(agent, "search_depth2_movegen_context_cache", False)),
            bool(getattr(agent, "depth2_peg1_preendgame", False)),
            bool(getattr(agent, "depth2_peg1_iterative_tt", False)),
            bool(getattr(agent, "depth2_peg1_shared_tt", False)),
            bool(getattr(agent, "depth2_peg1_group_duplicate_draws", False)),
            bool(getattr(agent, "depth2_peg1_round_robin_worlds", False)),
            bool(getattr(agent, "depth2_peg1_lmr", False)),
            bool(getattr(agent, "depth2_peg1_aspiration", False)),
            bool(getattr(agent, "depth2_peg1_pvs", False)),
            bool(getattr(agent, "bingo_threat_extension", False)),
            bool(getattr(agent, "lead_flip_extension", False)),
            bool(getattr(agent, "search_gumbel_root_policy_improvement", False)),
            bool(getattr(agent, "total_decision_deadline_ms", None) is not None),
            bool(getattr(agent, "search_cooperative_movegen_deadline", False)),
            bool(getattr(agent, "diagnostic_depth2_stage_timing", False)),
            bool(getattr(agent, "diagnostic_response_cache_probe", False)),
            bool(getattr(agent, "search_cached_equity_rank_keys", True)),
            bool(getattr(agent, "decision_trace", False)),
            bool(getattr(agent, "search_native_partial_opponent_rack", False)),
            bool(getattr(agent, "search_depth2_symmetric_root_support", False)),
            bool(getattr(agent, "search_depth2_parallel_inner_movegen", False)),
            getattr(agent, "diagnostic_fixed_root_keys", None),
        )
    )
    native_search_call_ms = (time.perf_counter() - native_call_started) * 1000.0
    root_movegen_ms = float(scrabble_native.last_depth2_root_movegen_ms())
    (candidate_visits, candidate_root_ids, cap_meter_elapsed_ms,
     candidate_trial_elapsed_ms, candidate_trial_elapsed_ns,
     candidate_mean_values, selected_candidate_index) = candidate_visit_data
    peg1_base_diagnostics, peg1_iterative_tt_diagnostics, peg1_lmr_diagnostics, peg1_aspiration_diagnostics, peg1_pvs_diagnostics, cvar_diagnostics = peg1_preendgame_diagnostics
    cvar_active, cvar_eligible_candidates, cvar_mean_fallback, diagnostic_stage_times = cvar_diagnostics
    cvar_state_band, cvar_lower_active, cvar_upper_active = scrabble_native.last_depth2_cvar_diagnostics()
    bai_scheduled, bai_folded, bai_full, bai_fallback, bai_stop_code = (0, 0, 0, 0, 0)
    if hasattr(scrabble_native, "last_depth2_bai_telemetry"):
        bai_scheduled, bai_folded, bai_full, bai_fallback, bai_stop_code = (
            scrabble_native.last_depth2_bai_telemetry()
        )
    bai_stop_reason = _require_native_serial_bai_result(
        agent, bai_scheduled, bai_folded, bai_full, bai_fallback, bai_stop_code
    )
    (
        peg1_preendgame_finalists,
        peg1_preendgame_worlds_completed,
        peg1_preendgame_nodes,
        peg1_preendgame_terminal_leaves,
        peg1_preendgame_greedy_leaves,
        peg1_preendgame_fallback,
        peg1_preendgame_elapsed_ms,
        peg1_preendgame_stage0_ranks,
    ) = peg1_base_diagnostics
    (
        peg1_iterative_tt_stage0_candidates,
        peg1_iterative_tt_stage0_worlds_per_candidate,
        peg1_iterative_tt_probes,
        peg1_iterative_tt_hits,
        peg1_iterative_tt_cutoffs,
        peg1_iterative_tt_cross_world_probes,
        peg1_iterative_tt_cross_world_hits,
        peg1_iterative_tt_max_completed_depth,
        peg1_bstar_expansions,
        peg1_bstar_bound_updates,
        peg1_bstar_proof_terminations,
        peg1_bstar_invalid_intervals,
    ) = peg1_iterative_tt_diagnostics
    peg1_lmr_reductions, peg1_lmr_researches = peg1_lmr_diagnostics
    peg1_aspiration_fail_low, peg1_aspiration_fail_high, peg1_aspiration_researches = peg1_aspiration_diagnostics
    peg1_pvs_scouts, peg1_pvs_researches = peg1_pvs_diagnostics
    (
        board_bingo_probabilities,
        board_bingo_support_fallbacks,
        board_bingo_stratum_trials,
        rave_shared_roots,
        rave_shared_samples,
        rave_mean_abs_adjustment,
        parallel_worker_jobs,
        antithetic_pair_count,
        antithetic_pair_covariance,
        antithetic_pair_correlation,
        parallel_estimator_diagnostics,
        bingo_threat_diagnostics,
    ), movegen_context_diagnostics, (full_game_diagnostics, mccfr_diagnostics) = diagnostics
    rack_point_cv_diagnostics, parallel_root_diagnostics = parallel_estimator_diagnostics
    (
        rack_point_cv_samples,
        rack_point_cv_raw_variance,
        rack_point_cv_adjusted_variance,
        rack_point_cv_covariance,
    ) = rack_point_cv_diagnostics
    parallel_root_visits, parallel_root_peak_in_flight = parallel_root_diagnostics
    (
        bingo_threat_tests,
        bingo_threats_found,
        bingo_threat_extension_trials,
        bingo_threats_closed,
        bingo_threat_opponent_bingos,
        lead_flip_extension_trials,
        gumbel_pool_ranks,
        gumbel_selected_roots,
        gumbel_q_ranks,
    ) = bingo_threat_diagnostics
    (
        movegen_contexts_built,
        movegen_contexts_reused,
        movegen_deadline_interrupted,
        root_movegen_interrupted,
        move_stability_diagnostics,
    ) = movegen_context_diagnostics
    (
        move_stability_rounds,
        move_stability_leader_changes,
        move_stability_early_stop,
    ) = move_stability_diagnostics
    (
        full_game_rollouts_completed,
        full_game_rollouts_incomplete,
        full_game_rollout_decisions,
        full_game_rollouts_won,
        full_game_rollout_spread_sum,
        full_game_rollout_elapsed_ms,
    ) = full_game_diagnostics
    mccfr_diagnostics, ismcts_diagnostics = mccfr_diagnostics
    (
        mccfr_iterations,
        mccfr_root_strategy,
        mccfr_root_entropy,
        mccfr_response_visits,
        mccfr_information_sets,
        mccfr_fallback,
    ) = mccfr_diagnostics
    (
        ismcts_iterations,
        ismcts_root_visits,
        ismcts_root_values,
        ismcts_root_entropy,
        ismcts_response_visits,
        ismcts_response_availability,
        ismcts_information_sets,
        ismcts_sampled_rack_worlds,
        ismcts_fallback,
    ) = ismcts_diagnostics
    elapsed = time.perf_counter() - started
    (
        diagnostic_movegen_ms,
        diagnostic_ranking_ms,
        diagnostic_trial_body_ms,
        diagnostic_reply_generation_ms,
        diagnostic_trial_setup_ms,
        diagnostic_our_response_ms,
        diagnostic_refill_draw_ms,
        diagnostic_cross_mask_ms,
        diagnostic_response_calls,
        diagnostic_response_duplicate_counts,
        diagnostic_response_duplicate_ms,
    ) = diagnostic_stage_times
    diagnostic_response_duplicates, diagnostic_response_board_duplicates = diagnostic_response_duplicate_counts
    agent.rng.setstate(_normalize_rng_state(new_rng))
    if stats is not None:
        # Legacy root_gen_seconds remains the whole PyO3 bridge interval.
        # M-383 uses the explicit nested timers without changing that field.
        stats.root_movegen_ms = float(root_movegen_ms)
        stats.native_search_call_ms = float(native_search_call_ms)
        stats.root_generations += 1
        stats.root_gen_seconds += elapsed
        stats.simulations = agent.candidates * agent.trials
        stats.depth2_cap_hit = bool(cap_hit)
        stats.depth2_effective_cap_ms = float(effective_cap_ms)
        stats.depth2_cap_meter_elapsed_ms = float(cap_meter_elapsed_ms)
        stats.move_stability_rounds = int(move_stability_rounds)
        stats.move_stability_leader_changes = int(move_stability_leader_changes)
        stats.move_stability_early_stop = bool(move_stability_early_stop)
        stats.depth2_candidate_visits = list(candidate_visits)
        stats.depth2_candidate_root_ids = [str(value) for value in candidate_root_ids]
        stats.depth2_candidate_trial_elapsed_ms = [
            [float(value) for value in values] for values in candidate_trial_elapsed_ms
        ]
        stats.depth2_candidate_trial_elapsed_ns = [
            [int(value) for value in values] for values in candidate_trial_elapsed_ns
        ]
        stats.depth2_candidate_mean_values = [
            None if value is None else float(value) for value in candidate_mean_values
        ]
        stats.depth2_selected_candidate_index = (
            None if selected_candidate_index is None else int(selected_candidate_index)
        )
        stats.gumbel_pool_ranks = list(gumbel_pool_ranks)
        stats.gumbel_selected_roots = list(gumbel_selected_roots)
        stats.gumbel_q_ranks = list(gumbel_q_ranks)
        stats.cvar_active = bool(cvar_active)
        stats.cvar_eligible_candidates = int(cvar_eligible_candidates)
        stats.cvar_mean_fallback = bool(cvar_mean_fallback)
        stats.cvar_state_band = int(cvar_state_band)
        stats.cvar_lower_active = bool(cvar_lower_active)
        stats.cvar_upper_active = bool(cvar_upper_active)
        stats.depth2_bingo_extension_trials = int(bingo_extension_trials)
        stats.bingo_threat_tests = int(bingo_threat_tests)
        stats.bingo_threats_found = int(bingo_threats_found)
        stats.bingo_threat_extension_trials = int(bingo_threat_extension_trials)
        stats.bingo_threats_closed = int(bingo_threats_closed)
        stats.bingo_threat_opponent_bingos = int(bingo_threat_opponent_bingos)
        stats.lead_flip_extension_trials = int(lead_flip_extension_trials)
        stats.depth2_cross_mask_entries_updated = int(cross_mask_entries_updated)
        stats.depth2_movegen_contexts_built = int(movegen_contexts_built)
        stats.depth2_movegen_contexts_reused = int(movegen_contexts_reused)
        stats.movegen_deadline_interrupted = bool(movegen_deadline_interrupted)
        stats.root_movegen_interrupted = bool(root_movegen_interrupted)
        stats.board_bingo_probabilities = list(board_bingo_probabilities)
        stats.board_bingo_support_fallbacks = int(board_bingo_support_fallbacks)
        stats.board_bingo_stratum_trials = int(board_bingo_stratum_trials)
        stats.rave_shared_roots = int(rave_shared_roots)
        stats.rave_shared_samples = int(rave_shared_samples)
        stats.rave_mean_abs_adjustment = float(rave_mean_abs_adjustment)
        stats.parallel_worker_jobs = [int(value) for value in parallel_worker_jobs]
        stats.parallel_root_visits = [int(value) for value in parallel_root_visits]
        stats.parallel_root_peak_in_flight = int(parallel_root_peak_in_flight)
        stats.rack_point_cv_samples = int(rack_point_cv_samples)
        stats.rack_point_cv_raw_variance = float(rack_point_cv_raw_variance)
        stats.rack_point_cv_adjusted_variance = float(rack_point_cv_adjusted_variance)
        stats.rack_point_cv_covariance = float(rack_point_cv_covariance)
        stats.native_partial_opponent_rack_active = bool(
            getattr(agent, "search_native_partial_opponent_rack", False)
        )
        stats.antithetic_pair_count = int(antithetic_pair_count)
        stats.antithetic_pair_covariance = float(antithetic_pair_covariance)
        stats.antithetic_pair_correlation = float(antithetic_pair_correlation)
        stats.full_game_rollouts_completed = int(full_game_rollouts_completed)
        stats.full_game_rollouts_incomplete = int(full_game_rollouts_incomplete)
        stats.full_game_rollout_decisions = int(full_game_rollout_decisions)
        stats.full_game_rollouts_won = int(full_game_rollouts_won)
        stats.full_game_rollout_spread_sum = float(full_game_rollout_spread_sum)
        stats.full_game_rollout_elapsed_ms = float(full_game_rollout_elapsed_ms)
        stats.mccfr_iterations = int(mccfr_iterations)
        stats.mccfr_root_strategy = [float(value) for value in mccfr_root_strategy]
        stats.mccfr_root_entropy = float(mccfr_root_entropy)
        stats.mccfr_response_visits = int(mccfr_response_visits)
        stats.mccfr_information_sets = int(mccfr_information_sets)
        stats.mccfr_fallback = bool(mccfr_fallback)
        stats.ismcts_iterations = int(ismcts_iterations)
        stats.ismcts_root_visits = [int(value) for value in ismcts_root_visits]
        stats.ismcts_root_values = [float(value) for value in ismcts_root_values]
        stats.ismcts_root_entropy = float(ismcts_root_entropy)
        stats.ismcts_response_visits = int(ismcts_response_visits)
        stats.ismcts_response_availability = int(ismcts_response_availability)
        stats.ismcts_information_sets = int(ismcts_information_sets)
        stats.ismcts_sampled_rack_worlds = int(ismcts_sampled_rack_worlds)
        stats.ismcts_fallback = bool(ismcts_fallback)
        stats.peg1_preendgame_finalists = int(peg1_preendgame_finalists)
        stats.peg1_preendgame_worlds_completed = int(peg1_preendgame_worlds_completed)
        stats.peg1_preendgame_nodes = int(peg1_preendgame_nodes)
        stats.peg1_preendgame_terminal_leaves = int(peg1_preendgame_terminal_leaves)
        stats.peg1_preendgame_greedy_leaves = int(peg1_preendgame_greedy_leaves)
        stats.peg1_preendgame_fallback = bool(peg1_preendgame_fallback)
        stats.peg1_preendgame_elapsed_ms = float(peg1_preendgame_elapsed_ms)
        stats.peg1_preendgame_stage0_ranks = [int(v) for v in peg1_preendgame_stage0_ranks]
        stats.peg1_iterative_tt_stage0_candidates = int(peg1_iterative_tt_stage0_candidates)
        stats.peg1_iterative_tt_stage0_worlds_per_candidate = int(peg1_iterative_tt_stage0_worlds_per_candidate)
        stats.peg1_iterative_tt_probes = int(peg1_iterative_tt_probes)
        stats.peg1_iterative_tt_hits = int(peg1_iterative_tt_hits)
        stats.peg1_iterative_tt_cutoffs = int(peg1_iterative_tt_cutoffs)
        stats.peg1_iterative_tt_cross_world_probes = int(peg1_iterative_tt_cross_world_probes)
        stats.peg1_iterative_tt_cross_world_hits = int(peg1_iterative_tt_cross_world_hits)
        stats.peg1_iterative_tt_max_completed_depth = int(peg1_iterative_tt_max_completed_depth)
        stats.peg1_bstar_expansions = int(peg1_bstar_expansions)
        stats.peg1_bstar_bound_updates = int(peg1_bstar_bound_updates)
        stats.peg1_bstar_proof_terminations = int(peg1_bstar_proof_terminations)
        stats.peg1_bstar_invalid_intervals = int(peg1_bstar_invalid_intervals)
        stats.peg1_lmr_reductions = int(peg1_lmr_reductions)
        stats.peg1_lmr_researches = int(peg1_lmr_researches)
        stats.peg1_aspiration_fail_low = int(peg1_aspiration_fail_low)
        stats.peg1_aspiration_fail_high = int(peg1_aspiration_fail_high)
        stats.peg1_aspiration_researches = int(peg1_aspiration_researches)
        stats.peg1_pvs_scouts = int(peg1_pvs_scouts)
        stats.peg1_pvs_researches = int(peg1_pvs_researches)
        stats.depth2_trials_full = int(trials_full)
        stats.depth2_trials_fallback_depth1 = int(trials_fallback)
        stats.bai_samples_scheduled = int(bai_scheduled)
        stats.bai_samples_folded = int(bai_folded)
        stats.bai_trials_full = int(bai_full)
        stats.bai_trials_fallback = int(bai_fallback)
        stats.bai_stop_reason = bai_stop_reason
        stats.depth2_equity_gated = bool(equity_gated)
        stats.diagnostic_movegen_ms = float(diagnostic_movegen_ms)
        stats.diagnostic_ranking_ms = float(diagnostic_ranking_ms)
        stats.diagnostic_trial_body_ms = float(diagnostic_trial_body_ms)
        stats.diagnostic_reply_generation_ms = float(diagnostic_reply_generation_ms)
        stats.diagnostic_trial_setup_ms = float(diagnostic_trial_setup_ms)
        stats.diagnostic_our_response_ms = float(diagnostic_our_response_ms)
        stats.diagnostic_refill_draw_ms = float(diagnostic_refill_draw_ms)
        stats.diagnostic_cross_mask_ms = float(diagnostic_cross_mask_ms)
        stats.diagnostic_response_calls = int(diagnostic_response_calls)
        stats.diagnostic_response_duplicates = int(diagnostic_response_duplicates)
        stats.diagnostic_response_board_duplicates = int(diagnostic_response_board_duplicates)
        stats.diagnostic_response_duplicate_ms = float(diagnostic_response_duplicate_ms)
    elif agent.last_stats is not None:
        agent.last_stats.root_movegen_ms = float(root_movegen_ms)
        agent.last_stats.native_search_call_ms = float(native_search_call_ms)
        agent.last_stats.root_generations += 1
        agent.last_stats.root_gen_seconds += elapsed
        agent.last_stats.simulations = agent.candidates * agent.trials
        agent.last_stats.depth2_cap_hit = bool(cap_hit)
        agent.last_stats.depth2_effective_cap_ms = float(effective_cap_ms)
        agent.last_stats.depth2_cap_meter_elapsed_ms = float(cap_meter_elapsed_ms)
        agent.last_stats.depth2_candidate_visits = list(candidate_visits)
        agent.last_stats.depth2_candidate_root_ids = [str(value) for value in candidate_root_ids]
        agent.last_stats.depth2_candidate_trial_elapsed_ms = [
            [float(value) for value in values] for values in candidate_trial_elapsed_ms
        ]
        agent.last_stats.depth2_candidate_trial_elapsed_ns = [
            [int(value) for value in values] for values in candidate_trial_elapsed_ns
        ]
        agent.last_stats.depth2_candidate_mean_values = [
            None if value is None else float(value) for value in candidate_mean_values
        ]
        agent.last_stats.depth2_selected_candidate_index = (
            None if selected_candidate_index is None else int(selected_candidate_index)
        )
        agent.last_stats.gumbel_pool_ranks = list(gumbel_pool_ranks)
        agent.last_stats.gumbel_selected_roots = list(gumbel_selected_roots)
        agent.last_stats.gumbel_q_ranks = list(gumbel_q_ranks)
        agent.last_stats.cvar_active = bool(cvar_active)
        agent.last_stats.cvar_eligible_candidates = int(cvar_eligible_candidates)
        agent.last_stats.cvar_mean_fallback = bool(cvar_mean_fallback)
        agent.last_stats.cvar_state_band = int(cvar_state_band)
        agent.last_stats.cvar_lower_active = bool(cvar_lower_active)
        agent.last_stats.cvar_upper_active = bool(cvar_upper_active)
        agent.last_stats.depth2_bingo_extension_trials = int(bingo_extension_trials)
        agent.last_stats.bingo_threat_tests = int(bingo_threat_tests)
        agent.last_stats.bingo_threats_found = int(bingo_threats_found)
        agent.last_stats.bingo_threat_extension_trials = int(bingo_threat_extension_trials)
        agent.last_stats.bingo_threats_closed = int(bingo_threats_closed)
        agent.last_stats.bingo_threat_opponent_bingos = int(bingo_threat_opponent_bingos)
        agent.last_stats.lead_flip_extension_trials = int(lead_flip_extension_trials)
        agent.last_stats.depth2_cross_mask_entries_updated = int(cross_mask_entries_updated)
        agent.last_stats.depth2_movegen_contexts_built = int(movegen_contexts_built)
        agent.last_stats.depth2_movegen_contexts_reused = int(movegen_contexts_reused)
        agent.last_stats.movegen_deadline_interrupted = bool(movegen_deadline_interrupted)
        agent.last_stats.root_movegen_interrupted = bool(root_movegen_interrupted)
        agent.last_stats.depth2_trials_full = int(trials_full)
        agent.last_stats.depth2_trials_fallback_depth1 = int(trials_fallback)
        agent.last_stats.bai_samples_scheduled = int(bai_scheduled)
        agent.last_stats.bai_samples_folded = int(bai_folded)
        agent.last_stats.bai_trials_full = int(bai_full)
        agent.last_stats.bai_trials_fallback = int(bai_fallback)
        agent.last_stats.bai_stop_reason = bai_stop_reason
        agent.last_stats.depth2_equity_gated = bool(equity_gated)
        agent.last_stats.diagnostic_movegen_ms = float(diagnostic_movegen_ms)
        agent.last_stats.diagnostic_ranking_ms = float(diagnostic_ranking_ms)
        agent.last_stats.diagnostic_trial_body_ms = float(diagnostic_trial_body_ms)
        agent.last_stats.diagnostic_reply_generation_ms = float(diagnostic_reply_generation_ms)
        agent.last_stats.diagnostic_trial_setup_ms = float(diagnostic_trial_setup_ms)
        agent.last_stats.diagnostic_our_response_ms = float(diagnostic_our_response_ms)
        agent.last_stats.diagnostic_refill_draw_ms = float(diagnostic_refill_draw_ms)
        agent.last_stats.diagnostic_cross_mask_ms = float(diagnostic_cross_mask_ms)
        agent.last_stats.diagnostic_response_calls = int(diagnostic_response_calls)
        agent.last_stats.diagnostic_response_duplicates = int(diagnostic_response_duplicates)
        agent.last_stats.diagnostic_response_board_duplicates = int(diagnostic_response_board_duplicates)
        agent.last_stats.diagnostic_response_duplicate_ms = float(diagnostic_response_duplicate_ms)
        agent.last_stats.rave_shared_roots = int(rave_shared_roots)
        agent.last_stats.rave_shared_samples = int(rave_shared_samples)
        agent.last_stats.rave_mean_abs_adjustment = float(rave_mean_abs_adjustment)
        agent.last_stats.parallel_worker_jobs = [int(value) for value in parallel_worker_jobs]
        agent.last_stats.native_partial_opponent_rack_active = bool(
            getattr(agent, "search_native_partial_opponent_rack", False)
        )
        agent.last_stats.antithetic_pair_count = int(antithetic_pair_count)
        agent.last_stats.antithetic_pair_covariance = float(antithetic_pair_covariance)
        agent.last_stats.antithetic_pair_correlation = float(antithetic_pair_correlation)
        agent.last_stats.full_game_rollouts_completed = int(full_game_rollouts_completed)
        agent.last_stats.full_game_rollouts_incomplete = int(full_game_rollouts_incomplete)
        agent.last_stats.full_game_rollout_decisions = int(full_game_rollout_decisions)
        agent.last_stats.full_game_rollouts_won = int(full_game_rollouts_won)
        agent.last_stats.full_game_rollout_spread_sum = float(full_game_rollout_spread_sum)
        agent.last_stats.full_game_rollout_elapsed_ms = float(full_game_rollout_elapsed_ms)
        agent.last_stats.mccfr_iterations = int(mccfr_iterations)
        agent.last_stats.mccfr_root_strategy = [float(value) for value in mccfr_root_strategy]
        agent.last_stats.mccfr_root_entropy = float(mccfr_root_entropy)
        agent.last_stats.mccfr_response_visits = int(mccfr_response_visits)
        agent.last_stats.mccfr_information_sets = int(mccfr_information_sets)
        agent.last_stats.mccfr_fallback = bool(mccfr_fallback)
        agent.last_stats.ismcts_iterations = int(ismcts_iterations)
        agent.last_stats.ismcts_root_visits = [int(value) for value in ismcts_root_visits]
        agent.last_stats.ismcts_root_values = [float(value) for value in ismcts_root_values]
        agent.last_stats.ismcts_root_entropy = float(ismcts_root_entropy)
        agent.last_stats.ismcts_response_visits = int(ismcts_response_visits)
        agent.last_stats.ismcts_response_availability = int(ismcts_response_availability)
        agent.last_stats.ismcts_information_sets = int(ismcts_information_sets)
        agent.last_stats.ismcts_sampled_rack_worlds = int(ismcts_sampled_rack_worlds)
        agent.last_stats.ismcts_fallback = bool(ismcts_fallback)
        agent.last_stats.peg1_preendgame_finalists = int(peg1_preendgame_finalists)
        agent.last_stats.peg1_preendgame_worlds_completed = int(peg1_preendgame_worlds_completed)
        agent.last_stats.peg1_preendgame_nodes = int(peg1_preendgame_nodes)
        agent.last_stats.peg1_preendgame_terminal_leaves = int(peg1_preendgame_terminal_leaves)
        agent.last_stats.peg1_preendgame_greedy_leaves = int(peg1_preendgame_greedy_leaves)
        agent.last_stats.peg1_preendgame_fallback = bool(peg1_preendgame_fallback)
        agent.last_stats.peg1_preendgame_elapsed_ms = float(peg1_preendgame_elapsed_ms)
        agent.last_stats.peg1_preendgame_stage0_ranks = [int(v) for v in peg1_preendgame_stage0_ranks]
        agent.last_stats.peg1_iterative_tt_stage0_candidates = int(peg1_iterative_tt_stage0_candidates)
        agent.last_stats.peg1_iterative_tt_stage0_worlds_per_candidate = int(peg1_iterative_tt_stage0_worlds_per_candidate)
        agent.last_stats.peg1_iterative_tt_probes = int(peg1_iterative_tt_probes)
        agent.last_stats.peg1_iterative_tt_hits = int(peg1_iterative_tt_hits)
        agent.last_stats.peg1_iterative_tt_cutoffs = int(peg1_iterative_tt_cutoffs)
        agent.last_stats.peg1_iterative_tt_cross_world_probes = int(peg1_iterative_tt_cross_world_probes)
        agent.last_stats.peg1_iterative_tt_cross_world_hits = int(peg1_iterative_tt_cross_world_hits)
        agent.last_stats.peg1_iterative_tt_max_completed_depth = int(peg1_iterative_tt_max_completed_depth)
        agent.last_stats.peg1_bstar_expansions = int(peg1_bstar_expansions)
        agent.last_stats.peg1_bstar_bound_updates = int(peg1_bstar_bound_updates)
        agent.last_stats.peg1_bstar_proof_terminations = int(peg1_bstar_proof_terminations)
        agent.last_stats.peg1_bstar_invalid_intervals = int(peg1_bstar_invalid_intervals)
        agent.last_stats.peg1_lmr_reductions = int(peg1_lmr_reductions)
        agent.last_stats.peg1_lmr_researches = int(peg1_lmr_researches)
        agent.last_stats.peg1_aspiration_fail_low = int(peg1_aspiration_fail_low)
        agent.last_stats.peg1_aspiration_fail_high = int(peg1_aspiration_fail_high)
        agent.last_stats.peg1_aspiration_researches = int(peg1_aspiration_researches)
        agent.last_stats.peg1_pvs_scouts = int(peg1_pvs_scouts)
        agent.last_stats.peg1_pvs_researches = int(peg1_pvs_researches)
    objective = str(getattr(agent, "depth2_objective", "spread"))
    if objective == "imm_backup":
        coverage = [int(value) for value in ismcts_root_visits]
        candidate_count = len(coverage)
        packed_values = [float(value) for value in ismcts_root_values]
        legacy_means = packed_values[:candidate_count]
        heuristic_means = packed_values[candidate_count : 2 * candidate_count]
        mixed_means = packed_values[2 * candidate_count : 3 * candidate_count]
        targets = [target for target in (agent.last_stats,) if target is not None]
        if stats is not None and stats is not agent.last_stats:
            targets.append(stats)
        for target in targets:
            target.imm_backup_active = bool(ismcts_iterations)
            target.imm_backup_fallback = bool(ismcts_fallback)
            target.imm_backup_candidate_coverage = coverage
            target.imm_backup_legacy_means = legacy_means
            target.imm_backup_heuristic_means = heuristic_means
            target.imm_backup_mixed_means = mixed_means
            target.ismcts_iterations = 0
            target.ismcts_root_visits = []
            target.ismcts_root_values = []
            target.ismcts_fallback = False
    if objective in ("despot", "despot_bound"):
        targets = [target for target in (agent.last_stats,) if target is not None]
        if stats is not None and stats is not agent.last_stats:
            targets.append(stats)
        for target in targets:
            target.despot_scenarios = int(ismcts_sampled_rack_worlds)
            target.despot_observation_branches = int(ismcts_information_sets)
            target.despot_merged_scenarios = int(ismcts_response_visits)
            target.despot_policy_nodes = int(ismcts_information_sets)
            target.despot_selected_policy_size = int(ismcts_response_availability)
            target.despot_branch_penalty = 2.0 * target.despot_selected_policy_size
            target.despot_candidate_coverage = [int(v) for v in candidate_visits]
            if objective == "despot_bound":
                bounds = [float(value) for value in ismcts_root_values]
                if len(bounds) >= 3:
                    target.despot_bound_lower = bounds[0]
                    target.despot_bound_upper = bounds[1]
                    target.despot_bound_gap = bounds[2]
                target.despot_bound_expansions = int(peg1_bstar_expansions)
                target.despot_bound_updates = int(peg1_bstar_bound_updates)
                target.despot_bound_prunes = int(peg1_bstar_proof_terminations)
                target.despot_bound_invalid = int(peg1_bstar_invalid_intervals)
                # These stable tuple slots transport the DESPOT-bound counters;
                # this objective cannot run the PEG1 pre-endgame search.
                target.peg1_bstar_expansions = 0
                target.peg1_bstar_bound_updates = 0
                target.peg1_bstar_proof_terminations = 0
                target.peg1_bstar_invalid_intervals = 0
            target.ismcts_iterations = 0
            target.ismcts_root_visits = []
            target.ismcts_root_values = []
            target.ismcts_root_entropy = 0.0
            target.ismcts_response_visits = 0
            target.ismcts_response_availability = 0
            target.ismcts_information_sets = 0
            target.ismcts_sampled_rack_worlds = 0
            target.ismcts_fallback = False
    if packed is None:
        return None
    return scored_tuple_to_move(packed)


@_native_call
def native_solve_exact(
    game, *, root_player: int | None = None, max_rack_tiles: int = 6,
    root_order: int = 0, internal_order: int = 0,
):
    """Rust exact endgame; mirrors ``endgame.solve_exact`` (R1-22)."""
    import scrabble_native

    from .endgame import EndgameResult
    from .moves import pass_move

    lexicon = game.lexicon
    if root_order not in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13):
        raise ValueError("root_order must be one of 0 through 13")
    if internal_order not in (0, 1, 2, 3):
        raise ValueError("internal_order must be one of 0, 1, 2, or 3")
    _ensure_trie(lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    score_diff, nodes, play_raw, is_pass = scrabble_native.solve_exact_endgame(
        game.endgame_mode,
        game.turn,
        (game.scores[0], game.scores[1]),
        game.consecutive_zeros,
        game.over,
        [t.token() for t in game.racks[0]],
        [t.token() for t in game.racks[1]],
        [t.token() for t in game.bag],
        pack_board_cells(game.board),
        rng_state,
        game.end_reason,
        root_player,
        max_rack_tiles,
        root_order,
        internal_order,
    )
    if is_pass or play_raw is None:
        move = pass_move()
    else:
        move = scored_tuple_to_move(play_raw)
    return EndgameResult(score_diff=score_diff, move=move, nodes=nodes, exact=True)


@_native_call
def native_solve_exact_bounded(
    game, *, time_budget_ms: int, root_player: int | None = None,
    max_rack_tiles: int = 6, preserve_completed_root_action: bool = False,
    root_order: int = 0,
):
    """Rust exact endgame with a legal fallback when its node search times out."""
    import scrabble_native

    from .endgame import EndgameResult
    from .moves import pass_move

    if root_order not in (0, 13):
        raise ValueError("bounded root_order must be 0 or 13")
    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    score_diff, nodes, play_raw, is_pass, complete, elapsed_ms = (
        scrabble_native.solve_exact_endgame_bounded(
            game.endgame_mode,
            game.turn,
            (game.scores[0], game.scores[1]),
            game.consecutive_zeros,
            game.over,
            [tile.token() for tile in game.racks[0]],
            [tile.token() for tile in game.racks[1]],
            [tile.token() for tile in game.bag],
            pack_board_cells(game.board),
            rng_state,
            _remaining_native_ms(),
            game.end_reason,
            root_player,
            max_rack_tiles,
            preserve_completed_root_action,
            root_order,
        )
    )
    move = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    return EndgameResult(score_diff=score_diff, move=move, nodes=nodes, exact=complete), complete, elapsed_ms


@_native_call
def native_solve_exact_fast_bounded(
    game, *, time_budget_ms: int, root_player: int | None = None,
    max_rack_tiles: int = 6, preserve_completed_root_action: bool = False,
    root_order: int = 0,
):
    """Compact exact endgame solver with the same bounded result contract."""
    import scrabble_native

    from .endgame import EndgameResult
    from .moves import pass_move

    if root_order not in (0, 13):
        raise ValueError("bounded root_order must be 0 or 13")
    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    score_diff, nodes, play_raw, is_pass, complete, elapsed_ms = (
        scrabble_native.solve_exact_endgame_fast_bounded(
            game.endgame_mode,
            game.turn,
            (game.scores[0], game.scores[1]),
            game.consecutive_zeros,
            game.over,
            [tile.token() for tile in game.racks[0]],
            [tile.token() for tile in game.racks[1]],
            [tile.token() for tile in game.bag],
            pack_board_cells(game.board),
            rng_state,
            _remaining_native_ms(),
            game.end_reason,
            root_player,
            max_rack_tiles,
            preserve_completed_root_action,
            root_order,
        )
    )
    move = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    return EndgameResult(score_diff=score_diff, move=move, nodes=nodes, exact=complete), bool(complete), elapsed_ms


@_native_call
def native_solve_endgame_outcome_bounded(
    game, *, time_budget_ms: int, root_player: int | None = None,
    max_rack_tiles: int = 10,
):
    """Bounded win/draw/loss proof; incomplete results retain a legal fallback."""
    import scrabble_native

    from .moves import pass_move

    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    category, nodes, play_raw, is_pass, complete, elapsed_ms = (
        scrabble_native.solve_endgame_outcome_bounded(
            game.endgame_mode,
            game.turn,
            (game.scores[0], game.scores[1]),
            game.consecutive_zeros,
            game.over,
            [tile.token() for tile in game.racks[0]],
            [tile.token() for tile in game.racks[1]],
            [tile.token() for tile in game.bag],
            pack_board_cells(game.board),
            rng_state,
            _remaining_native_ms(),
            game.end_reason,
            root_player,
            max_rack_tiles,
        )
    )
    move = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    return category, move, bool(complete), int(nodes), float(elapsed_ms)


@_native_call
def native_solve_endgame_outcome_dfpn_bounded(
    game, *, time_budget_ms: int, root_player: int | None = None,
    max_rack_tiles: int = 10, node_limit: int = 100_000,
):
    """Research-only DFPN W/D/L root solver with a legal incomplete fallback."""
    import scrabble_native

    from .moves import pass_move

    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    (category, nodes, play_raw, is_pass, complete, elapsed_ms,
     expanded_states, generated_actions, tt_entries) = (
        scrabble_native.solve_endgame_outcome_dfpn_bounded(
            game.endgame_mode,
            game.turn,
            (game.scores[0], game.scores[1]),
            game.consecutive_zeros,
            game.over,
            [tile.token() for tile in game.racks[0]],
            [tile.token() for tile in game.racks[1]],
            [tile.token() for tile in game.bag],
            pack_board_cells(game.board),
            rng_state,
            _remaining_native_ms(),
            game.end_reason,
            root_player,
            max_rack_tiles,
            max(0, int(node_limit)),
        )
    )
    move = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    return {
        "category": category,
        "move": move,
        "complete": bool(complete),
        "nodes": int(nodes),
        "elapsed_ms": float(elapsed_ms),
        "expanded_states": int(expanded_states),
        "generated_actions": int(generated_actions),
        "tt_entries": int(tt_entries),
    }


@_native_call
def native_prove_endgame_outcome_bounded(
    game, *, root_player: int, time_budget_ms: int, max_rack_tiles: int = 10,
):
    """Prove W/D/L for a fixed game state without selecting a move."""
    import scrabble_native

    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    return scrabble_native.prove_endgame_outcome_bounded(
        game.endgame_mode,
        game.turn,
        (game.scores[0], game.scores[1]),
        game.consecutive_zeros,
        game.over,
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        [tile.token() for tile in game.bag],
        pack_board_cells(game.board),
        rng_state,
        _remaining_native_ms(),
        game.end_reason,
        root_player,
        max_rack_tiles,
    )


@_native_call
def native_solve_exact_bounded_diagnostic(
    game,
    *,
    time_budget_ms: int,
    root_player: int | None = None,
    max_rack_tiles: int = 6,
    preserve_completed_root_action: bool = False,
    root_order: int = 0,
    internal_order: int = 0,
    streaming: bool = False,
    tt_action_ordering: bool = False,
    fallback_policy: int = 0,
):
    """Research-only exact search arm with move-generation work counters."""
    import scrabble_native

    from .endgame import EndgameResult
    from .moves import pass_move

    if root_order not in (0, 13, 14):
        raise ValueError("diagnostic bounded root_order must be 0, 13, or 14")
    if internal_order not in (0, 4):
        raise ValueError("diagnostic internal_order must be 0 or 4")
    if fallback_policy not in (0, 1):
        raise ValueError("diagnostic fallback_policy must be 0 or 1")
    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    result = scrabble_native.solve_exact_endgame_bounded_diagnostic(
        game.endgame_mode,
        game.turn,
        (game.scores[0], game.scores[1]),
        game.consecutive_zeros,
        game.over,
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        [tile.token() for tile in game.bag],
        pack_board_cells(game.board),
        rng_state,
        _remaining_native_ms(),
        game.end_reason,
        root_player,
        max_rack_tiles,
        preserve_completed_root_action,
        root_order,
        internal_order,
        streaming,
        tt_action_ordering,
        fallback_policy,
    )
    (
        score_diff,
        nodes,
        play_raw,
        is_pass,
        complete,
        elapsed_ms,
        work_stats,
    ) = result
    (
        generated_actions,
        completed_root_actions,
        alpha_beta_cutoffs,
        streamed_cutoff_nodes,
        deadline_movegen_interruptions,
        mtdf_passes,
        tt_action_stats,
    ) = work_stats
    tt_action_probes, tt_action_hits, tt_action_promotions, tt_action_misses = tt_action_stats
    move = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    stats = {
        "generated_actions": generated_actions,
        "completed_root_actions": completed_root_actions,
        "alpha_beta_cutoffs": alpha_beta_cutoffs,
        "streamed_cutoff_nodes": streamed_cutoff_nodes,
        "deadline_movegen_interruptions": deadline_movegen_interruptions,
        "mtdf_passes": mtdf_passes,
        "tt_action_probes": tt_action_probes,
        "tt_action_hits": tt_action_hits,
        "tt_action_promotions": tt_action_promotions,
        "tt_action_misses": tt_action_misses,
    }
    return EndgameResult(score_diff=score_diff, move=move, nodes=nodes, exact=complete), complete, elapsed_ms, stats


BAG_EMPTY_ID_EXACT_DEADLINE_MS = 5000


def bag_empty_id_exact_public_eligible(game) -> bool:
    """True when public bag count is empty and the game is unfinished.

    Combined rack sizes are read only to size the diagnostic ply cap; they are
    not a hidden-info threshold and do not exclude over-threshold bags.
    """
    if getattr(game, "over", False) or len(game.bag) != 0:
        return False
    _ = (len(game.racks[0]), len(game.racks[1]))
    return True


@_native_call
def native_solve_bag_empty_id_exact(game, *, root_player: int | None = None):
    """Opt-in diagnostic bag-empty ID exact search. Always uses a 5000ms deadline."""
    import scrabble_native

    from .endgame import EndgameResult
    from .moves import pass_move

    if not bag_empty_id_exact_public_eligible(game):
        raise ValueError("bag-empty ID exact requires an unfinished position with an empty bag")
    if not hasattr(scrabble_native, "solve_bag_empty_id_exact_endgame"):
        raise RuntimeError("installed native extension has no bag-empty ID exact diagnostic")
    _ensure_trie(game.lexicon)
    rng_state = _normalize_rng_state(game.to_dict()["rng_state"])
    (
        score_diff,
        nodes,
        play_raw,
        is_pass,
        complete,
        fallback,
        elapsed_ms,
        completed_depth,
        greedy_leaves,
        pv_root_matches,
        stop_reason,
        ply_cap,
    ) = scrabble_native.solve_bag_empty_id_exact_endgame(
        game.endgame_mode,
        game.turn,
        (game.scores[0], game.scores[1]),
        game.consecutive_zeros,
        game.over,
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        [tile.token() for tile in game.bag],
        pack_board_cells(game.board),
        rng_state,
        game.end_reason,
        root_player,
    )
    move = pass_move() if is_pass or play_raw is None else scored_tuple_to_move(play_raw)
    stats = {
        "completed_depth": completed_depth,
        "greedy_leaves": greedy_leaves,
        "pv_root_matches": pv_root_matches,
        "stop_reason": stop_reason,
        "complete": complete,
        "fallback": fallback,
        "elapsed_ms": elapsed_ms,
        "ply_cap": ply_cap,
        "deadline_ms": BAG_EMPTY_ID_EXACT_DEADLINE_MS,
    }
    return EndgameResult(score_diff=score_diff, move=move, nodes=nodes, exact=False), stats


def _pack_action(placements, direction):
    """Validate the wire types before PyO3 narrows coordinates or letters."""
    from .rules import IllegalMove

    if direction not in ("", None, "H", "V"):
        raise IllegalMove(f"unknown direction {direction}")
    packed = []
    for p in placements:
        if (type(p.row) is not int or type(p.col) is not int
                or not 0 <= p.row < BOARD_SIZE or not 0 <= p.col < BOARD_SIZE):
            raise IllegalMove("placement is off the board")
        if (type(p.is_blank) is not bool or not isinstance(p.letter, str)
                or len(p.letter) != 1 or not "A" <= p.letter <= "Z"):
            raise IllegalMove("invalid placement letter or blank flag")
        packed.append((p.row, p.col, ord(p.letter) - ord("A"), p.is_blank))
    if direction:
        return packed, (direction == "H",)
    if len(packed) == 1:
        return packed, (True, False)
    return packed, (not packed or all(item[0] == packed[0][0] for item in packed),)


@_native_call
def native_game_apply(snap: dict, move: Move, *, lexicon: Lexicon) -> dict:
    """Apply one move in Rust; returns updated snapshot fields (R1-3)."""
    import scrabble_native

    from .rules import IllegalMove

    _ensure_trie(lexicon)
    rng_state = snap["rng_state"]
    if isinstance(rng_state, list) and len(rng_state) == 3:
        version, state, gauss = rng_state
        rng_state = (version, tuple(state), gauss)
    placements, axes = _pack_action(move.placements, move.direction)
    if len(snap["scores"]) != 2:
        raise IllegalMove("expected two scores")
    for horizontal in axes:
        try:
            out = scrabble_native.game_apply(
                snap["endgame_mode"], snap["turn"], tuple(snap["scores"]),
                snap["consecutive_zeros"], snap["over"], snap["rack0"], snap["rack1"],
                snap["bag"], snap["board"], rng_state, move.kind,
                snap.get("end_reason"), placements, horizontal, list(move.exchange),
            )
            break
        except (ValueError, OverflowError, TypeError) as exc:
            # Only an unspecified single-tile axis can have another legal interpretation.
            if horizontal == axes[-1]:
                raise IllegalMove(str(exc)) from exc
    return dict(out)


@_native_call
def native_score_placements(
    board,
    placements: tuple[Placement, ...] | list[Placement],
    lexicon: Lexicon,
    *,
    direction: str,
    enforce_connection: bool = True,
) -> ScoredPlay:
    """Score via Rust ``placement_scored_play``; raises ``IllegalMove`` if Rust rejects."""
    import scrabble_native

    from .rules import IllegalMove

    _ensure_trie(lexicon)
    packed, axes = _pack_action(placements, direction)
    cells = pack_board_cells(board)
    for horizontal in axes:
        result = scrabble_native.score_placements(cells, packed, horizontal, enforce_connection)
        if result is not None:
            break
    if result is None:
        raise IllegalMove("rust score_placements rejected placement")
    score, main_word, words, row, col, axis = result
    return ScoredPlay(
        score=score,
        words=tuple(words),
        main_word=main_word,
        direction=axis,
        row=row,
        col=col,
    )


@_native_call
def native_bagless_horizon_search(
    view: PublicView,
    *,
    budget_ms: int,
    candidates: int = 12,
    deep_width: int = 4,
    max_depth: int = 6,
    candidate_pool: str = "equity_score_union",
    workers: int = 1,
    conservation: bool = False,
    fast_stuck_scan: bool = False,
):
    """Run the opt-in common-depth known-rack continuation for an empty bag."""
    import scrabble_native

    from .agents import _rank_search_candidates
    from .endgame import game_from_public_view
    from .moves import generate_plays, pass_move

    if view.bag_count != 0:
        raise ValueError("bagless horizon search requires an empty bag")
    if not 1 <= int(workers) <= 4:
        raise ValueError("bagless horizon workers must be between 1 and 4")
    _ensure_trie(view.lexicon)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    if not plays:
        return pass_move(), {
            "candidate_count": 0, "valid_candidates": 0, "completed_depth": 0,
            "value": None, "nodes": 0, "elapsed_ms": 0.0, "fallback": True,
        }

    ranked = _rank_search_candidates(
        plays, view, candidates=candidates, candidate_pool=candidate_pool
    )
    ranked_actions = list(ranked) + [pass_move()]
    candidate_keys = [
        (
            move.direction == "H",
            tuple((p.row, p.col, ord(p.letter) - ord("A"), bool(p.is_blank))
                  for p in move.placements),
        )
        for move in ranked_actions
    ]
    game = game_from_public_view(view)
    search = (
        scrabble_native.evaluate_bounded_peg_endgame_root_candidates_broad_screen
        if workers == 1
        else scrabble_native.evaluate_bounded_peg_endgame_root_candidates_parallel_broad_screen
    )
    search_args = (
        game.endgame_mode,
        game.turn,
        (game.scores[0], game.scores[1]),
        game.consecutive_zeros,
        game.over,
        [tile.token() for tile in game.racks[0]],
        [tile.token() for tile in game.racks[1]],
        [tile.token() for tile in game.bag],
        pack_board_cells(game.board),
        _normalize_rng_state(game.rng.getstate()),
        candidate_keys,
        _remaining_native_ms(),
        max(1, int(deep_width)),
        max(1, int(max_depth)),
    )
    if workers == 1:
        raw_valid, selected_key, value, completed_depth, nodes, elapsed_ms = search(
            *search_args, bool(conservation), bool(fast_stuck_scan)
        )
    else:
        raw_valid, selected_key, value, completed_depth, nodes, elapsed_ms = search(
            *search_args, int(workers)
        )
    if not all(raw_valid):
        raise RuntimeError("native bagless horizon search rejected a legal root candidate")
    selected_key = (
        None if selected_key is None
        else (bool(selected_key[0]), tuple(tuple(item) for item in selected_key[1]))
    )
    by_key = dict(zip(candidate_keys, ranked_actions))
    move = by_key.get(selected_key) if selected_key is not None else None
    fallback = int(completed_depth) == 0 or move is None
    if move is None:
        move = ranked[0]
    return move, {
        "candidate_count": len(ranked_actions), "valid_candidates": sum(bool(x) for x in raw_valid),
        "completed_depth": int(completed_depth),
        "value": None if value is None else int(value), "nodes": int(nodes),
        "elapsed_ms": float(elapsed_ms), "fallback": fallback,
    }
