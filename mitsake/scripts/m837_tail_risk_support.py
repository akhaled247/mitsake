"""M837 fresh-root tail-risk candidate-support diagnostic."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
sys.path.insert(0, str(MITSake))
sys.path.insert(0, str(MITSake / "scripts"))

from scrabble_engine.agents import RandomAgent, _rank_search_candidates  # noqa: E402
from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.game import Game, PublicView, play_match  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_diagnostic_depth2_trial_values,
    native_rank_search_candidates,
)
from scrabble_engine.tiles import DISTRIBUTION, Tile  # noqa: E402
from scripts.m735_discovery import move_identity  # noqa: E402


EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POSITIONS = EXP / "M-837_attempt02_positions.json"
RESULTS = EXP / "M-837_attempt02_results.json"
PROGRESS = EXP / "M-837_attempt02_progress.jsonl"
FREEZE = EXP / "M-837_source_freeze.json"
SEEDS = range(8370201, 8370301)
ROOTS_N = 6
CAPTURE_DEADLINE = 300.0
TOTAL_DEADLINE = 900.0
ROOT_DEADLINE = 150.0
LEXICON_PATH = default_lexicon_path()


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def lower_tail_mean(values: list[float]) -> float:
    """Mean of the worst two observations, the frozen empirical 0.125 CVaR."""
    if len(values) != 16 or any(not (float(value) == float(value) and abs(float(value)) != float("inf"))
                                for value in values):
        raise ValueError("M837 lower-tail estimate requires 16 finite values")
    return sum(sorted(map(float, values))[:2]) / 2.0


def support_indices(tail_values: list[float]) -> tuple[list[int], list[int]]:
    if len(tail_values) != 24:
        raise ValueError("M837 requires exactly 24 tail estimates")
    control = list(range(16))
    treatment = list(range(12)) + sorted(range(12, 24),
                                        key=lambda i: (-tail_values[i], i))[:4]
    if len(set(treatment)) != 16:
        raise AssertionError("M837 treatment support is not width 16")
    return control, treatment


def verify_freeze() -> dict:
    if not FREEZE.is_file():
        raise FileNotFoundError("M837 source freeze is required before any stage")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_CAPTURE":
        raise RuntimeError("M837 source freeze status is invalid")
    for item in frozen["files"]:
        path = ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M837 frozen file changed: {item['path']}")
    return frozen


def _preflight() -> dict:
    from scrabble_engine.m692_public_data import serialize_view

    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    rack_tokens = ("A", "E", "I", "R", "S", "T", "?")
    unseen = Counter(DISTRIBUTION)
    unseen.subtract(Counter(rack_tokens))
    unseen += Counter()
    view = PublicView(Board(), tuple(Tile("?", True) if t == "?" else Tile(t)
                                     for t in rack_tokens), unseen,
                      7, 86, (0, 0), 0, lexicon, "wespa_double", 0)
    moves = generate_plays(view.board, view.rack, lexicon)
    py = _rank_search_candidates(moves, view, candidates=24,
                                 candidate_pool="equity_score_union")[:24]
    native = native_rank_search_candidates(view, candidates=24,
                                           candidate_pool="equity_score_union")[:24]
    if [move_identity(m) for m in py] != [move_identity(m) for m in native]:
        raise AssertionError("seed-free native/Python P24 order mismatch")
    if len(py) != 24 or len({move_identity(m) for m in py}) != 24:
        raise AssertionError(("fixture lacks 24 unique candidates", len(py)))
    if any(move_identity(m) not in {move_identity(x) for x in moves} for m in py):
        raise AssertionError("candidate is not a legal generated play")
    before = serialize_view(view)
    after = serialize_view(view)
    if before != after:
        raise AssertionError("seed-free fixture mutated")
    return {"status": "PASS", "rack": list(rack_tokens), "legal_move_count": len(moves),
            "candidate_count": len(py), "native_python_order_parity": True,
            "public_view_unchanged": True, "value_calls": 0}


class RootCapture:
    def __init__(self, game, delegate, seed, found):
        self.game, self.delegate, self.seed, self.found = game, delegate, seed, found

    def choose(self, view):
        if not self.found:
            legal = generate_plays(view.board, view.rack, view.lexicon)
            keys = [move_identity(m) for m in legal]
            if (len(view.rack) == 7 and view.opponent_rack_size > 0 and
                    1 <= view.bag_count <= 20 and 24 <= len(set(keys)) <= 99):
                player = int(view.player)
                sizes = [0, 0]
                sizes[player] = len(view.rack)
                sizes[1-player] = int(view.opponent_rack_size)
                self.found.append({
                    "seed": self.seed, "turn_index": len(self.game.history),
                    "player": player, "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if c is None else c.token()
                                             for c in row) for row in view.board.grid],
                    "acting_rack_before": sorted(t.token() for t in view.rack),
                    "rack_sizes_before": sizes, "bag_count_before": int(view.bag_count),
                    "legal_move_count": len(set(keys)),
                })
                self.game.assert_tile_invariant()
        return self.delegate.choose(view)


def _capture() -> dict:
    from scrabble_engine.tiles import Tile
    from scrabble_engine.board import Board
    from scrabble_engine.game import PublicView
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_rank_search_candidates
    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.m692_public_data import serialize_view
    import hashlib as _hashlib

    verify_freeze()

    if POSITIONS.exists() or RESULTS.exists() or PROGRESS.exists():
        raise FileExistsError("M837 output exists; refusing a second cohort or evaluation")
    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    started = time.monotonic()
    roots, attempted = [], []
    for seed in SEEDS:
        if time.monotonic() - started > CAPTURE_DEADLINE:
            raise TimeoutError("M837 capture cap reached; retire the full seed frame")
        found, game = [], Game.new(lexicon, seed=seed)
        agents = [RootCapture(game, RandomAgent(seed=seed * 2 + seat, mode="plays"), seed, found)
                  for seat in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over:
            raise RuntimeError(f"M837 source game did not terminate: {seed}")
        game.assert_tile_invariant()
        attempted.append({"seed": seed, "terminal": True, "plies": len(game.history),
                          "eligible": bool(found)})
        if found:
            roots.append(found[0])
        if len(roots) == ROOTS_N:
            break
    if len(roots) != ROOTS_N:
        raise RuntimeError(f"M837 root quota failed: {len(roots)}/{ROOTS_N}; retire frame")

    frozen_roots = []
    for root in roots:
        board = Board()
        for r, row in enumerate(root["board_before"]):
            for c, char in enumerate(row):
                if char != ".":
                    board.place(r, c, Tile(char.upper(), char.islower()))
        rack = tuple(Tile("?", True) if x == "?" else Tile(x) for x in root["acting_rack_before"])
        player = root["player"]
        lex = lexicon
        unseen = Counter(DISTRIBUTION)
        unseen.subtract(Counter("?" if cell.is_blank else cell.letter
                                for row in board.grid for cell in row if cell is not None))
        unseen.subtract(Counter("?" if tile.is_blank else tile.letter for tile in rack))
        unseen += Counter()
        opponent_size = root["rack_sizes_before"][1-player]
        view = PublicView(board, rack, unseen, opponent_size, root["bag_count_before"],
                          tuple(root["scores_before"]), player, lex, "wespa_double",
                          root["consecutive_zeros_before"])
        legal = generate_plays(board, rack, lex)
        py_pool = _rank_search_candidates(legal, view, candidates=24,
                                          candidate_pool="equity_score_union")[:24]
        native_pool = native_rank_search_candidates(view, candidates=24,
                                                   candidate_pool="equity_score_union")[:24]
        if [move_identity(x) for x in py_pool] != [move_identity(x) for x in native_pool]:
            raise AssertionError("fresh-root P24 parity failure")
        if len(py_pool) != 24 or len({move_identity(x) for x in py_pool}) != 24:
            raise AssertionError("fresh root failed unique P24 support")
        world_sets = {}
        unseen_tiles = [t for t, n in sorted(unseen.items()) for _ in range(n)]
        for role, count in (("risk", 16), ("select", 32), ("holdout", 96)):
            role_seed = int.from_bytes(_hashlib.sha256(
                f"M837:{root['seed']}:{root['turn_index']}:{role}".encode("ascii")).digest()[:8], "little")
            rng = random.Random(role_seed)
            world_sets[role] = []
            for i in range(count):
                eval_seed = int.from_bytes(_hashlib.sha256(
                    f"M837:eval:{role_seed}:{i}".encode("ascii")).digest()[:8], "little")
                world_sets[role].append({"rack": rng.sample(unseen_tiles, opponent_size),
                                         "evaluator_seed": eval_seed})
        root["unseen"] = dict(sorted(unseen.items()))
        root["opponent_rack_size"] = opponent_size
        root["p24"] = [move_identity(x) for x in py_pool]
        root["worlds"] = world_sets
        root["world_hashes"] = {role: canonical(worlds) for role, worlds in world_sets.items()}
        root["view_sha256"] = canonical(serialize_view(view))
        frozen_roots.append(root)
    payload = {"experiment_id": "M-837", "status": "POSITIONS_AND_WORLDS_FROZEN",
               "seed_frame": [SEEDS.start, SEEDS.stop - 1], "attempted": attempted,
               "roots": frozen_roots, "elapsed_seconds": time.monotonic() - started}
    payload["cohort_sha256"] = canonical(payload)
    POSITIONS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "roots": len(frozen_roots),
                      "attempted": len(attempted), "cohort_sha256": payload["cohort_sha256"],
                      "elapsed_seconds": payload["elapsed_seconds"]}, indent=2))


def _view_from_root(root, lexicon):
    from scrabble_engine.m692_public_data import serialize_view
    board = Board()
    for r, row in enumerate(root["board_before"]):
        for c, char in enumerate(row):
            if char != ".":
                board.place(r, c, Tile(char.upper(), char.islower()))
    rack = tuple(Tile("?", True) if x == "?" else Tile(x) for x in root["acting_rack_before"])
    view = PublicView(board, rack, Counter(root["unseen"]), root["opponent_rack_size"],
                      root["bag_count_before"], tuple(root["scores_before"]), root["player"],
                      lexicon, "wespa_double", root["consecutive_zeros_before"])
    if canonical(serialize_view(view)) != root["view_sha256"]:
        raise AssertionError("frozen public view hash mismatch")
    return view


def _evaluate() -> dict:
    verify_freeze()
    if RESULTS.exists() or PROGRESS.exists() or not POSITIONS.is_file():
        raise FileExistsError("missing frozen positions or existing results")
    cohort = json.loads(POSITIONS.read_text(encoding="utf-8"))
    body = dict(cohort)
    cohort_hash = body.pop("cohort_sha256")
    if canonical(body) != cohort_hash or cohort.get("status") != "POSITIONS_AND_WORLDS_FROZEN":
        raise RuntimeError("M837 position/world freeze invalid")
    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    started = time.monotonic()
    outcomes = []
    for index, root in enumerate(cohort["roots"], 1):
        root_started = time.monotonic()
        if root_started - started > TOTAL_DEADLINE:
            raise TimeoutError("M837 aggregate cap reached; no partial aggregate")
        view = _view_from_root(root, lexicon)
        from scrabble_engine.m692_public_data import serialize_view
        public_view_before = canonical(serialize_view(view))
        moves_all = generate_plays(view.board, view.rack, view.lexicon)
        ranked = _rank_search_candidates(moves_all, view, candidates=24,
                                         candidate_pool="equity_score_union")[:24]
        identities = [move_identity(m) for m in ranked]
        if canonical(identities) != canonical(root["p24"]) or len(set(identities)) != 24:
            raise RuntimeError("M837 Python P24 identity drift")
        native = native_rank_search_candidates(view, candidates=24,
                                               candidate_pool="equity_score_union")[:24]
        if [move_identity(m) for m in native] != identities:
            raise RuntimeError("M837 native/Python P24 drift")
        before_hash = root["view_sha256"]
        risk_matrix = native_diagnostic_depth2_trial_values(view, ranked, root["worlds"]["risk"])
        if len(risk_matrix) != 24 or any(len(row) != 16 for row in risk_matrix):
            raise RuntimeError("M837 risk matrix shape mismatch")
        tails = [lower_tail_mean(list(map(float, row))) for row in risk_matrix]
        control_indices, treatment_indices = support_indices(tails)
        outside = treatment_indices[12:]
        selected_union = sorted(set(control_indices + treatment_indices))
        select_moves = [ranked[i] for i in selected_union]
        select_matrix = native_diagnostic_depth2_trial_values(
            view, select_moves, root["worlds"]["select"])
        select_means = {i: sum(map(float, values)) / 32.0
                        for i, values in zip(selected_union, select_matrix)}
        control_selected = max(control_indices, key=lambda i: (select_means[i], -i))
        treatment_selected = max(treatment_indices, key=lambda i: (select_means[i], -i))
        holdout_matrix = native_diagnostic_depth2_trial_values(
            view, ranked, root["worlds"]["holdout"])
        holdout_means = [sum(map(float, values)) / 96.0 for values in holdout_matrix]
        best24 = max(holdout_means)
        row = {
            "seed": root["seed"], "turn_index": root["turn_index"],
            "legal_move_count": root["legal_move_count"],
            "control_support_indices": control_indices,
            "treatment_support_indices": treatment_indices,
            "treatment_added_indices": outside,
            "treatment_added_tail_values": [tails[i] for i in outside],
            "support_overlap": len(set(control_indices) & set(treatment_indices)),
            "control_selected_index": control_selected,
            "treatment_selected_index": treatment_selected,
            "control_holdout_value": holdout_means[control_selected],
            "treatment_holdout_value": holdout_means[treatment_selected],
            "paired_holdout_delta": holdout_means[treatment_selected] - holdout_means[control_selected],
            "control_holdout_regret_vs_p24": best24 - holdout_means[control_selected],
            "treatment_holdout_regret_vs_p24": best24 - holdout_means[treatment_selected],
            "risk_world_hash": root["world_hashes"]["risk"],
            "selection_world_hash": root["world_hashes"]["select"],
            "holdout_world_hash": root["world_hashes"]["holdout"],
            "runtime_seconds": time.monotonic() - root_started,
            "finite_values": all(value == value and abs(value) != float("inf")
                                  for matrix in (risk_matrix, select_matrix, holdout_matrix)
                                  for values in matrix for value in values),
            "public_view_unchanged": canonical(serialize_view(view)) == public_view_before == before_hash,
        }
        if row["runtime_seconds"] > ROOT_DEADLINE:
            raise TimeoutError("M837 root cap reached; retire complete cohort")
        outcomes.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(
                {"root_index": index, "seed": root["seed"], "status": "COMPLETE",
                 "runtime_seconds": row["runtime_seconds"]}, separators=(",", ":")) + "\n")
    if len(outcomes) != ROOTS_N or time.monotonic() - started > TOTAL_DEADLINE:
        raise RuntimeError("M837 complete cohort/resource gate failed")
    deltas = [row["paired_holdout_delta"] for row in outcomes]
    regret_gains = [row["control_holdout_regret_vs_p24"] - row["treatment_holdout_regret_vs_p24"]
                    for row in outcomes]
    mean_delta = sum(deltas) / len(deltas)
    summary = {
        "mean_paired_holdout_value_delta": mean_delta,
        "treatment_wins": sum(value > 0 for value in deltas),
        "mean_regret_reduction_vs_p24": sum(regret_gains) / len(regret_gains),
        "roots_with_positive_regret_reduction": sum(value > 0 for value in regret_gains),
        "advancement_gate": mean_delta >= 1.0 and sum(value > 0 for value in deltas) >= 4,
    }
    payload = {"experiment_id": "M-837", "status": "COMPLETED_LOCAL_DIAGNOSTIC",
               "cohort_sha256": cohort_hash, "root_count": len(outcomes),
               "summary": summary, "roots": outcomes,
               "elapsed_seconds": time.monotonic() - started,
               "interpretation": "Local depth-two root-support diagnostic only; no Macondo or general-strength inference."}
    RESULTS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "summary": summary,
                      "elapsed_seconds": payload["elapsed_seconds"]}, indent=2))
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()
    verify_freeze()
    if args.preflight:
        print(json.dumps(_preflight(), indent=2))
    elif args.capture:
        _capture()
    elif args.evaluate:
        _evaluate()
    else:
        parser.error("select exactly one of --preflight, --capture, or --evaluate")


if __name__ == "__main__":
    main()
