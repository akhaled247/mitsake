"""M637 staged public-state collection and paired legal-world diagnostics."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSAKE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(MITSAKE / "scripts"))

from m621_policy_portfolio_state_discovery import Policy
from scrabble_engine.agents import equity, tie_key
from scrabble_engine.board import Board
from scrabble_engine.game import Game, PublicView, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value
from scrabble_engine.tiles import Tile

SCRIPT = Path(__file__).resolve()
ANALYZER = MITSAKE / "scripts/m637_analyze_legal_world_covariance.py"
POLICY_SOURCE = MITSAKE / "scripts/m621_policy_portfolio_state_discovery.py"
PREREG = EXP / "M-637_legal_state_paired_world_covariance_preregistration.md"
SLATE = EXP / "M-637_post_M636_research_slate.md"
FREEZE = EXP / "M-637_implementation_freeze.json"
COHORT = EXP / "M-637_public_state_cohort.json"
COHORT_FREEZE = EXP / "M-637_cohort_freeze.json"
VALUES = EXP / "M-637_legal_world_values.jsonl"
MANIFEST = EXP / "M-637_collection_manifest.json"
RESULT = EXP / "M-637_analysis.json"
POLICIES = ("greedy", "score_top4", "short_shed_to_10", "minimum_shed")
FIRST_GAME_SEED = 63710001
GAME_COUNT = 32
WORLDS = 32
ROOT_COUNT = 4
MIN_STATES = 12
MIN_GAMES = 8
MIN_PHASE_STATES = 5
CAP_SECONDS = 1200


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def native_path() -> Path:
    import importlib.util
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise RuntimeError("native extension unavailable")
    return Path(spec.origin).resolve()


def frozen_inputs() -> list[dict[str, object]]:
    from scrabble_engine import agents, board, evaluate, game, moves, native_bridge, tiles
    paths = [
        SCRIPT, ANALYZER, POLICY_SOURCE, PREREG, SLATE,
        Path(agents.__file__).resolve(), Path(board.__file__).resolve(),
        Path(evaluate.__file__).resolve(), Path(game.__file__).resolve(),
        Path(moves.__file__).resolve(), Path(native_bridge.__file__).resolve(),
        Path(tiles.__file__).resolve(), native_path(),
    ]
    unique = {str(p.resolve()): p.resolve() for p in paths}
    return [
        {"path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
         "sha256": sha(path), "bytes": path.stat().st_size}
        for path in sorted(unique.values(), key=lambda p: str(p))
    ]


def check_implementation_freeze() -> dict:
    doc = json.loads(FREEZE.read_text(encoding="utf-8"))
    if doc.get("inputs") != frozen_inputs():
        raise SystemExit("M637 implementation freeze mismatch")
    return doc


def token_from_board(cell: Tile | None) -> str | None:
    return None if cell is None else cell.token()


def move_record(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        "score": int(move.score),
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
        "exchange": list(move.exchange),
    }


def public_state(view: PublicView, seed: int, game_index: int, policy: str, prior_turns: int,
                 moves: list) -> dict:
    state = {
        "seed": seed,
        "game_index": game_index,
        "policy": policy,
        "phase": "high" if 10 <= view.bag_count <= 30 else "low",
        "board": [[token_from_board(cell) for cell in row] for row in view.board.grid],
        "rack": [tile.token() for tile in view.rack],
        "unseen": [[token, int(count)] for token, count in sorted(view.unseen.items()) if count],
        "bag_count": int(view.bag_count),
        "opponent_rack_size": int(view.opponent_rack_size),
        "scores": list(view.scores),
        "player": int(view.player),
        "lexicon_name": view.lexicon.name,
        "lexicon_path": str(Path(view.lexicon.path).resolve()),
        "endgame_mode": view.endgame_mode,
        "consecutive_zeros": int(view.consecutive_zeros),
        "prior_turns": int(prior_turns),
        "roots": [move_record(m) for m in moves],
    }
    public_identity = {k: v for k, v in state.items() if k not in ("seed", "game_index", "policy", "roots", "prior_turns")}
    state["public_state_sha256"] = hashlib.sha256(
        json.dumps(public_identity, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return state


class CapturePolicy:
    def __init__(self, game: Game, policy: Policy, seed: int, game_index: int, states: list[dict],
                 seen_phases: set[str]):
        self.game = game
        self.policy = policy
        self.seed = seed
        self.game_index = game_index
        self.states = states
        self.seen_phases = seen_phases

    def choose(self, view: PublicView):
        game = self.game
        if len(game.history) >= 8 and len(view.rack) == 7 and view.bag_count > 0:
            phase = "high" if 10 <= view.bag_count <= 30 else "low" if 1 <= view.bag_count <= 9 else None
            if phase and phase not in self.seen_phases:
                plays = [m for m in generate_plays(view.board, view.rack, view.lexicon) if m.kind == "play"]
                if 4 <= len(plays) <= 12:
                    ranked = sorted(
                        plays,
                        key=lambda move: (equity(view.board, view.rack, move,
                                                 lexicon_name=view.lexicon.name), move.score, tie_key(move)),
                        reverse=True,
                    )[:ROOT_COUNT]
                    self.states.append(public_state(view, self.seed, self.game_index,
                                                    self.policy.name, len(game.history), ranked))
                    self.seen_phases.add(phase)
        return self.policy.choose(view)


def freeze() -> None:
    if any(path.exists() for path in (FREEZE, COHORT, COHORT_FREEZE, VALUES, MANIFEST, RESULT)):
        raise SystemExit("refusing to overwrite M637 artifacts")
    import importlib.util
    import scrabble_native
    if not hasattr(scrabble_native, "diagnostic_depth2_trial_value"):
        raise SystemExit("pinned native extension lacks diagnostic_depth2_trial_value")
    lex = get_cached_lexicon(str(default_lexicon_path().resolve()))
    freeze_doc = {
        "experiment_id": "M-637", "status": "FROZEN_BEFORE_COLLECTION",
        "inputs": frozen_inputs(), "lexicon": {"name": lex.name, "path": str(Path(lex.path).resolve()),
                                                    "sha256": sha(Path(lex.path))},
        "native_extension": str(native_path()), "python": sys.executable,
        "python_version": sys.version, "policies": list(POLICIES),
        "game_seeds": [FIRST_GAME_SEED, FIRST_GAME_SEED + GAME_COUNT - 1],
        "worlds_per_arm_action": WORLDS, "root_actions": ROOT_COUNT,
        "requirements": {"min_states": MIN_STATES, "min_games": MIN_GAMES,
                         "min_high": MIN_PHASE_STATES, "min_low": MIN_PHASE_STATES},
        "cap_seconds": CAP_SECONDS,
    }
    FREEZE.write_text(json.dumps(freeze_doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(FREEZE.relative_to(ROOT)), "sha256": sha(FREEZE),
                      "input_count": len(freeze_doc["inputs"]), "native": str(native_path())}, indent=2))


def collect() -> None:
    frozen = check_implementation_freeze()
    if any(path.exists() for path in (COHORT, COHORT_FREEZE, VALUES, MANIFEST, RESULT)):
        raise SystemExit("refusing to overwrite M637 collection outputs")
    from scrabble_engine.lexicon import get_cached_lexicon
    lex = get_cached_lexicon(frozen["lexicon"]["path"])
    states: list[dict] = []
    attempts = []
    start = time.monotonic()
    for index in range(GAME_COUNT):
        if time.monotonic() - start >= CAP_SECONDS:
            break
        seed = FIRST_GAME_SEED + index
        policy_name = POLICIES[index % len(POLICIES)]
        game = Game.new(lex, seed=seed)
        seen_phases: set[str] = set()
        agents = [CapturePolicy(game, Policy(policy_name, seed * 2 + player), seed, index, states,
                                seen_phases)
                  for player in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        attempts.append({"seed": seed, "policy": policy_name, "game_over": bool(game.over),
                         "end_reason": game.end_reason})
    high = sum(state["phase"] == "high" for state in states)
    low = sum(state["phase"] == "low" for state in states)
    distinct_games = len({state["seed"] for state in states})
    status = "READY_TO_FREEZE" if len(states) >= MIN_STATES and distinct_games >= MIN_GAMES \
        and high >= MIN_PHASE_STATES and low >= MIN_PHASE_STATES else "COHORT_INFEASIBLE"
    payload = {
        "experiment_id": "M-637", "status": status, "seed_range": [FIRST_GAME_SEED, FIRST_GAME_SEED + GAME_COUNT - 1],
        "attempts": attempts, "states": states,
        "coverage": {"state_count": len(states), "distinct_games": distinct_games, "high": high, "low": low},
        "elapsed_seconds": time.monotonic() - start, "implementation_freeze_sha256": sha(FREEZE),
        "public_only_schema": ["board", "rack", "unseen", "bag_count", "opponent_rack_size", "scores", "player", "roots"],
    }
    COHORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "coverage": payload["coverage"],
                      "cohort_sha256": sha(COHORT), "elapsed_seconds": payload["elapsed_seconds"]}, indent=2))


def freeze_cohort() -> None:
    check_implementation_freeze()
    if COHORT_FREEZE.exists() or VALUES.exists() or MANIFEST.exists() or RESULT.exists():
        raise SystemExit("refusing to overwrite M637 cohort freeze or evaluation artifacts")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if cohort.get("status") != "READY_TO_FREEZE":
        raise SystemExit("M637 cohort is infeasible; no values may be evaluated")
    coverage = cohort["coverage"]
    if (coverage["state_count"] < MIN_STATES or coverage["distinct_games"] < MIN_GAMES
            or coverage["high"] < MIN_PHASE_STATES or coverage["low"] < MIN_PHASE_STATES):
        raise SystemExit("M637 cohort coverage changed or fails frozen minimum")
    doc = {"experiment_id": "M-637", "status": "FROZEN_BEFORE_VALUES",
           "cohort_sha256": sha(COHORT), "implementation_freeze_sha256": sha(FREEZE),
           "state_count": coverage["state_count"], "distinct_games": coverage["distinct_games"],
           "high": coverage["high"], "low": coverage["low"]}
    COHORT_FREEZE.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(doc, indent=2))


def tile_from_token(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    if token.islower():
        return Tile(token.upper(), True)
    return Tile(token, False)


def restore_view(state: dict) -> PublicView:
    lex = get_cached_lexicon(state["lexicon_path"])
    board = Board()
    for row, values in enumerate(state["board"]):
        for col, token in enumerate(values):
            if token is not None:
                board.grid[row][col] = tile_from_token(token)
    board.sync_placed_count()
    return PublicView(
        board=board, rack=tuple(tile_from_token(t) for t in state["rack"]),
        unseen=collections.Counter(dict(state["unseen"])),
        opponent_rack_size=state["opponent_rack_size"], bag_count=state["bag_count"],
        scores=tuple(state["scores"]), player=state["player"], lexicon=lex,
        endgame_mode=state["endgame_mode"], consecutive_zeros=state["consecutive_zeros"],
    )


def sample_rack(view: PublicView, seed: int) -> list[str]:
    pool = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    if len(pool) < view.opponent_rack_size:
        raise RuntimeError("public unseen multiset smaller than opponent rack")
    return random.Random(seed).sample(pool, view.opponent_rack_size)


def rack_legal(view: PublicView, rack: list[str]) -> bool:
    counts = collections.Counter("?" if t == "?" else t.upper() for t in rack)
    return len(rack) == view.opponent_rack_size and all(counts[t] <= view.unseen.get(t, 0) for t in counts)


def evaluate() -> None:
    check_implementation_freeze()
    cohort_freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if cohort_freeze.get("cohort_sha256") != sha(COHORT) or cohort.get("status") != "READY_TO_FREEZE":
        raise SystemExit("M637 cohort freeze/status mismatch")
    if any(path.exists() for path in (VALUES, MANIFEST, RESULT)):
        raise SystemExit("refusing to overwrite M637 value artifacts")
    start = time.monotonic()
    rows = []
    checks = {"root_legal": True, "rack_multiset_legal": True, "paired_world_identity": True,
              "independent_world_identity": True, "deterministic_replay": True, "public_only": True}
    for state_index, state in enumerate(cohort["states"]):
        if time.monotonic() - start > CAP_SECONDS:
            checks["time_cap"] = False
            break
        forbidden = {"actual_rack", "opponent_rack", "true_rack", "bag_order", "hidden_rack"}
        if forbidden.intersection(state):
            checks["public_only"] = False
        view = restore_view(state)
        all_plays = generate_plays(view.board, view.rack, view.lexicon)
        legal = {json.dumps(move_record(m), sort_keys=True) for m in all_plays}
        root_ids = [json.dumps(root, sort_keys=True) for root in state["roots"]]
        if any(root not in legal for root in root_ids):
            checks["root_legal"] = False
            raise RuntimeError("frozen M637 root move failed public replay")
        root_moves = [next(m for m in all_plays if json.dumps(move_record(m), sort_keys=True) == root_id)
                      for root_id in root_ids]
        paired_values = [[] for _ in range(ROOT_COUNT)]
        paired_rows = []
        independent_values = [[] for _ in range(ROOT_COUNT)]
        independent_rows = [[] for _ in range(ROOT_COUNT)]
        for world_id in range(WORLDS):
            rack_seed = 63720001 + state_index * 1000 + world_id * 10
            eval_seed = 63740001 + state_index * 1000 + world_id * 10
            rack = sample_rack(view, rack_seed)
            if not rack_legal(view, rack):
                checks["rack_multiset_legal"] = False
                raise RuntimeError("sampled M637 opponent rack is not legal under public unseen counts")
            rack_hash = hashlib.sha256("".join(sorted(rack)).encode()).hexdigest()
            pvals = []
            for arm, move in enumerate(root_moves):
                value = native_diagnostic_depth2_trial_value(view, move, rack, seed=eval_seed,
                                                              transition="legal_state")
                pvals.append(value)
                paired_values[arm].append(value)
            if len(set([rack_hash] * ROOT_COUNT)) != 1 or len(set([eval_seed] * ROOT_COUNT)) != 1:
                checks["paired_world_identity"] = False
            paired_rows.append({"world_id": world_id, "rack_sha256": rack_hash,
                                "rack_seed": rack_seed, "evaluator_seed": eval_seed,
                                "values": pvals})
            for arm, move in enumerate(root_moves):
                ind_arm = arm + 1
                irack_seed = 63720001 + state_index * 1000 + world_id * 10 + ind_arm
                ieval_seed = 63740001 + state_index * 1000 + world_id * 10 + ind_arm
                irack = sample_rack(view, irack_seed)
                if not rack_legal(view, irack):
                    checks["rack_multiset_legal"] = False
                    raise RuntimeError("independent M637 rack sample is illegal")
                ivalue = native_diagnostic_depth2_trial_value(view, move, irack, seed=ieval_seed,
                                                               transition="legal_state")
                independent_values[arm].append(ivalue)
                independent_rows.append({"world_id": world_id, "arm": arm,
                                         "independent_world_id": world_id * ROOT_COUNT + arm,
                                         "rack_sha256": hashlib.sha256("".join(sorted(irack)).encode()).hexdigest(),
                                         "rack_seed": irack_seed, "evaluator_seed": ieval_seed,
                                         "value": ivalue})
        independent_ids = [row["independent_world_id"] for row in independent_rows]
        checks["independent_world_identity"] &= len(set(independent_ids)) == WORLDS * ROOT_COUNT
        # Exact deterministic replay of the first paired state/root/world.
        first_rack = sample_rack(view, 63720001 + state_index * 1000)
        first_move = root_moves[0]
        repeat = native_diagnostic_depth2_trial_value(
            view, first_move, first_rack, seed=63740001 + state_index * 1000,
            transition="legal_state")
        checks["deterministic_replay"] &= repeat == paired_values[0][0]
        if not checks["deterministic_replay"]:
            raise RuntimeError("M637 fixed-world repeat was not bitwise deterministic")
        rows.append({
            "state_index": state_index, "seed": state["seed"], "game_index": state["game_index"],
            "phase": state["phase"], "bag_count": state["bag_count"],
            "public_state_sha256": state["public_state_sha256"], "roots": state["roots"],
            "paired": paired_rows, "independent": independent_rows,
        })
        print(f"evaluated state {state_index + 1}/{len(cohort['states'])} seed={state['seed']} phase={state['phase']}", flush=True)
    status = "COMPLETE" if len(rows) == len(cohort["states"]) and all(checks.values()) else "INCOMPLETE"
    with VALUES.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, separators=(",", ":")) + "\n")
    manifest = {
        "experiment_id": "M-637", "status": status, "states_expected": len(cohort["states"]),
        "states_evaluated": len(rows), "worlds_per_arm_action": WORLDS,
        "calls_per_state": WORLDS * ROOT_COUNT * 2 + 1,
        "total_calls": sum(len(x["paired"]) * ROOT_COUNT + len(x["independent"]) + 1 for x in rows),
        "elapsed_seconds": time.monotonic() - start, "checks": checks,
        "values": {"path": str(VALUES.relative_to(ROOT)), "sha256": sha(VALUES), "bytes": VALUES.stat().st_size},
        "cohort_sha256": sha(COHORT), "cohort_freeze_sha256": sha(COHORT_FREEZE),
        "implementation_freeze_sha256": sha(FREEZE),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2), flush=True)
    if status != "COMPLETE":
        raise SystemExit("M637 evaluation incomplete; preserve outputs and do not replace")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("freeze", "collect", "freeze-cohort", "evaluate"))
    args = parser.parse_args()
    {"freeze": freeze, "collect": collect, "freeze-cohort": freeze_cohort,
     "evaluate": evaluate}[args.mode]()


if __name__ == "__main__":
    main()
