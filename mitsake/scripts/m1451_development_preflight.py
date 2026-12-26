"""M1451 outcome-blind public-view parity and timing preflight."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

import scrabble_engine.agents as agents_mod  # noqa: E402
import scrabble_engine.klv2_reader as klv2_reader  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m1451_opponent_leave import (  # noqa: E402
    install_fast_opponent_leave,
    restore_original_opponent_leave,
)
from scrabble_engine.native_bridge import (  # noqa: E402
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PANEL = EXP / "M1372_main.panel.json"
TURNS = EXP / "M1372_main.turns.jsonl"
OUT = EXP / "M1451_development_preflight.json"
N_ROOTS = 60
N_RANK_PARITY = 20
N_UNPATCHED_CANDIDATE = 6
N_RNG_PARITY = 10


def move_identity(move):
    return (
        move.kind,
        move.score,
        move.main_word,
        move.row,
        move.col,
        move.direction,
        tuple((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements),
        tuple(move.exchange),
    )


def load_views():
    panel = json.loads(PANEL.read_text(encoding="utf-8-sig"))
    clusters = {int(g["index"]): int(g["pairing_key"]) for g in panel["games_detail"]}
    rows, seen = [], set()
    with TURNS.open(encoding="utf-8-sig") as stream:
        for line in stream:
            row = json.loads(line)
            if row.get("agent_id") != "search" or row.get("move_kind") != "play":
                continue
            cluster = clusters[int(row["game_index"])]
            if cluster in seen:
                continue
            seen.add(cluster)
            rows.append(row)
            if len(rows) == N_ROOTS:
                break
    return rows


def view_from(row, lexicon):
    v = row["public_view_before"]
    board = Board()
    for row_index, board_row in enumerate(v["board"]):
        for col_index, token in enumerate(board_row):
            if token is not None:
                text = str(token)
                board.place(row_index, col_index, Tile(text.upper(), text.islower()))
    rack = tuple(Tile(str(t).upper(), str(t) == "?") for t in v["rack"])
    unseen = Counter({str(k): int(val) for k, val in v["unseen"].items()})
    return PublicView(
        board=board, rack=rack, unseen=unseen,
        opponent_rack_size=int(v["opponent_rack_size"]),
        bag_count=int(v["bag_count"]),
        scores=tuple(int(x) for x in v["scores"]),
        player=int(v["player"]), lexicon=lexicon,
        endgame_mode=str(v.get("endgame_mode", "wespa_double")),
        consecutive_zeros=int(v["consecutive_zeros"]),
    )


def agent(seed, *, utility="legacy", decision_trace=False):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
        rollout_utility=utility, decision_trace=decision_trace,
    )


def main() -> int:
    if not PANEL.is_file() or not TURNS.is_file():
        raise SystemExit("M1451 preflight inputs missing")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = load_views()
    if len(rows) != N_ROOTS:
        raise SystemExit(f"wanted {N_ROOTS} roots, found {len(rows)}")
    views = [view_from(row, lexicon) for row in rows]

    # Exact candidate ranking parity: original Python ranker vs native ranker.
    original_default_klv2 = klv2_reader._default_klv2
    klv_path = klv2_reader.configured_klv2_path()
    klv_stat = klv_path.stat()
    klv = klv2_reader._load_klv2(str(klv_path), klv_stat.st_size, klv_stat.st_mtime_ns)
    if klv is not None:
        klv2_reader._default_klv2 = lambda: klv
    ranking_matches = 0
    ranking_details = []
    try:
        for index in range(N_RANK_PARITY):
            view = views[index]
            original = agents_mod._rank_search_candidates(
                native_list_plays(view.board, view.rack, view.lexicon),
                view, candidates=6, candidate_pool="equity",
            )
            native = native_rank_search_candidates(
                view, candidates=6, candidate_pool="equity"
            )
            same = [move_identity(m) for m in original] == [
                move_identity(m) for m in native
            ]
            ranking_matches += int(same)
            ranking_details.append({"index": index, "exact_match": same})
    finally:
        klv2_reader._default_klv2 = original_default_klv2
    if ranking_matches != N_RANK_PARITY:
        raise SystemExit(f"ranking parity failed: {ranking_matches}/{N_RANK_PARITY}")

    # Unpatched Python candidate actions on a small subset before installing plugin.
    unpatched_candidate_actions = {}
    for index in range(N_UNPATCHED_CANDIDATE):
        view = views[index]
        seed = 1451001 + index
        move = agent(seed, utility="legacy_minus_opponent_leave").choose(view)
        unpatched_candidate_actions[index] = move_identity(move)

    # Native control actions and times (control path unaffected by plugin).
    control_actions, control_times = [], []
    for index, view in enumerate(views):
        seed = 1451001 + index
        control = agent(seed)
        t0 = time.perf_counter()
        move = control.choose(view)
        control_times.append((time.perf_counter() - t0) * 1000.0)
        control_actions.append(move_identity(move))

    # Install the explicit accelerator once.
    install_fast_opponent_leave()
    candidate_actions, candidate_times, trial_counts = [], [], []
    candidate_changed = 0
    for index, view in enumerate(views):
        seed = 1451001 + index
        candidate = agent(seed, utility="legacy_minus_opponent_leave")
        t0 = time.perf_counter()
        move = candidate.choose(view)
        candidate_times.append((time.perf_counter() - t0) * 1000.0)
        trial_counts.append(int(getattr(candidate.last_stats, "simulations", -1)))
        candidate_actions.append(move_identity(move))
        candidate_changed += move_identity(move) != control_actions[index]
        if index < N_UNPATCHED_CANDIDATE:
            if move_identity(move) != unpatched_candidate_actions[index]:
                raise SystemExit(f"patched/unpatched candidate mismatch at view {index}")

    # Forced-Python legacy parity: action and post-decision RNG state vs native control.
    rng_matches = action_matches = 0
    for index in range(N_RNG_PARITY):
        view = views[index]
        seed = 1451001 + index
        native_control = agent(seed)
        native_action = native_control.choose(view)
        python_legacy = agent(seed, decision_trace=True)
        python_action = python_legacy.choose(view)
        action_matches += int(move_identity(native_action) == move_identity(python_action))
        rng_matches += int(native_control.rng.getstate() == python_legacy.rng.getstate())
    restore_original_opponent_leave()
    if any(count != 24 for count in trial_counts):
        raise SystemExit(f"candidate incomplete trials: {sorted(set(trial_counts))}")
    if action_matches != N_RNG_PARITY or rng_matches != N_RNG_PARITY:
        raise SystemExit(
            f"forced-Python legacy parity failed: "
            f"actions {action_matches}/{N_RNG_PARITY}, rng {rng_matches}/{N_RNG_PARITY}"
        )
    result = {
        "experiment": "M1451",
        "stage": "development_preflight_complete",
        "roots": len(views),
        "source_panel_sha256": hashlib.sha256(PANEL.read_bytes()).hexdigest(),
        "source_turns_sha256": hashlib.sha256(TURNS.read_bytes()).hexdigest(),
        "ranking_parity": {
            "views": N_RANK_PARITY, "exact_matches": ranking_matches,
            "details": ranking_details,
        },
        "patched_unpatched_candidate_matches": N_UNPATCHED_CANDIDATE,
        "forced_python_legacy_action_matches": action_matches,
        "forced_python_legacy_rng_state_matches": rng_matches,
        "action_changed_roots": candidate_changed,
        "candidate_trials_all_24": True,
        "control_ms": {
            "mean": statistics.fmean(control_times),
            "median": statistics.median(control_times),
            "p95": sorted(control_times)[int(0.95 * (len(control_times) - 1))],
            "max": max(control_times),
        },
        "candidate_ms": {
            "mean": statistics.fmean(candidate_times),
            "median": statistics.median(candidate_times),
            "p95": sorted(candidate_times)[int(0.95 * (len(candidate_times) - 1))],
            "max": max(candidate_times),
            "over_1000": sum(value > 1000 for value in candidate_times),
            "over_2000": sum(value > 2000 for value in candidate_times),
        },
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
