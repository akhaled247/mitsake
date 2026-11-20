"""One-shot M744 non-strategic Tier 2 support/resource preflight."""
from __future__ import annotations

import ctypes
import hashlib
import json
import time
from ctypes import wintypes
from pathlib import Path

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.native_bridge import native_list_plays, native_rank_search_candidates
from scrabble_engine.repo_layout import AI_VAULT_ROOT


OUT = AI_VAULT_ROOT / "experiments" / "M-744_tier2_feasibility_retry1.json"
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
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


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"one-shot output already exists: {OUT}")
    result: dict[str, object] = {
        "experiment_id": "M-744",
        "status": "INCOMPLETE",
        "fixture": "sample opening advanced ten deterministic max-score plies",
        "fixture_sha256": hashlib.sha256(OPENING.read_bytes()).hexdigest(),
        "support_ids_persisted": False,
        "action_values_or_labels_opened": False,
        "source_or_macondo_seed": None,
    }
    started = time.perf_counter()
    try:
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        game = Game.load(str(OPENING), lexicon)
        for _ in range(10):
            view = game.public_view()
            plays = generate_plays(view.board, view.rack, lexicon)
            game.apply(max(plays, key=lambda move: (move.score, tie_key(move)))
                       if plays else Move(kind="pass"))
        view = game.public_view()
        legal = native_list_plays(view.board, view.rack, view.lexicon)
        legal_ids = {move.placement_key() for move in legal}
        result["turns"] = len(game.history)
        result["legal_action_count"] = len(legal)
        if not (8 <= len(game.history) <= 40 and 1 <= view.bag_count <= 80
                and len(view.rack) == 7 and len(legal) >= 20):
            raise RuntimeError("M744 fresh Tier2 fixture is ineligible")
        arm_results: dict[str, object] = {}
        for mode in ("equity_score_union", "pareto_score_leave_exposure"):
            arm_started = time.perf_counter()
            selected = native_rank_search_candidates(view, candidates=12, candidate_pool=mode)
            ids = [move.placement_key() for move in selected]
            arm_results[mode] = {
                "elapsed_ms": (time.perf_counter() - arm_started) * 1000.0,
                "support_count": len(ids),
                "unique": len(set(ids)) == len(ids),
                "all_legal": all(identity in legal_ids for identity in ids),
            }
        result["arms"] = arm_results
        result["supports_equal_width"] = (
            arm_results["equity_score_union"]["support_count"]
            == arm_results["pareto_score_leave_exposure"]["support_count"]
        )
        public_digest = json.dumps(
            {"board": [[None if tile is None else tile.token for tile in row]
                       for row in view.board.grid],
             "scores": view.scores, "bag": view.bag_count, "turn": len(game.history)},
            sort_keys=True,
        ).encode()
        result["public_state_digest"] = hashlib.sha256(public_digest).hexdigest()
        result["status"] = "MEASURED"
    except Exception as exc:  # Persist one-shot failure before returning.
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:500]
    finally:
        result["elapsed_ms"] = (time.perf_counter() - started) * 1000.0
        try:
            result["peak_working_set_bytes"] = peak_working_set()
        except Exception as exc:
            result["memory_telemetry_error"] = f"{type(exc).__name__}: {exc}"
        result["wall_cap_seconds"] = 60
        result["peak_working_set_cap_bytes"] = CAP_BYTES
        OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "MEASURED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
