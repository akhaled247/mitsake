"""M742 deterministic legal Scrabble fixture and sampled-tree adapter."""
from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter

from .game import Game
from .lexicon import default_lexicon_path, get_cached_lexicon
from .moves import Move, generate_plays, tie_key
from .m742_subgame import Chance, Decision, Node, Terminal
from .tiles import Tile


FIXTURE_SEED = 7420001
FIXTURE_PLIES = 10
ROOT_CANDIDATES = 2
REPLIES_PER_INFOSET = 2
WORLD_ROTATION = 19


def _token(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token)


def _move_id(move: Move) -> tuple:
    if move.kind != "play":
        return (move.kind, tuple(move.exchange))
    return tuple((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)


def _public_digest(game: Game) -> str:
    view = game.public_view()
    body = {
        "turn": game.turn,
        "board": [[None if cell is None else [cell.letter, bool(cell.is_blank)]
                   for cell in row] for row in game.board.grid],
        "scores": list(game.scores),
        "bag_count": len(game.bag),
        "own_rack": sorted(_token(tile) for tile in view.rack),
        "unseen": sorted(view.unseen.items()),
        "consecutive_zeros": game.consecutive_zeros,
        "history": [(int(e["player"]), str(e["notation"]), int(e["score"]),
                     tuple(map(int, e["scores"]))) for e in game.history],
    }
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def build_public_fixture():
    """Build a deterministic source game and expose only its public root."""
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=FIXTURE_SEED)
    for _ in range(FIXTURE_PLIES):
        if game.over:
            raise RuntimeError("M742 fixed local fixture ended before the registered root")
        legal = generate_plays(game.board, game.racks[game.turn], lexicon)
        if not legal:
            raise RuntimeError("M742 fixed local fixture produced no legal play")
        game.apply(max(legal, key=lambda move: (move.score, tie_key(move))))
    if game.over:
        raise RuntimeError("M742 fixed local fixture is terminal")
    view = game.public_view()
    legal = generate_plays(view.board, view.rack, lexicon)
    if len(legal) < ROOT_CANDIDATES or len(game.racks[1 - game.turn]) == 0:
        raise RuntimeError("M742 fixed local fixture misses root eligibility")
    return game, tuple(legal), {
        "fixture_seed": FIXTURE_SEED,
        "source_plies": len(game.history),
        "board_tile_count": game.board.tile_count(),
        "bag_count": len(game.bag),
        "root_legal_action_count": len(legal),
        "fixture_public_sha256": _public_digest(game),
        "lexicon_sha256": hashlib.sha256(default_lexicon_path().read_bytes()).hexdigest(),
    }


def _worlds_from_public(game: Game) -> tuple[Game, ...]:
    view = game.public_view()
    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    n_opp = view.opponent_rack_size
    if len(unseen) != n_opp + view.bag_count or n_opp < 1 or view.bag_count < 2:
        raise RuntimeError("M742 public unseen inventory is inconsistent")
    first_rack = tuple(unseen[:n_opp])
    first_bag = tuple(unseen[n_opp:])
    second_bag = tuple(reversed(first_bag))
    rotated = unseen[WORLD_ROTATION:] + unseen[:WORLD_ROTATION]
    third_rack = tuple(rotated[:n_opp])
    if third_rack == first_rack:
        for offset in range(1, len(unseen)):
            rotated = unseen[offset:] + unseen[:offset]
            third_rack = tuple(rotated[:n_opp])
            if third_rack != first_rack:
                break
    if third_rack == first_rack:
        raise RuntimeError("M742 fixture cannot make distinct hidden rack worlds")
    third_bag = tuple(rotated[n_opp:])

    worlds = []
    for rack_tokens, bag_tokens in (
        (first_rack, first_bag),
        (first_rack, second_bag),
        (third_rack, third_bag),
    ):
        world = copy.deepcopy(game)
        world.racks[1 - game.turn] = [_tile(t) for t in rack_tokens]
        world.bag = [_tile(t) for t in bag_tokens]
        world.assert_tile_invariant()
        worlds.append(world)
    return tuple(worlds)


def _information_key(game: Game, actor: int) -> tuple:
    events = tuple(
        (int(event["player"]), str(event["notation"]), int(event["score"]),
         tuple(map(int, event["scores"])))
        for event in game.history
    )
    return (
        actor, game.board.fingerprint(), tuple(game.scores),
        tuple(sorted(_token(tile) for tile in game.racks[actor])),
        len(game.bag), game.consecutive_zeros, events,
    )


def build_sampled_scrabble_subgame(game: Game, root_plays: tuple[Move, ...]) -> tuple[Node, dict]:
    """Build a three-world root -> opponent -> score-spread subgame.

    Two worlds share the opponent rack but differ in hidden bag order; the
    third has a different rack and therefore a different opponent infoset.
    Root and reply supports are bounded deterministic score-ranked subsets.
    """
    if len(root_plays) < ROOT_CANDIDATES:
        raise ValueError("frozen fixture has fewer than two root plays")
    roots = tuple(sorted(root_plays, key=lambda m: (-m.score, tie_key(m)))[:ROOT_CANDIDATES])
    worlds = _worlds_from_public(game)
    root_key = _information_key(game, game.turn)
    outcome_nodes: list[tuple[float, Node]] = []
    grouped_reply_keys: set[tuple] = set()
    action_edges = 0
    support_sizes: list[int] = []
    for world in worlds:
        root_edges = []
        for root_move in roots:
            state = copy.deepcopy(world)
            state.apply(root_move)
            state.assert_tile_invariant()
            opponent = state.turn
            view = state.public_view(opponent)
            replies = generate_plays(view.board, view.rack, view.lexicon)
            if not replies:
                replies = [Move(kind="pass")]
            replies = sorted(replies, key=lambda m: (-m.score, tie_key(m)))[:REPLIES_PER_INFOSET]
            info_key = _information_key(state, opponent)
            grouped_reply_keys.add(info_key)
            reply_edges = []
            for reply in replies:
                child = copy.deepcopy(state)
                child.apply(reply)
                child.assert_tile_invariant()
                spread = float(child.scores[game.turn] - child.scores[opponent])
                reply_edges.append((_move_id(reply), Terminal(spread)))
            support_sizes.append(len(reply_edges))
            action_edges += len(reply_edges)
            root_edges.append((_move_id(root_move), Decision(opponent, info_key, tuple(reply_edges))))
        outcome_nodes.append((1.0 / len(worlds), Decision(game.turn, root_key, tuple(root_edges))))
    tree = Chance(tuple(outcome_nodes))
    return tree, {
        "world_count": len(worlds),
        "root_candidate_count": len(roots),
        "information_set_count": 1 + len(grouped_reply_keys),
        "reply_information_set_count": len(grouped_reply_keys),
        "decision_edge_count": len(worlds) * len(roots) + action_edges,
        "reply_support_sizes": support_sizes,
        "worlds_0_1_same_opponent_rack": True,
        "world_2_opponent_rack_distinct": True,
        "root_action_support_identical": True,
    }

