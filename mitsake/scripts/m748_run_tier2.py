"""One-shot M748 real-Scrabble pilot/deep rank-transfer diagnostic."""
from __future__ import annotations

import ctypes
import hashlib
import json
import random
import time
from collections import Counter
from ctypes import wintypes
from pathlib import Path

import numpy as np

from scrabble_engine.agents import diagnostic_shared_trial_racks
from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m747_rank_coverage import conditional_rank_coverage, scalar_top_k
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.native_bridge import (
    native_diagnostic_depth2_trial_value,
    native_diagnostic_depth2_trial_values,
    native_list_plays,
    native_max_play_score_batch,
)
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.tiles import Tile


EXPERIMENTS = AI_VAULT_ROOT / "experiments"
OUT = EXPERIMENTS / "M-748_tier2_results.json"
SEED = 7480001
CAP_SECONDS = 180.0
CAP_BYTES = 2 * 1024**3


class ProcessMemoryCounters(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def peak_working_set() -> int:
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(ProcessMemoryCounters), wintypes.DWORD
    ]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    counters = ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    if not psapi.GetProcessMemoryInfo(
        kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    return int(counters.PeakWorkingSetSize)


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def move_id(move: Move) -> str:
    return digest(move.placement_key())


def rack_id(rack: list[Tile]) -> str:
    return digest(sorted(tile.token() for tile in rack))


def rack_is_consistent(rack: list[Tile], unseen: Counter) -> bool:
    sampled = Counter(tile.token() for tile in rack)
    return all(count <= unseen.get(token, 0) for token, count in sampled.items())


def cheap_pilot_matrix(view, candidates: list[Move], racks: list[list[Tile]]) -> np.ndarray:
    """One-reply value for every candidate and each paired hidden-rack world."""
    matrix = np.empty((len(candidates), len(racks)), dtype=np.float64)
    for action, move in enumerate(candidates):
        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col,
                        Tile(placement.letter, placement.is_blank))
        replies = native_max_play_score_batch(after, racks, view.lexicon)
        leave = leave_value(remaining_letters(view.rack, move.placements),
                            lexicon_name=view.lexicon.name)
        matrix[action] = [move.score + leave - reply.max_score for reply in replies]
    return matrix


def ranked(values: np.ndarray) -> np.ndarray:
    """Average one-based ranks, descending, with exact ties receiving midranks."""
    values = np.asarray(values, dtype=np.float64)
    order = np.argsort(-values, kind="stable")
    ranks = np.empty(values.size, dtype=np.float64)
    start = 0
    while start < values.size:
        end = start + 1
        while end < values.size and values[order[end]] == values[order[start]]:
            end += 1
        ranks[order[start:end]] = ((start + 1) + end) / 2.0
        start = end
    return ranks


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra, rb = ranked(a), ranked(b)
    if np.std(ra) == 0.0 or np.std(rb) == 0.0:
        return 1.0 if np.array_equal(ra, rb) else 0.0
    return float(np.corrcoef(ra, rb)[0, 1])


def make_root() -> tuple[Game, object, list[Move], int]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=SEED)
    for ply in range(41):
        view = game.public_view()
        plays = generate_plays(view.board, view.rack, lexicon)
        if (8 <= ply <= 40 and len(view.rack) == 7 and 1 <= view.bag_count <= 80
                and len(plays) >= 32):
            return game, view, plays, ply
        if game.over or ply == 40:
            break
        game.apply(max(plays, key=lambda move: (move.score, tie_key(move)))
                   if plays else Move(kind="pass"))
    raise RuntimeError("fixed seed 7480001 produced no eligible root in plies 8-40")


def world_records(racks: list[list[Tile]], evaluator_seed: int) -> list[dict]:
    rng = random.Random(evaluator_seed)
    return [{"rack": rack, "evaluator_seed": rng.getrandbits(64)} for rack in racks]


def means_regret(matrix: np.ndarray, support: tuple[int, ...]) -> tuple[float, int, float]:
    means = matrix.mean(axis=1)
    choice = min(support, key=lambda action: (-float(means[action]), action))
    return float(means.max() - means[choice]), int(choice), float(means[choice])


def run() -> dict:
    if OUT.exists():
        raise FileExistsError(f"one-shot output already exists: {OUT}")
    started = time.perf_counter()
    result: dict = {
        "experiment_id": "M-748", "status": "INCOMPLETE", "fixture_seed": SEED,
        "primary_family": "Root candidate generation and action support",
        "family_streak": 2, "strength_claim": False,
        "hidden_rack_contents_persisted": False,
    }
    try:
        stage = time.perf_counter()
        game, view, _, ply = make_root()
        result["root_seconds"] = time.perf_counter() - stage
        game.assert_tile_invariant()
        if not (8 <= ply <= 40 and len(view.rack) == 7 and 1 <= view.bag_count <= 80):
            raise RuntimeError("root eligibility invariant failed")
        legal = native_list_plays(view.board, view.rack, view.lexicon)
        legal_ids = {move.placement_key() for move in legal}
        if len(legal) < 32 or len(legal_ids) != len(legal):
            raise RuntimeError("native legal action list is ineligible or duplicated")

        # Static-equity candidate pool follows the frozen Python champion ranking.
        from scrabble_engine.native_bridge import native_rank_search_candidates
        candidates = native_rank_search_candidates(view, candidates=32, candidate_pool="equity")
        if len(candidates) != 32 or len({m.placement_key() for m in candidates}) != 32:
            raise RuntimeError("candidate pool is not 32 unique actions")
        if any(m.placement_key() not in legal_ids for m in candidates):
            raise RuntimeError("candidate pool contains an illegal action")
        static_equity = np.asarray([
            equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
            for move in candidates
        ], dtype=np.float64)

        root_public = {
            "board": [[None if tile is None else tile.token() for tile in row]
                      for row in view.board.grid],
            "rack": sorted(tile.token() for tile in view.rack),
            "scores": list(view.scores), "player": view.player,
            "bag_count": view.bag_count, "opponent_rack_size": view.opponent_rack_size,
            "consecutive_zeros": view.consecutive_zeros, "ply": ply,
        }
        result.update({
            "root_ply": ply, "legal_action_count": len(legal),
            "public_root_sha256": digest(root_public),
            "candidate_ids": [move_id(move) for move in candidates],
        })

        stage = time.perf_counter()
        pilot_racks = diagnostic_shared_trial_racks(view.unseen, view.opponent_rack_size,
                                                     16, 7480101)
        if not all(rack_is_consistent(rack, view.unseen) for rack in pilot_racks):
            raise RuntimeError("pilot rack tile-count consistency failed")
        pilot_ids = [rack_id(rack) for rack in pilot_racks]
        pilot = cheap_pilot_matrix(view, candidates, pilot_racks)
        if pilot.shape != (32, 16) or not np.isfinite(pilot).all():
            raise RuntimeError("pilot matrix has invalid shape or non-finite values")
        control = scalar_top_k(pilot, static_equity, k=12)
        treatment = conditional_rank_coverage(pilot, static_equity, k=12,
                                              top_rank_count=3)
        if (len(set(control)) != 12 or len(set(treatment)) != 12
                or not set(control).issubset(range(32)) or not set(treatment).issubset(range(32))):
            raise RuntimeError("support width, uniqueness, or bounds failed")
        anchor = int(np.argmax(static_equity))
        if anchor not in treatment:
            raise RuntimeError("treatment omitted static-equity anchor")
        result["pilot_seconds"] = time.perf_counter() - stage
        result["supports_frozen_before_deep"] = True
        result["control_support"] = list(control)
        result["treatment_support"] = list(treatment)
        result["pilot_values"] = pilot.tolist()
        result["pilot_matrix_sha256"] = hashlib.sha256(pilot.tobytes()).hexdigest()
        result["pilot_world_hashes"] = pilot_ids
        result["pilot_world_ids_sha256"] = digest(pilot_ids)

        stage = time.perf_counter()
        pilot_worlds = world_records(pilot_racks, 7480201)
        pilot_deep = np.asarray(native_diagnostic_depth2_trial_values(
            view, candidates, pilot_worlds, transition="legal_state", endgame_mode="wespa_double"
        ), dtype=np.float64)
        if pilot_deep.shape != (32, 16) or not np.isfinite(pilot_deep).all():
            raise RuntimeError("paired deep matrix has invalid shape or non-finite values")
        scalar_subset = np.asarray([
            [native_diagnostic_depth2_trial_value(
                view, candidates[a], pilot_racks[w],
                seed=pilot_worlds[w]["evaluator_seed"], transition="legal_state",
                reply_model="max_score") for w in range(4)] for a in range(4)
        ], dtype=np.float64)
        parity_error = float(np.max(np.abs(pilot_deep[:4, :4] - scalar_subset)))
        if parity_error > 1e-8:
            raise RuntimeError(f"native batch/scalar parity failed: {parity_error}")
        correlations = [spearman(pilot[:, w], pilot_deep[:, w]) for w in range(16)]
        top3_recalls = []
        rank_shifts = []
        for world in range(16):
            pilot_ranks = ranked(pilot[:, world])
            deep_ranks = ranked(pilot_deep[:, world])
            pilot_top3 = set(np.argsort(-pilot[:, world], kind="stable")[:3])
            deep_top3 = set(np.argsort(-pilot_deep[:, world], kind="stable")[:3])
            top3_recalls.append(len(pilot_top3 & deep_top3) / 3.0)
            rank_shifts.extend(np.abs(pilot_ranks - deep_ranks).tolist())
        result.update({
            "pilot_deep_seconds": time.perf_counter() - stage,
            "pilot_deep_values": int(pilot_deep.size),
            "pilot_deep_rank": {
                "spearman_mean": float(np.mean(correlations)),
                "spearman_median": float(np.median(correlations)),
                "spearman_min": float(np.min(correlations)),
                "top3_recall_mean": float(np.mean(top3_recalls)),
                "mean_absolute_rank_shift": float(np.mean(rank_shifts)),
            },
            "batch_scalar_max_abs_error_4x4": parity_error,
        })

        stage = time.perf_counter()
        validation_racks = diagnostic_shared_trial_racks(view.unseen, view.opponent_rack_size,
                                                          128, 7480301)
        validation_ids = [rack_id(rack) for rack in validation_racks]
        if len(set(pilot_ids) & set(validation_ids)) != 0:
            raise RuntimeError("pilot and validation rack worlds overlap")
        if not all(rack_is_consistent(rack, view.unseen) for rack in validation_racks):
            raise RuntimeError("validation rack tile-count consistency failed")
        validation_worlds = world_records(validation_racks, 7480401)
        validation = np.asarray(native_diagnostic_depth2_trial_values(
            view, candidates, validation_worlds, transition="legal_state", endgame_mode="wespa_double"
        ), dtype=np.float64)
        if validation.shape != (32, 128) or not np.isfinite(validation).all():
            raise RuntimeError("validation matrix has invalid shape or non-finite values")
        t_regret, t_choice, t_value = means_regret(validation, treatment)
        c_regret, c_choice, c_value = means_regret(validation, control)
        result.update({
            "validation_seconds": time.perf_counter() - stage,
            "validation_values": int(validation.size),
            "validation_world_hashes": validation_ids,
            "validation_world_ids_sha256": digest(validation_ids),
            "validation_mean_values": validation.mean(axis=1).tolist(),
            "control": {"choice": c_choice, "mean_value": c_value, "regret": c_regret},
            "treatment": {"choice": t_choice, "mean_value": t_value, "regret": t_regret},
            "treatment_minus_control_regret": t_regret - c_regret,
        })
        result["status"] = "FEASIBILITY_PASS_EXPLORATORY_ONLY"
    except Exception as exc:
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:1000]
        result["status"] = "FEASIBILITY_FAIL_RETIRED"
    finally:
        result["elapsed_seconds"] = time.perf_counter() - started
        try:
            result["peak_working_set_bytes"] = peak_working_set()
        except Exception as exc:
            result["memory_telemetry_error"] = f"{type(exc).__name__}: {exc}"
        result["wall_cap_seconds"] = CAP_SECONDS
        result["working_set_cap_bytes"] = CAP_BYTES
        if result["elapsed_seconds"] > CAP_SECONDS:
            result["status"] = "FEASIBILITY_FAIL_RETIRED"
            result["error"] = "180-second wall cap exceeded"
        if result.get("peak_working_set_bytes", 0) > CAP_BYTES:
            result["status"] = "FEASIBILITY_FAIL_RETIRED"
            result["error"] = "2-GiB peak working-set cap exceeded"
        OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> int:
    result = run()
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "FEASIBILITY_PASS_EXPLORATORY_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
