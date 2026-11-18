"""Evaluate one frozen public M726 root at exactly 640 native calls."""
from __future__ import annotations

import hashlib
import json
import math
import random
import time
from pathlib import Path

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack
from scrabble_engine.game import PublicView
from scrabble_engine.m726_fill12_support import compare_supports, requested_support, validate_support
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    native_diagnostic_depth2_trial_value, native_list_plays,
    native_rank_search_candidates,
)

ROOT_CAP_SECONDS = 180.0


def identity(root: dict, stream: str, index: int) -> int:
    value = f"M726:{root['source_seed']}:{root['turn_index']}:{stream}:{index}"
    return int.from_bytes(hashlib.sha256(value.encode("ascii")).digest()[:8], "little")


def build_view(root: dict, lexicon):
    forbidden = {"opponent_rack", "hidden_rack", "bag_order", "ordered_bag", "private_state"}
    if forbidden.intersection(root):
        raise ValueError("M726 root contains hidden/private state")
    board_rows = ["".join("." if cell is None else cell for cell in row) for row in root["board"]]
    board, rack = _board(board_rows), _rack("".join(root["rack"]))
    unseen = {str(token): int(count) for token, count in root["unseen"].items() if int(count)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M726 unseen multiset differs from public board and own rack")
    if sum(unseen.values()) != int(root["bag_count"]) + int(root["opponent_rack_size"]):
        raise ValueError("M726 public unseen tile count mismatch")
    view = PublicView(board=board, rack=rack, unseen=unseen,
        opponent_rack_size=int(root["opponent_rack_size"]), bag_count=int(root["bag_count"]),
        scores=tuple(map(int, root["scores"])), player=int(root["player"]), lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=int(root["consecutive_zeros"]))
    py_legal = generate_plays(board, rack, lexicon)
    rust_legal = native_list_plays(board, rack, lexicon)
    control_pool = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")
    # The union generator can return up to 24 items; SearchAgent applies its
    # candidates cap to this ranked result before evaluation.
    control = requested_support(control_pool, 12)
    treatment = native_rank_search_candidates(view, candidates=12, candidate_pool="equity4_score8_fill12")
    key = _placements_key
    support_check = validate_support([key(m) for m in py_legal], [key(m) for m in rust_legal],
                                     [key(m) for m in control], [key(m) for m in treatment])
    if len(py_legal) != int(root["legal_count"]):
        raise ValueError("M726 root legal action count changed on reconstruction")
    return view, control, treatment, support_check


def evaluate_root(root: dict, lexicon) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, control, treatment, support = build_view(root, lexicon)
    tile_pool = [tile for tile, count in sorted(view.unseen.items()) for _ in range(count)]
    discovery, validation = [], []
    for index in range(192):
        wid, eid = identity(root, "discovery-world", index), identity(root, "discovery-eval", index)
        discovery.append((wid, random.Random(wid).sample(tile_pool, view.opponent_rack_size), eid))
    for index in range(128):
        wid, eid = identity(root, "validation-world", index), identity(root, "validation-eval", index)
        validation.append((wid, random.Random(wid).sample(tile_pool, view.opponent_rack_size), eid))
    world_ids = [x[0] for x in discovery + validation]
    evaluator_ids = [x[2] for x in discovery + validation]
    if len(set(world_ids)) != len(world_ids) or len(set(evaluator_ids)) != len(evaluator_ids):
        raise RuntimeError("M726 stream identifiers collide")
    board_before = view.board.fingerprint()
    calls = 0

    def invoke(action, world):
        nonlocal calls
        if time.perf_counter() > deadline:
            raise TimeoutError("M726 root exceeded 180-second cap")
        value = float(native_diagnostic_depth2_trial_value(
            view, action, world[1], seed=world[2], consecutive_zeros=view.consecutive_zeros,
            transition="legal_state", reply_model="max_score"))
        calls += 1
        if not math.isfinite(value):
            raise ValueError("M726 evaluator returned nonfinite value")
        return value

    result = compare_supports(control, treatment, discovery, validation, invoke)
    if calls != 640 or result["calls"] != 640:
        raise RuntimeError(f"M726 expected exactly 640 calls; observed {calls}")
    if view.board.fingerprint() != board_before:
        raise RuntimeError("M726 evaluator mutated public root board")
    encoded = lambda actions: [[list(p) for p in _placements_key(m)] for m in actions]
    overlap = set(_placements_key(m) for m in control) & set(_placements_key(m) for m in treatment)
    result.update({
        "source_seed": int(root["source_seed"]), "turn_index": int(root["turn_index"]),
        "search_seat": int(root["search_seat"]), "opponent_profile": root["opponent_profile"],
        "legal_count": int(root["legal_count"]), "control_actions": encoded(control),
        "treatment_actions": encoded(treatment), "support_checks": support,
        "overlap_count": len(overlap), "overlap_fraction_control": len(overlap) / len(control),
        "discovery_world_ids": [x[0] for x in discovery[:max(max(result['control_counts']), max(result['treatment_counts']))]],
        "validation_world_ids": [x[0] for x in validation],
        "discovery_evaluator_ids": [x[2] for x in discovery[:max(max(result['control_counts']), max(result['treatment_counts']))]],
        "validation_evaluator_ids": [x[2] for x in validation],
        "elapsed_seconds": time.perf_counter() - started, "calls": calls,
        "validation_calls": 256, "total_calls": calls,
        "board_immutable": True,
    })
    return result
