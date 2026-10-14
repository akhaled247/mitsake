"""Diagnostic agents. None of them reads the opponent's exact rack."""

from __future__ import annotations

import random
import time
from concurrent.futures import TimeoutError as FuturesTimeoutError

from .evaluate import equity, leave_value, remaining_letters, tie_key, tile_leave
from . import move_gen_context
from .search_sampling import (
    decision_sampling_seed,
    independent_candidate_trial_rack,
    paired_trial_racks,
    sample_opponent_rack,
    stable_candidate_id,
)
from .search_stats import SearchStats
from .endgame import game_from_public_view, public_view_exact_eligible, solve_exact
from .game import PublicView
from .moves import Move, generate_exchanges, generate_plays, generate_plays_max_score, pass_move
from .tiles import EXCHANGE_MIN_BAG, Tile


class RandomAgent:
    """`plays`: uniform over legal plays, else exchanges, else pass.

    `uniform`: uniform over plays, every exchange multiset, and pass together.
    """

    def __init__(self, seed: int = 0, mode: str = "plays") -> None:
        if mode not in ("plays", "uniform"):
            raise ValueError(mode)
        self.rng = random.Random(seed)
        self.mode = mode

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        exchanges = generate_exchanges(view.rack, view.bag_count)
        if self.mode == "uniform":
            options: list[Move] = list(plays)
            options.extend(exchanges)
            options.append(pass_move())
            return options[self.rng.randrange(len(options))]
        if plays:
            return plays[self.rng.randrange(len(plays))]
        if exchanges:
            return exchanges[self.rng.randrange(len(exchanges))]
        return pass_move()


class GreedyAgent:
    """Maximum immediate score. Ties break toward the higher leave value."""

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        return max(
            plays,
            key=lambda move: (
                move.score,
                leave_value(remaining_letters(view.rack, move.placements)),
                tie_key(move),
            ),
        )


class HeuristicAgent:
    """Score plus placeholder leave value, minus a penalty for opening a triple-word square."""

    def choose(self, view: PublicView) -> Move:
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return _fallback_exchange(view)
        return max(
            plays,
            key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
        )


class SearchAgent:
    """Two-ply sample: opponent rack drawn from the unseen multiset, then a reply policy.

    The true opponent rack is not an input. Trials that share an unseen multiset and a
    seed see the same samples, whether those tiles sit in the bag or on the hidden rack.

    ``reply_eval="max_score"`` uses incremental max immediate score (greedy reply).
    With ``rollout_utility="legacy"`` (default), trial value is
    ``our_score - reply_score + leave``. With ``rollout_utility="equity_minus_reply_score"``,
    trial value is ``equity(our_move) - reply_score`` (exposure included on our move).
    With ``rollout_utility="root_playout_spread"``, a root play that empties the rack
    while the bag is empty and the sampled tiles are the whole opponent rack is scored
    ``move.score + 2 * opponent face value`` and does not charge a reply. Every other
    trial stays on the legacy expression.
    ``reply_eval="max_equity"`` picks the opponent's best ``equity`` play and scores
    ``equity(our_move) - equity(reply)`` (``rollout_utility`` ignored).
    """

    def __init__(
        self,
        seed: int = 0,
        candidates: int = 6,
        trials: int = 4,
        *,
        exact_endgame: bool = True,
        reply_eval: str = "max_score",
        rollout_utility: str = "legacy",
        pair_trial_samples: bool = False,
        isolated_trial_sampling: bool = False,
    ) -> None:
        if reply_eval not in ("max_score", "max_equity"):
            raise ValueError(reply_eval)
        if rollout_utility not in ("legacy", "equity_minus_reply_score", "root_playout_spread"):
            raise ValueError(rollout_utility)
        self.rng = random.Random(seed)
        self._search_seed = seed
        self.candidates = candidates
        self.trials = trials
        self.exact_endgame = exact_endgame
        self.reply_eval = reply_eval
        self.rollout_utility = rollout_utility
        self.pair_trial_samples = pair_trial_samples
        self.isolated_trial_sampling = isolated_trial_sampling
        self.decision_index = 0
        self.root_playout_trials = 0
        self.last_stats: SearchStats | None = None

    def choose(self, view: PublicView) -> Move:
        started = time.perf_counter()
        move_gen_context.clear_board_gen_context_cache()
        stats = SearchStats(candidates=self.candidates, trials=self.trials)
        if self.exact_endgame and public_view_exact_eligible(view):
            exact_started = time.perf_counter()
            try:
                game = game_from_public_view(view)
                result = solve_exact(game, root_player=view.player)
                stats.exact_seconds = time.perf_counter() - exact_started
                root_started = time.perf_counter()
                stats.root_legal_moves = len(generate_plays(view.board, view.rack, view.lexicon))
                stats.root_gen_seconds = time.perf_counter() - root_started
                stats.wall_seconds = time.perf_counter() - started
                self.last_stats = stats
                if result.move is not None:
                    self.decision_index += 1
                    return result.move
            except (ValueError, FuturesTimeoutError):
                stats.exact_seconds = time.perf_counter() - exact_started
        root_started = time.perf_counter()
        plays = generate_plays(view.board, view.rack, view.lexicon)
        stats.root_gen_seconds = time.perf_counter() - root_started
        stats.root_legal_moves = len(plays)
        if not plays:
            stats.wall_seconds = time.perf_counter() - started
            self.last_stats = stats
            self.decision_index += 1
            return _fallback_exchange(view)
        ranked = sorted(
            plays,
            key=lambda move: (equity(view.board, view.rack, move), move.score, tie_key(move)),
            reverse=True,
        )[: self.candidates]
        best = ranked[0]
        best_value = -10**18
        trial_samples: list[list[Tile]] | None = None
        decision_seed = 0
        if self.isolated_trial_sampling:
            decision_seed = decision_sampling_seed(self._search_seed, self.decision_index)
            if self.pair_trial_samples:
                sampling_started = time.perf_counter()
                trial_samples = paired_trial_racks(
                    view.unseen,
                    view.opponent_rack_size,
                    self.trials,
                    decision_seed,
                )
                stats.sampling_seconds += time.perf_counter() - sampling_started
                stats.sample_draws = self.trials
        elif self.pair_trial_samples:
            trial_samples = [
                _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)
                for _ in range(self.trials)
            ]
        for move in ranked:
            after = view.board.copy()
            for placement in move.placements:
                after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            total = 0.0
            candidate_id = stable_candidate_id(move) if self.isolated_trial_sampling else 0
            for trial_index in range(self.trials):
                stats.simulations += 1
                if trial_samples is not None:
                    sampled = trial_samples[trial_index]
                elif self.isolated_trial_sampling:
                    sample_started = time.perf_counter()
                    sampled = independent_candidate_trial_rack(
                        view.unseen,
                        view.opponent_rack_size,
                        decision_seed,
                        candidate_id,
                        trial_index,
                    )
                    stats.sampling_seconds += time.perf_counter() - sample_started
                    stats.sample_draws += 1
                else:
                    sampled = _sample_tiles(view.unseen, view.opponent_rack_size, self.rng)
                total += _rollout_trial_value(
                    view,
                    move,
                    after,
                    sampled,
                    reply_eval=self.reply_eval,
                    rollout_utility=self.rollout_utility,
                    stats=stats,
                )
            mean = total / self.trials
            if mean > best_value:
                best_value = mean
                best = move
        stats.board_gen_context_lookups = move_gen_context.context_lookups
        stats.board_gen_context_hits = move_gen_context.context_hits
        stats.wall_seconds = time.perf_counter() - started
        self.root_playout_trials += stats.root_playout_trials
        self.last_stats = stats
        self.decision_index += 1
        return best


def make_agent(name: str, seed: int = 0, candidates: int = 6, trials: int = 4):
    if name == "random":
        return RandomAgent(seed, mode="plays")
    if name == "uniform":
        return RandomAgent(seed, mode="uniform")
    if name == "greedy":
        return GreedyAgent()
    if name == "heuristic":
        return HeuristicAgent()
    if name == "search":
        return SearchAgent(
            seed=seed,
            candidates=candidates,
            trials=trials,
            exact_endgame=True,
            reply_eval="max_score",
        )
    raise ValueError(f"unknown agent {name}")


def _is_root_playout(view: PublicView, move: Move, sampled: list[Tile]) -> bool:
    """True only for the EX-014 terminal branch.

    The mover played every tile, the bag cannot refill, and the sample is the
    whole opponent rack. Pass and exchange fail the kind check. A partial
    unseen multiset is not settled here.
    """
    if move.kind != "play" or view.bag_count != 0:
        return False
    if remaining_letters(view.rack, move.placements):
        return False
    if sum(view.unseen.values()) != view.opponent_rack_size:
        return False
    return len(sampled) == view.opponent_rack_size


def _rollout_trial_value(
    view: PublicView,
    move: Move,
    after,
    sampled: list[Tile],
    *,
    reply_eval: str,
    rollout_utility: str = "legacy",
    stats: SearchStats,
) -> float:
    if reply_eval == "max_equity":
        reply_started = time.perf_counter()
        reply_plays = generate_plays(after, sampled, view.lexicon)
        stats.reply_seconds += time.perf_counter() - reply_started
        stats.opponent_reply_generations += 1
        count = len(reply_plays)
        stats.opponent_legal_moves_total += count
        if count > stats.opponent_legal_moves_max:
            stats.opponent_legal_moves_max = count
        if reply_plays:
            reply_value = max(
                equity(after, sampled, reply) for reply in reply_plays
            )
        else:
            reply_value = 0.0
        return equity(view.board, view.rack, move) - reply_value
    if rollout_utility == "root_playout_spread" and _is_root_playout(view, move, sampled):
        stats.root_playout_trials += 1
        return move.score + 2 * sum(tile.value for tile in sampled)
    reply_started = time.perf_counter()
    reply_summary = generate_plays_max_score(after, sampled, view.lexicon)
    stats.reply_seconds += time.perf_counter() - reply_started
    stats.opponent_reply_generations += 1
    stats.opponent_legal_moves_total += reply_summary.count
    if reply_summary.count > stats.opponent_legal_moves_max:
        stats.opponent_legal_moves_max = reply_summary.count
    reply_score = reply_summary.max_score
    if rollout_utility == "equity_minus_reply_score":
        return equity(view.board, view.rack, move) - reply_score
    leave = leave_value(remaining_letters(view.rack, move.placements))
    return move.score - reply_score + leave


def _fallback_exchange(view: PublicView) -> Move:
    if view.bag_count < EXCHANGE_MIN_BAG or not view.rack:
        return pass_move()
    ranked = sorted(view.rack, key=lambda tile: (tile_leave(tile), tile.token()))
    chosen = [tile for tile in ranked if tile_leave(tile) < 0.5]
    if not chosen:
        chosen = [ranked[0]]
    letters = tuple(sorted("?" if tile.is_blank else tile.letter for tile in chosen))
    legal = {move.exchange for move in generate_exchanges(view.rack, view.bag_count)}
    if letters not in legal:
        return pass_move()
    return Move(kind="exchange", exchange=letters)


def _sample_tiles(unseen: dict, size: int, rng: random.Random) -> list[Tile]:
    pool: list[str] = []
    for letter, count in unseen.items():
        pool.extend([letter] * count)
    rng.shuffle(pool)
    chosen = pool[:size]
    tiles: list[Tile] = []
    for letter in chosen:
        if letter == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(letter, False))
    return tiles

