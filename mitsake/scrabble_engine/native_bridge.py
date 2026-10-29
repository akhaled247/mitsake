"""Python ↔ Rust bridge for EX-008 max-score move generation."""

from __future__ import annotations

from pathlib import Path

from .board import BOARD_SIZE
from .lexicon import Lexicon, serialize_trie_for_native
from .move_gen_context import get_board_gen_context
from .game import PublicView
from .moves import BestPlayResult, Move, PlaySearchSummary, _rack_counts
from .rules import Placement, ScoredPlay
from .tiles import Tile

_TRIE_KEY: int | None = None
_KWG_PATH: Path | None = None


def _placement_key_for_native(key: tuple | None) -> list[tuple[int, int, int, bool]] | None:
    if not key:
        return None
    from .tiles import LETTERS

    out: list[tuple[int, int, int, bool]] = []
    for row, col, letter, is_blank in key:
        out.append((row, col, LETTERS.index(letter), is_blank))
    return out


def _sync_macondo_klv2(lexicon: Lexicon) -> None:
    """Keep Rust leave table aligned with lexicon (global static in native code)."""
    import scrabble_native

    from .klv2_reader import ensure_rust_klv2, lexicon_uses_klv2

    if lexicon_uses_klv2(lexicon.name):
        if not ensure_rust_klv2(lexicon.name) and hasattr(scrabble_native, "clear_nwl23_klv2"):
            scrabble_native.clear_nwl23_klv2()
    elif hasattr(scrabble_native, "clear_nwl23_klv2"):
        scrabble_native.clear_nwl23_klv2()


def _ensure_trie(lexicon: Lexicon) -> None:
    """Reload the native trie when the Lexicon object changes.

    Name and path are not enough: in-memory lists share `memory` / None.
    ``id(lexicon)`` is not enough either: a collected object can give its id
    to the next lexicon, and the trie from the dead list would stay installed.
    """
    global _TRIE_KEY
    key = lexicon.cache_token()
    if _TRIE_KEY == key:
        _sync_macondo_klv2(lexicon)
        return
    import scrabble_native

    scrabble_native.init_trie(serialize_trie_for_native(lexicon.root))
    _TRIE_KEY = key
    _sync_macondo_klv2(lexicon)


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


def native_list_plays(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> list[Move]:
    import scrabble_native

    _ensure_trie(lexicon)
    packed = scrabble_native.list_plays(
        pack_board_cells(board),
        _rack_counts(rack),
        pack_cross_masks(board, lexicon),
    )
    return [scored_tuple_to_move(item) for item in packed]


def init_kwg_from_path(path: Path | str) -> None:
    """Load Macondo ``.kwg`` bytes into the native GADDAG static."""
    global _KWG_PATH
    import scrabble_native

    resolved = Path(path).resolve()
    if _KWG_PATH == resolved:
        return
    scrabble_native.init_kwg(resolved.read_bytes())
    _KWG_PATH = resolved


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


def native_search_choose(view: PublicView, agent, stats=None) -> Move | None:
    """Champion depth-1 rollout in Rust (`search_choose`); one PyO3 round-trip per choose."""
    import time

    import scrabble_native

    _ensure_trie(view.lexicon)
    unseen = [(letter, int(count)) for letter, count in view.unseen.items()]
    started = time.perf_counter()
    packed, new_rng = scrabble_native.search_choose(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        pack_cross_masks(view.board, view.lexicon),
        unseen,
        view.opponent_rack_size,
        agent._search_seed,
        agent.candidates,
        agent.trials,
        agent.reject_score_sacrifice_override,
        agent.rng.getstate(),
        agent.candidate_pool,
    )
    elapsed = time.perf_counter() - started
    agent.rng.setstate(_normalize_rng_state(new_rng))
    if stats is not None:
        stats.root_generations += 1
        stats.root_gen_seconds += elapsed
        stats.opponent_reply_max_score_calls = 0
        stats.opponent_reply_generations = agent.candidates * agent.trials
        stats.simulations = agent.candidates * agent.trials
    elif agent.last_stats is not None:
        agent.last_stats.root_generations += 1
        agent.last_stats.root_gen_seconds += elapsed
        agent.last_stats.opponent_reply_max_score_calls = 0
        agent.last_stats.opponent_reply_generations = agent.candidates * agent.trials
        agent.last_stats.simulations = agent.candidates * agent.trials
    if packed is None:
        return None
    return scored_tuple_to_move(packed)


def native_search_choose_depth2(view: PublicView, agent, stats=None) -> Move | None:
    """Depth-2 legacy rollout in Rust (S3-D2); mirrors ``SearchAgent._evaluate_depth2``."""
    import time

    import scrabble_native

    _ensure_trie(view.lexicon)
    unseen = [(letter, int(count)) for letter, count in view.unseen.items()]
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
    packed, new_rng, cap_hit, trials_full, trials_fallback, equity_gated = (
        scrabble_native.search_choose_depth2(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            pack_cross_masks(view.board, view.lexicon),
            unseen,
            view.opponent_rack_size,
            view.bag_count,
            agent.candidates,
            agent.trials,
            agent.rollout_depth_ms_cap,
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
            int(agent.rollout_depth),
            agent.depth2_stop99,
            int(agent.depth2_reply_topk),
            float(agent.depth2_reply_tau),
            bool(agent.depth2_reply_score_uniform),
            bool(agent.depth2_pure_trials),
            posterior_racks,
            str(getattr(agent, "depth2_objective", "spread")),
            float(view.scores[view.player] - view.scores[1 - view.player]),
        )
    )
    elapsed = time.perf_counter() - started
    agent.rng.setstate(_normalize_rng_state(new_rng))
    if stats is not None:
        stats.root_generations += 1
        stats.root_gen_seconds += elapsed
        stats.simulations = agent.candidates * agent.trials
        stats.depth2_cap_hit = bool(cap_hit)
        stats.depth2_trials_full = int(trials_full)
        stats.depth2_trials_fallback_depth1 = int(trials_fallback)
        stats.depth2_equity_gated = bool(equity_gated)
    elif agent.last_stats is not None:
        agent.last_stats.root_generations += 1
        agent.last_stats.root_gen_seconds += elapsed
        agent.last_stats.simulations = agent.candidates * agent.trials
        agent.last_stats.depth2_cap_hit = bool(cap_hit)
        agent.last_stats.depth2_trials_full = int(trials_full)
        agent.last_stats.depth2_trials_fallback_depth1 = int(trials_fallback)
        agent.last_stats.depth2_equity_gated = bool(equity_gated)
    if packed is None:
        return None
    return scored_tuple_to_move(packed)


def native_solve_exact(
    game, *, root_player: int | None = None, max_rack_tiles: int = 6
):
    """Rust exact endgame; mirrors ``endgame.solve_exact`` (R1-22)."""
    import scrabble_native

    from .endgame import EndgameResult
    from .moves import pass_move

    lexicon = game.lexicon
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
    )
    if is_pass or play_raw is None:
        move = pass_move()
    else:
        move = scored_tuple_to_move(play_raw)
    return EndgameResult(score_diff=score_diff, move=move, nodes=nodes, exact=True)


def native_game_apply(snap: dict, move: Move, *, lexicon: Lexicon) -> dict:
    """Apply one move in Rust; returns updated snapshot fields (R1-3)."""
    import scrabble_native

    from .rules import IllegalMove

    _ensure_trie(lexicon)
    rng_state = snap["rng_state"]
    if isinstance(rng_state, list) and len(rng_state) == 3:
        version, state, gauss = rng_state
        rng_state = (version, tuple(state), gauss)
    placements = [
        (p.row, p.col, ord(p.letter) - ord("A"), p.is_blank) for p in move.placements
    ]
    horizontal = move.direction == "H" if move.direction else True
    try:
        out = scrabble_native.game_apply(
            snap["endgame_mode"],
            snap["turn"],
            (snap["scores"][0], snap["scores"][1]),
            snap["consecutive_zeros"],
            snap["over"],
            snap["rack0"],
            snap["rack1"],
            snap["bag"],
            snap["board"],
            rng_state,
            move.kind,
            snap.get("end_reason"),
            placements,
            horizontal,
            list(move.exchange),
        )
    except ValueError as exc:
        raise IllegalMove(str(exc)) from exc
    return dict(out)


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
    packed = [(p.row, p.col, ord(p.letter) - ord("A"), p.is_blank) for p in placements]
    horizontal = direction == "H"
    result = scrabble_native.score_placements(
        pack_board_cells(board),
        packed,
        horizontal,
    )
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
