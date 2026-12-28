"""SLATE census and conditional wide-reference diagnostic (default-off).

Stage census: 512 fresh natural self-play games, one preselected own turn
uniformly in own turns 2..7, log public slate statistics.
Stage reference: only if census collapsed-with-omission rate >= 10%, evaluate
the frozen finite wide reference on disjoint selection/evaluation worlds under
two continuations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
CENSUS_PATH = DISCOVERY / "SLATE_CENSUS_2026-12-28.json"
REFERENCE_PATH = DISCOVERY / "SLATE_REFERENCE_2026-12-28.json"

CENSUS_START = 9120000001
CENSUS_GAMES = 512
PRESELECT_SEED = 9120009001
SELECTION_WORLD_START = 9120100001
EVALUATION_WORLD_START = 9120200001
BOOTSTRAP_SEED = 9120999001
RANDOM_CONTROL_SEED = 9120990001
PREFIX_MAX_PLIES = 200
TARGETED_MIN = 256
COLLAPSED_RATE_TRIGGER = 0.10
ADMISSION_GAIN_TRIGGER = 0.35

_SELECTION_WORLDS = 32
_EVALUATION_WORLDS = 16


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _champion(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def _reply_aware_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=1,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=False,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=1000.0,
        search_decision_deadline_reserve_ms=50.0,
        search_cooperative_movegen_deadline=True,
    )


def _move_key(move) -> tuple:
    return (
        move.kind,
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
                for p in move.placements
            )
        ),
        tuple(sorted(move.exchange)),
    )


def _placement_signature(move) -> tuple:
    return tuple(
        sorted(
            (int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
            for p in move.placements
        )
    )


def _spend_signature(move) -> tuple:
    return tuple(
        sorted("?" if bool(p.is_blank) else str(p.letter).upper() for p in move.placements)
    )


def _preselect(game_index: int):
    rng = random.Random(PRESELECT_SEED + game_index)
    actor = rng.randrange(2)
    own_turn = rng.randint(2, 7)
    return actor, own_turn


def _replay_to_root(game_seed: int, actor: int, own_turn: int, *, get_action: bool = False):
    lex = _lexicon()
    game = Game.new(lex, seed=game_seed)
    agents = [_champion(game_seed * 10), _champion(game_seed * 10 + 1)]
    own_count = 0
    plies = 0
    while not game.over:
        if game.turn == actor:
            own_count += 1
            if own_count == own_turn:
                view = game.public_view()
                if int(view.bag_count) < 20:
                    return ("bag_lt20", view, None, game, plies)
                if get_action:
                    action = agents[actor].choose(view)
                    return ("eligible", view, action, game, plies)
                return ("eligible", view, None, game, plies)
        view = game.public_view()
        move = agents[game.turn].choose(view)
        game.apply(move)
        plies += 1
        if plies > PREFIX_MAX_PLIES:
            raise RuntimeError(f"census replay exceeded {PREFIX_MAX_PLIES} plies")
    return ("unreached", None, None, game, plies)


def _census_one(task):
    game_index, game_seed = task
    actor, own_turn = _preselect(game_index)
    t0 = time.perf_counter()
    status, view, _action, _game, plies = _replay_to_root(
        game_seed, actor, own_turn, get_action=False
    )
    row = {
        "game_index": int(game_index),
        "game_seed": int(game_seed),
        "actor": int(actor),
        "own_turn": int(own_turn),
        "status": status,
        "plies": int(plies),
    }
    if status != "eligible":
        row["elapsed_ms"] = (time.perf_counter() - t0) * 1000.0
        return row
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    support_plays = [m for m in support if m.kind == "play"]
    support_keys = {_move_key(m) for m in support_plays}
    floor = int(support_plays[0].score) if support_plays else None
    feasible_six = [
        m for m in support_plays if floor is not None and int(m.score) >= floor
    ]
    legal = []
    seen_legal = set()
    for move in native_list_plays(view.board, view.rack, view.lexicon):
        key = _move_key(move)
        if key in seen_legal:
            continue
        seen_legal.add(key)
        legal.append(move)
    outside_all = [m for m in legal if _move_key(m) not in support_keys]
    if floor is None:
        outside_feasible = []
    else:
        outside_feasible = [
            m for m in outside_all if int(m.score) >= floor
        ]
    all_feasible = feasible_six + [
        m for m in outside_feasible if _move_key(m) not in {_move_key(x) for x in feasible_six}
    ]
    row.update(
        {
            "bag_count": int(view.bag_count),
            "margin": int(view.scores[actor] - view.scores[1 - actor]),
            "support_count": len(support_plays),
            "floor": floor,
            "feasible_six_count": len(feasible_six),
            "veto_count": len(support_plays) - len(feasible_six),
            "collapsed": len(feasible_six) == 1,
            "support_scores": [int(m.score) for m in support_plays],
            "feasible_six_scores": [int(m.score) for m in feasible_six],
            "legal_count": len(legal),
            "outside_total_count": len(outside_all),
            "outside_feasible_count": len(outside_feasible),
            "eligible_omission": len(outside_feasible) > 0,
            "max_outside_feasible_score": (
                int(max(m.score for m in outside_feasible)) if outside_feasible else None
            ),
            "distinct_feasible_six_placement_successors": len(
                {_placement_signature(m) for m in feasible_six}
            ),
            "distinct_feasible_six_spend_multisets": len(
                {_spend_signature(m) for m in feasible_six}
            ),
            "distinct_outside_feasible_placement_successors": len(
                {_placement_signature(m) for m in outside_feasible}
            ),
            "distinct_outside_feasible_spend_multisets": len(
                {_spend_signature(m) for m in outside_feasible}
            ),
            "distinct_all_feasible_placement_successors": len(
                {_placement_signature(m) for m in all_feasible}
            ),
            "distinct_all_feasible_spend_multisets": len(
                {_spend_signature(m) for m in all_feasible}
            ),
            "distinct_all_legal_placement_successors": len(
                {_placement_signature(m) for m in legal}
            ),
            "distinct_all_legal_spend_multisets": len(
                {_spend_signature(m) for m in legal}
            ),
        }
    )
    row["elapsed_ms"] = (time.perf_counter() - t0) * 1000.0
    return row


def _quantiles(values):
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        return {}
    return {
        "mean": float(arr.mean()),
        "sd": float(arr.std(ddof=1)) if arr.size > 1 else 0.0,
        "p50": float(np.percentile(arr, 50)),
        "p90": float(np.percentile(arr, 90)),
        "max": float(arr.max()),
    }


def run_census(workers: int):
    census_path = CENSUS_PATH
    if census_path.exists():
        raise FileExistsError("refusing to overwrite existing SLATE census")
    tasks = [(i, CENSUS_START + i) for i in range(CENSUS_GAMES)]
    rows = []
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_census_one, t) for t in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            rows.append(fut.result())
            if i % 64 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "census",
                            "completed": i,
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    rows.sort(key=lambda r: r["game_index"])
    counts = Counter(r["status"] for r in rows)
    eligible = [r for r in rows if r["status"] == "eligible"]
    collapsed = [r for r in eligible if r.get("collapsed")]
    collapsed_omission = [
        r for r in collapsed if r.get("eligible_omission")
    ]
    feasible_counts = Counter(int(r.get("feasible_six_count", 0)) for r in eligible)
    veto_counts = Counter(int(r.get("veto_count", 0)) for r in eligible)
    summary = {
        "games": len(rows),
        "status_counts": dict(counts),
        "eligible_count": len(eligible),
        "collapsed_count": len(collapsed),
        "collapsed_with_eligible_omission_count": len(collapsed_omission),
        "collapsed_with_eligible_omission_rate_all_games": (
            len(collapsed_omission) / len(rows)
        ),
        "collapsed_with_eligible_omission_rate_eligible": (
            len(collapsed_omission) / len(eligible) if eligible else None
        ),
        "collapsed_rate_eligible": len(collapsed) / len(eligible) if eligible else None,
        "feasible_six_count_histogram": {
            str(k): int(v) for k, v in sorted(feasible_counts.items())
        },
        "veto_count_histogram": {
            str(k): int(v) for k, v in sorted(veto_counts.items())
        },
        "eligible_with_any_omission_count": sum(
            1 for r in eligible if r.get("eligible_omission")
        ),
        "support_count_histogram": {
            str(k): int(v)
            for k, v in sorted(
                Counter(int(r.get("support_count", 0)) for r in eligible).items()
            )
        },
        "distinct_successor_summaries": {
            key: _quantiles([float(r[key]) for r in eligible if key in r])
            for key in (
                "distinct_feasible_six_placement_successors",
                "distinct_feasible_six_spend_multisets",
                "distinct_outside_feasible_placement_successors",
                "distinct_outside_feasible_spend_multisets",
                "distinct_all_feasible_placement_successors",
                "distinct_all_feasible_spend_multisets",
                "distinct_all_legal_placement_successors",
                "distinct_all_legal_spend_multisets",
            )
        },
        "outside_feasible_count_quantiles": _quantiles(
            [float(r.get("outside_feasible_count", 0)) for r in eligible]
        ),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    summary["census_trigger_passed"] = bool(
        len(collapsed_omission) / len(rows) >= COLLAPSED_RATE_TRIGGER
    )
    payload = {
        "schema": "mitsake-slate-census/v1",
        "experiment": "SLATE",
        "seed_bands": {
            "census_start": CENSUS_START,
            "census_games": CENSUS_GAMES,
            "preselect_seed": PRESELECT_SEED,
        },
        "summary": summary,
        "rows": rows,
    }
    census_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    return payload


def _static_eval_spread(view, action, world_seed: int, actor: int) -> float:
    game = make_public_world(view, world_seed)
    game.apply(action)
    scores = finish_terminal_world(game)
    return float(int(scores[actor]) - int(scores[1 - actor]))


def _reply_aware_eval_spread(view, action, world_seed: int, actor: int) -> float:
    game = make_public_world(view, world_seed)
    game.apply(action)
    agents = [
        _reply_aware_agent(world_seed * 10),
        _reply_aware_agent(world_seed * 10 + 1),
    ]
    plies = len(game.history)
    while not game.over:
        current = game.public_view()
        move = agents[int(current.player)].choose(current)
        game.apply(move)
        plies += 1
        if plies > 220:
            raise RuntimeError(f"reply-aware continuation exceeded plies world={world_seed}")
    return float(int(game.scores[actor]) - int(game.scores[1 - actor]))


def _reference_one(task):
    target, all_collapsed_indices, all_other_eligible_indices = task
    game_index = int(target["game_index"])
    game_seed = int(target["game_seed"])
    actor = int(target["actor"])
    own_turn = int(target["own_turn"])
    t0 = time.perf_counter()
    status, view, incumbent_move, _game, _plies = _replay_to_root(
        game_seed, actor, own_turn, get_action=True
    )
    if status != "eligible":
        raise RuntimeError(f"target root status changed to {status} seed={game_seed}")
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    support_plays = [m for m in support if m.kind == "play"]
    support_by_key = {_move_key(m): m for m in support_plays}
    support_keys = set(support_by_key)
    floor = int(support_plays[0].score)
    feasible_six = [
        m for m in support_plays if int(m.score) >= floor
    ]
    champion_key = _move_key(incumbent_move)
    if champion_key not in support_by_key:
        raise RuntimeError(
            f"champion action outside support seed={game_seed} actor={actor} turn={own_turn}"
        )
    incumbent = support_by_key[champion_key]
    if int(incumbent.score) < floor:
        raise RuntimeError("champion action violated frozen score floor")
    legal = []
    seen_legal = set()
    for move in native_list_plays(view.board, view.rack, view.lexicon):
        key = _move_key(move)
        if key in seen_legal:
            continue
        seen_legal.add(key)
        legal.append(move)
    outside_feasible = [
        m for m in legal if _move_key(m) not in support_keys and int(m.score) >= floor
    ]
    # rank outside feasible by static equity, tie by native-list order
    ranked_outside = []
    for pos, move in enumerate(outside_feasible):
        val = float(
            equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
        )
        ranked_outside.append((-val, pos, move))
    ranked_outside.sort(key=lambda item: (item[0], item[1]))
    ordered_outside = [item[2] for item in ranked_outside]
    highest_six = ordered_outside[:6]
    selected_omission_keys = {_move_key(m) for m in highest_six}
    spend_picks = []
    # group unselected feasible omissions by physical spend count 1..7
    groups: dict[int, list] = {}
    for move in ordered_outside:
        key = _move_key(move)
        if key in selected_omission_keys or key in {_move_key(m) for m in spend_picks}:
            continue
        spend = len(move.placements)
        if 1 <= spend <= 7:
            groups.setdefault(spend, []).append(move)
    while len(spend_picks) < 6 and groups:
        # choose stratum whose best unselected move has highest static equity
        # ordered_outside is already equity-sorted; find first eligible move
        # in ordered_outside among remaining groups.
        chosen = None
        chosen_spend = None
        for move in ordered_outside:
            key = _move_key(move)
            if key in selected_omission_keys or key in {_move_key(x) for x in spend_picks}:
                continue
            spend = len(move.placements)
            if 1 <= spend <= 7 and groups.get(spend):
                chosen = move
                chosen_spend = spend
                break
        if chosen is None or chosen_spend is None:
            break
        spend_picks.append(chosen)
        selected_omission_keys.add(_move_key(chosen))
        # remove entire chosen stratum from further first-pass consideration;
        # after all distinct strata are visited, fill remaining across all.
        groups.pop(chosen_spend, None)
    # fill remaining spend picks across all strata
    if len(spend_picks) < 6:
        for move in ordered_outside:
            key = _move_key(move)
            if len(spend_picks) >= 6:
                break
            if key in selected_omission_keys:
                continue
            spend_picks.append(move)
            selected_omission_keys.add(key)
    reference = []
    ref_seen = set()
    for move in list(support_plays) + highest_six + spend_picks:
        key = _move_key(move)
        if key in ref_seen:
            continue
        ref_seen.add(key)
        reference.append(move)
    wide_feasible = [m for m in reference if int(m.score) >= floor]
    wide_keys = {_move_key(m) for m in wide_feasible}
    # hard guarantee support rank1 is in menu
    if _move_key(support_plays[0]) not in wide_keys:
        raise RuntimeError("static rank one missing from wide menu")
    wide_added = len(wide_feasible) - len(feasible_six)
    # random widening control
    random_move_list = []
    if wide_added > 0 and outside_feasible:
        rng = random.Random(RANDOM_CONTROL_SEED + game_index)
        count = min(wide_added, len(outside_feasible))
        random_move_list = rng.sample(outside_feasible, count)
    random_menu = []
    rseen = set()
    for move in feasible_six + random_move_list:
        key = _move_key(move)
        if key in rseen:
            continue
        rseen.add(key)
        random_menu.append(move)

    selection_world_seeds = [
        SELECTION_WORLD_START + game_index * _SELECTION_WORLDS + w
        for w in range(_SELECTION_WORLDS)
    ]
    # unique actions needing selection means
    action_pool = []
    pool_keys = set()
    for move in (
        [incumbent]
        + feasible_six
        + wide_feasible
        + random_menu
        + [support_plays[0]]
    ):
        key = _move_key(move)
        if key in pool_keys:
            continue
        pool_keys.add(key)
        action_pool.append(move)
    sel_sums = {key: 0.0 for key in pool_keys}
    for world_seed in selection_world_seeds:
        for move in action_pool:
            sel_sums[_move_key(move)] += _static_eval_spread(
                view, move, world_seed, actor
            )
    sel_means = {
        key: value / float(_SELECTION_WORLDS) for key, value in sel_sums.items()
    }

    def choose_menu(menu):
        return max(
            menu,
            key=lambda m: (sel_means[_move_key(m)], -menu.index(m)),
        )

    incumbent_selected = incumbent
    feasible_selected = choose_menu(feasible_six)
    wide_selected = choose_menu(wide_feasible)
    random_selected = choose_menu(random_menu if random_menu else feasible_six)
    policy_moves = {
        "incumbent": incumbent_selected,
        "feasible_six": feasible_selected,
        "wide": wide_selected,
        "random_widening": random_selected,
    }
    unique_eval_moves = []
    eval_keys = set()
    for move in policy_moves.values():
        key = _move_key(move)
        if key in eval_keys:
            continue
        eval_keys.add(key)
        unique_eval_moves.append(move)
    eval_c1 = {key: [] for key in eval_keys}
    eval_c2 = {key: [] for key in eval_keys}
    for c in (0, 1):
        for w in range(_EVALUATION_WORLDS):
            world_seed = EVALUATION_WORLD_START + game_index * 32 + c * 16 + w
            for move in unique_eval_moves:
                key = _move_key(move)
                if c == 0:
                    eval_c1[key].append(
                        _static_eval_spread(view, move, world_seed, actor)
                    )
                else:
                    eval_c2[key].append(
                        _reply_aware_eval_spread(view, move, world_seed, actor)
                    )

    def _policy_spread(container, move):
        vals = container[_move_key(move)]
        return float(statistics.fmean(vals))

    row = {
        "game_index": game_index,
        "game_seed": game_seed,
        "actor": actor,
        "own_turn": own_turn,
        "weight": float(target["weight"]),
        "targeted_via": target["targeted_via"],
        "collapsed": bool(target["collapsed"]),
        "eligible_omission": bool(target["eligible_omission"]),
        "floor": floor,
        "support_count": len(support_plays),
        "feasible_six_count": len(feasible_six),
        "outside_feasible_count": len(outside_feasible),
        "outstanding_omissions_count": len(
            [m for m in outside_feasible if _move_key(m) not in wide_keys]
        ),
        "reference_total_count": len(reference),
        "reference_feasible_count": len(wide_feasible),
        "wide_added_count": wide_added,
        "random_added_count": len(random_menu) - len(feasible_six),
        "selection_world_seeds": selection_world_seeds,
        "selection_mean_spread_by_policy": {
            name: float(sel_means[_move_key(move)])
            for name, move in policy_moves.items()
        },
        "policy_action_sha256": {
            name: hashlib.sha256(
                json.dumps(list(_move_key(move)), sort_keys=True).encode()
            ).hexdigest()[:16]
            for name, move in policy_moves.items()
        },
        "c1_mean_spread_by_policy": {
            name: _policy_spread(eval_c1, move)
            for name, move in policy_moves.items()
        },
        "c2_mean_spread_by_policy": {
            name: _policy_spread(eval_c2, move)
            for name, move in policy_moves.items()
        },
        "c1_wide_minus_feasible_six": _policy_spread(eval_c1, wide_selected)
        - _policy_spread(eval_c1, feasible_selected),
        "c2_wide_minus_feasible_six": _policy_spread(eval_c2, wide_selected)
        - _policy_spread(eval_c2, feasible_selected),
        "c1_feasible_six_minus_incumbent": _policy_spread(eval_c1, feasible_selected)
        - _policy_spread(eval_c1, incumbent_selected),
        "c2_feasible_six_minus_incumbent": _policy_spread(eval_c2, feasible_selected)
        - _policy_spread(eval_c2, incumbent_selected),
        "c1_wide_minus_incumbent": _policy_spread(eval_c1, wide_selected)
        - _policy_spread(eval_c1, incumbent_selected),
        "c2_wide_minus_incumbent": _policy_spread(eval_c2, wide_selected)
        - _policy_spread(eval_c2, incumbent_selected),
        "c1_random_minus_feasible_six": _policy_spread(eval_c1, random_selected)
        - _policy_spread(eval_c1, feasible_selected),
        "c2_random_minus_feasible_six": _policy_spread(eval_c2, random_selected)
        - _policy_spread(eval_c2, feasible_selected),
        "c1_wide_minus_random": _policy_spread(eval_c1, wide_selected)
        - _policy_spread(eval_c1, random_selected),
        "c2_wide_minus_random": _policy_spread(eval_c2, wide_selected)
        - _policy_spread(eval_c2, random_selected),
        "elapsed_seconds": time.perf_counter() - t0,
    }
    return row


def _cluster_all_root_ci(values_by_game_index: dict[int, float], seed: int):
    arr = np.zeros(CENSUS_GAMES, dtype=np.float64)
    for idx, value in values_by_game_index.items():
        arr[idx] = value
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, CENSUS_GAMES, size=(20000, CENSUS_GAMES))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "mean": float(arr.mean()),
        "ci95": [float(lo), float(hi)],
    }


def _bootstrap_selected_rows(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"mean": float(arr.mean()), "ci95": [float(lo), float(hi)]}


def _choose_targeted(census):
    rows = census["rows"]
    collapsed = [r for r in rows if r.get("collapsed") and r.get("eligible_omission")]
    other_eligible = [
        r
        for r in rows
        if r.get("status") == "eligible"
        and not (r.get("collapsed") and r.get("eligible_omission"))
    ]
    targets = []
    for r in collapsed:
        targets.append(
            {
                "game_index": int(r["game_index"]),
                "game_seed": int(r["game_seed"]),
                "actor": int(r["actor"]),
                "own_turn": int(r["own_turn"]),
                "collapsed": True,
                "eligible_omission": bool(r.get("eligible_omission")),
                "weight": 1.0,
                "targeted_via": "collapsed_with_omission",
            }
        )
    augmented = 0
    if len(targets) < TARGETED_MIN:
        needed = TARGETED_MIN - len(targets)
        rng = random.Random(9120999000)
        pool = sorted(other_eligible, key=lambda r: int(r["game_index"]))
        take = min(needed, len(pool))
        picks = rng.sample(pool, take)
        weight = (len(pool) / take) if take else 0.0
        for r in picks:
            targets.append(
                {
                    "game_index": int(r["game_index"]),
                    "game_seed": int(r["game_seed"]),
                    "actor": int(r["actor"]),
                    "own_turn": int(r["own_turn"]),
                    "collapsed": False,
                    "eligible_omission": bool(r.get("eligible_omission")),
                    "weight": float(weight),
                    "targeted_via": "augmented_noncollapsed_sample",
                }
            )
        augmented = take
    targets.sort(key=lambda r: r["game_index"])
    return targets, len(collapsed), len(other_eligible), augmented


def run_reference(workers: int):
    if REFERENCE_PATH.exists():
        raise FileExistsError("refusing to overwrite existing SLATE reference")
    census = json.loads(CENSUS_PATH.read_text(encoding="utf-8"))
    summary = census["summary"]
    if not summary.get("census_trigger_passed"):
        raise RuntimeError("SLATE census trigger did not pass; reference must not run")
    targets, n_collapsed, n_other, n_aug = _choose_targeted(census)
    tasks = [(t, n_collapsed, n_other) for t in targets]
    results = []
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_reference_one, task) for task in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            results.append(fut.result())
            if i % 16 == 0:
                print(
                    json.dumps(
                        {
                            "stage": "reference",
                            "completed": i,
                            "targets": len(tasks),
                            "elapsed_s": round(time.perf_counter() - t0, 1),
                        }
                    ),
                    flush=True,
                )
    results.sort(key=lambda r: r["game_index"])
    metrics = (
        "c1_wide_minus_feasible_six",
        "c2_wide_minus_feasible_six",
        "c1_feasible_six_minus_incumbent",
        "c2_feasible_six_minus_incumbent",
        "c1_wide_minus_incumbent",
        "c2_wide_minus_incumbent",
        "c1_random_minus_feasible_six",
        "c2_random_minus_feasible_six",
        "c1_wide_minus_random",
        "c2_wide_minus_random",
    )
    all_root = {}
    collapsed_unweighted = {}
    for metric in metrics:
        by_idx = {
            int(r["game_index"]): float(r["weight"]) * float(r[metric])
            for r in results
        }
        all_root[metric] = _cluster_all_root_ci(by_idx, BOOTSTRAP_SEED)
        collapsed_vals = [
            float(r[metric]) for r in results if bool(r["collapsed"])
        ]
        collapsed_unweighted[metric] = (
            _bootstrap_selected_rows(collapsed_vals, BOOTSTRAP_SEED + 1)
            if collapsed_vals
            else {"mean": None, "ci95": [None, None], "n": 0}
        )
        collapsed_unweighted[metric]["n"] = len(collapsed_vals)
    gates = {
        "census_collapsed_with_omission_ge_10pct": bool(
            summary["collapsed_with_eligible_omission_rate_all_games"]
            >= COLLAPSED_RATE_TRIGGER
        ),
        "all_root_admission_gain_c1_ge_0.35": bool(
            all_root["c1_wide_minus_feasible_six"]["mean"] >= ADMISSION_GAIN_TRIGGER
        ),
        "all_root_admission_gain_c2_ge_0.35": bool(
            all_root["c2_wide_minus_feasible_six"]["mean"] >= ADMISSION_GAIN_TRIGGER
        ),
        "all_root_admission_gain_c1_ci_lower_gt_0": bool(
            all_root["c1_wide_minus_feasible_six"]["ci95"][0] > 0.0
        ),
        "all_root_admission_gain_c2_ci_lower_gt_0": bool(
            all_root["c2_wide_minus_feasible_six"]["ci95"][0] > 0.0
        ),
        "all_targeted_roots_completed": bool(len(results) == len(targets)),
    }
    passed = all(gates.values())
    result = {
        "schema": "mitsake-slate-reference/v1",
        "experiment": "SLATE",
        "status": "admission_advanced" if passed else "failed",
        "gates": gates,
        "census_summary": summary,
        "targeted_design": {
            "collapsed_with_omission_count": n_collapsed,
            "other_eligible_count": n_other,
            "augmented_sample_count": n_aug,
            "augmentation_weight": (
                (n_other - n_aug) / n_aug if 0 < n_aug < n_other else (
                    1.0 if n_aug == n_other and n_aug > 0 else 0.0
                )
            ),
            "targeted_roots": len(results),
            "selection_worlds_per_root": _SELECTION_WORLDS,
            "evaluation_worlds_per_continuation_per_root": _EVALUATION_WORLDS,
        },
        "seed_bands": {
            "census_start": CENSUS_START,
            "census_games": CENSUS_GAMES,
            "preselect_seed": PRESELECT_SEED,
            "selection_world_start": SELECTION_WORLD_START,
            "evaluation_world_start": EVALUATION_WORLD_START,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "random_control_seed": RANDOM_CONTROL_SEED,
        },
        "all_root_weighted": all_root,
        "collapsed_unweighted": collapsed_unweighted,
        "rows": results,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    REFERENCE_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    compact = {k: v for k, v in result.items() if k != "rows"}
    print(json.dumps(compact, indent=2), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("census", "reference"), required=True)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if args.stage == "census":
        run_census(args.workers)
    else:
        run_reference(args.workers)


if __name__ == "__main__":
    main()
