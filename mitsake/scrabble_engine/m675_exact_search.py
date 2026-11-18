"""Bounded exact M675 search; diagnostic code, never used by production agents."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from time import monotonic

from .agents import GreedyAgent
from .board import Board
from .endgame import _clone_for_search, _utility
from .game import Game
from .m675_information_set import HiddenWorld, enumerate_hidden_worlds
from .moves import Move, generate_plays, pass_move
from .tiles import RACK_SIZE, Tile


@dataclass(slots=True)
class SearchBudget:
    max_expansions: int = 250_000
    max_seconds: float = 60.0
    max_rss_bytes: int = 2 * 1024**3
    started: float = 0.0
    expansions: int = 0

    def __post_init__(self) -> None:
        if not self.started:
            self.started = monotonic()

    def visit(self) -> None:
        self.expansions += 1
        if self.expansions > self.max_expansions:
            raise TimeoutError("M675 exact expansion cap exceeded")
        if self.started and monotonic() - self.started > self.max_seconds:
            raise TimeoutError("M675 exact wall cap exceeded")
        if self.expansions == 1 or self.expansions % 64 == 0:
            try:
                import psutil
            except ImportError as exc:
                raise RuntimeError("M675 memory cap requires psutil") from exc
            if psutil.Process().memory_info().rss > self.max_rss_bytes:
                raise MemoryError("M675 process RSS cap exceeded")


@dataclass(frozen=True, slots=True)
class WeightedState:
    game: Game
    probability: Fraction


def _tile(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    if token.islower():
        return Tile(token.upper(), True)
    return Tile(token, False)


def worlds_from_public_state(
    template: Game, *, root_player: int
) -> tuple[WeightedState, ...]:
    """Reconstruct exact hidden worlds from a root's public unseen multiset."""
    view = template.public_view(root_player)
    worlds = enumerate_hidden_worlds(
        {str(k): int(v) for k, v in view.unseen.items()},
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
    )
    result = []
    for world in worlds:
        game = _clone_for_search(template)
        opponent = 1 - root_player
        game.racks[opponent] = [_tile(token) for token in world.opponent_rack]
        game.bag = [_tile(token) for token in world.bag]
        game.assert_tile_invariant()
        result.append(WeightedState(game, world.probability))
    return tuple(result)


def public_state_to_template(row: dict, lexicon) -> Game:
    """Build a hidden-world template using only a sanitized public cohort row."""
    from .game import ENDGAME_DOUBLE

    game = Game(lexicon, seed=int(row["source_seed"]), endgame_mode=ENDGAME_DOUBLE)
    game.turn = int(row["player"])
    game.scores = list(row["scores"])
    game.consecutive_zeros = int(row["consecutive_zeros"])
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                game.board.grid[r][c] = _tile(token)
    game.board.sync_placed_count()
    root = game.turn
    game.racks = [[], []]
    game.racks[root] = [_tile(token) for token in row["rack"]]
    support = enumerate_hidden_worlds(
        row["unseen"],
        opponent_rack_size=int(row["opponent_rack_size"]),
        bag_count=int(row["bag_count"]),
    )
    initial_world = support[0]
    game.racks[1 - root] = [_tile(token) for token in initial_world.opponent_rack]
    game.bag = [_tile(token) for token in initial_world.bag]
    game.history = [dict(event) for event in row["public_history"]]
    game.rng.seed(int(row["source_seed"]))
    game.assert_tile_invariant()
    return game


def _board_key(game: Game) -> tuple:
    return tuple(
        tuple(None if cell is None else cell.token() for cell in row)
        for row in game.board.grid
    )


def root_observation_key(game: Game, root_player: int) -> tuple:
    """Information available to root; hidden opponent rack and bag omitted."""
    return (
        _board_key(game),
        tuple(game.scores),
        game.turn,
        tuple(sorted(tile.token() for tile in game.racks[root_player])),
        len(game.bag),
        game.consecutive_zeros,
        tuple(
            (row["player"], row["notation"], row["score"], tuple(row["scores"]))
            for row in game.history
        ),
        game.over,
        game.end_reason,
    )


def _chance_draws(state: Game, count: int) -> tuple[tuple[tuple[str, ...], tuple[str, ...], Fraction], ...]:
    bag_counts = Counter(tile.token() for tile in state.bag)
    splits = enumerate_hidden_worlds(
        bag_counts,
        opponent_rack_size=min(count, len(state.bag)),
        bag_count=max(0, len(state.bag) - count),
    )
    return tuple((world.opponent_rack, world.bag, world.probability) for world in splits)


def _apply_with_chance(state: Game, move: Move) -> tuple[tuple[Game, Fraction], ...]:
    if move.kind == "play":
        tiles_left_on_rack = len(state.racks[state.turn]) - len(move.placements)
        draw_count = min(max(0, RACK_SIZE - tiles_left_on_rack), len(state.bag))
    else:
        draw_count = 0
    if draw_count == 0:
        child = _clone_for_search(state)
        child.apply(move)
        return ((child, Fraction(1)),)

    children = []
    for drawn, remaining, probability in _chance_draws(state, draw_count):
        child = _clone_for_search(state)
        child.bag = [_tile(token) for token in remaining]
        child.bag.extend(_tile(token) for token in reversed(drawn))
        child.apply(move)
        children.append((child, probability))
    return tuple(children)


def _search_key(game: Game, rack_player: int | None = None) -> tuple:
    if rack_player is None:
        rack_player = game.turn
    board = tuple(
        tuple(None if cell is None else cell.token() for cell in row)
        for row in game.board.grid
    )
    rack = tuple(sorted(tile.token() for tile in game.racks[rack_player]))
    return game.lexicon.cache_token(), board, rack


def _legal_actions(game: Game, cache: dict | None = None) -> tuple[Move, ...]:
    key = _search_key(game)
    if cache is not None and key in cache:
        return cache[key]
    actions = generate_plays(game.board, game.racks[game.turn], game.lexicon)
    actions.append(pass_move())
    result = tuple(actions)
    if cache is not None:
        cache[key] = result
    return result


def _group_by_observation(
    states: tuple[WeightedState, ...], root_player: int
) -> tuple[tuple[WeightedState, ...], ...]:
    groups: dict[tuple, list[WeightedState]] = {}
    for state in states:
        groups.setdefault(root_observation_key(state.game, root_player), []).append(state)
    return tuple(tuple(group) for group in groups.values())


def _expected_terminal(states: tuple[WeightedState, ...], root_player: int) -> Fraction:
    return sum(
        (state.probability * _utility(state.game, root_player) for state in states),
        Fraction(),
    )


def observation_consistent_value(
    states: tuple[WeightedState, ...],
    *,
    root_player: int,
    root_decisions: int = 2,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Best-response spread against GreedyAgent with root information sets."""
    budget = budget or SearchBudget(started=monotonic())
    greedy = GreedyAgent()
    legal_cache: dict = {}
    greedy_cache: dict = {}

    def choose_greedy(game: Game) -> Move:
        key = _search_key(game)
        if key not in greedy_cache:
            greedy_cache[key] = greedy.choose(game.public_view(game.turn))
        return greedy_cache[key]

    def solve_group(group: tuple[WeightedState, ...], remaining: int) -> Fraction:
        if remaining <= 0 or all(item.game.over for item in group):
            return _expected_terminal(group, root_player)
        if len(group) != 1 and any(
            root_observation_key(item.game, root_player)
            != root_observation_key(group[0].game, root_player)
            for item in group[1:]
        ):
            return sum(
                (solve_group(part, remaining) for part in _group_by_observation(group, root_player)),
                Fraction(),
            )

        first = group[0].game
        if first.over:
            return _expected_terminal(group, root_player)
        if first.turn == root_player:
            actions = _legal_actions(first, legal_cache)
            best: Fraction | None = None
            for action in actions:
                budget.visit()
                successors: list[WeightedState] = []
                for item in group:
                    for child, chance_probability in _apply_with_chance(item.game, action):
                        successors.append(
                            WeightedState(child, item.probability * chance_probability)
                        )
                value = sum(
                    (
                        solve_group(part, remaining - 1)
                        for part in _group_by_observation(tuple(successors), root_player)
                    ),
                    Fraction(),
                )
                if best is None or value > best:
                    best = value
            assert best is not None
            return best

        successors = []
        for item in group:
            budget.visit()
            response = choose_greedy(item.game)
            for child, chance_probability in _apply_with_chance(item.game, response):
                successors.append(
                    WeightedState(child, item.probability * chance_probability)
                )
        return sum(
            (solve_group(part, remaining) for part in _group_by_observation(tuple(successors), root_player)),
            Fraction(),
        )

    return solve_group(states, root_decisions)


def clairvoyant_value(
    states: tuple[WeightedState, ...],
    *,
    root_player: int,
    root_decisions: int = 2,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Upper-bound root value when root observes each hidden world exactly."""
    budget = budget or SearchBudget(started=monotonic())
    greedy = GreedyAgent()
    legal_cache: dict = {}
    greedy_cache: dict = {}

    def choose_greedy(game: Game) -> Move:
        key = _search_key(game)
        if key not in greedy_cache:
            greedy_cache[key] = greedy.choose(game.public_view(game.turn))
        return greedy_cache[key]

    def solve(state: Game, remaining: int) -> Fraction:
        if remaining <= 0 or state.over:
            return Fraction(_utility(state, root_player))
        if state.turn == root_player:
            best: Fraction | None = None
            for action in _legal_actions(state, legal_cache):
                budget.visit()
                value = sum(
                    (
                        probability * solve(child, remaining - 1)
                        for child, probability in _apply_with_chance(state, action)
                    ),
                    Fraction(),
                )
                if best is None or value > best:
                    best = value
            assert best is not None
            return best
        budget.visit()
        response = choose_greedy(state)
        return sum(
            (
                probability * solve(child, remaining)
                for child, probability in _apply_with_chance(state, response)
            ),
            Fraction(),
        )

    return sum(
        (item.probability * solve(item.game, root_decisions) for item in states),
        Fraction(),
    )
