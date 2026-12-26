"""M1464 bounded retrospective postmortem of audited M1460/M1463 control arms.

Uses only audited control-arm panels/turns and public_view_before fields plus
post-move boards. Retrospective/outcome-conditioned diagnostic: no strength
inference and no default/engine change.
"""
from __future__ import annotations

import collections
import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.board import Board  # noqa: E402
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_max_play_score  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1464_postmortem.json"


def board_from_rows(rows):
    board = Board()
    for r, row in enumerate(rows):
        for c, tok in enumerate(row):
            if tok is not None:
                text = str(tok)
                board.place(r, c, Tile(text.upper(), text.islower()))
    return board


def board_from_view(view):
    board = Board()
    for r, row in enumerate(view["board"]):
        for c, tok in enumerate(row):
            if tok is not None:
                text = str(tok)
                board.place(r, c, Tile(text.upper(), text.islower()))
    return board


def canonical_public_view(view, lexicon):
    board = board_from_view(view)
    rack = tuple(Tile(str(t).upper(), str(t) == "?") for t in view["rack"])
    unseen = collections.Counter(
        {str(k): int(v) for k, v in sorted(view["unseen"].items())}
    )
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=int(view["opponent_rack_size"]),
        bag_count=int(view["bag_count"]),
        scores=tuple(int(x) for x in view["scores"]),
        player=int(view["player"]),
        lexicon=lexicon,
        endgame_mode=str(view.get("endgame_mode", "wespa_double")),
        consecutive_zeros=int(view["consecutive_zeros"]),
    )


def move_key(move):
    return (move.kind, tuple(move.placements), move.exchange)


def make_agent(seed, trials):
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=trials,
        rollout_depth=1,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def phase_of(bag_count: int) -> str:
    if bag_count == 0:
        return "bag0"
    if bag_count <= 6:
        return "bag1_6"
    if bag_count <= 14:
        return "bag7_14"
    if bag_count <= 30:
        return "bag15_30"
    return "bag31plus"


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    games = []
    for exp in ("M1460", "M1463"):
        panel_path = EXP / f"{exp}_main_control_panel.json"
        turns_path = EXP / f"{exp}_main_control_turns.jsonl"
        panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
        turns = [
            json.loads(line)
            for line in turns_path.open(encoding="utf-8-sig")
            if line.strip()
        ]
        by_game = collections.defaultdict(list)
        for turn in turns:
            by_game[int(turn["game_index"])].append(turn)
        for detail in panel["games_detail"]:
            idx = int(detail["index"])
            spread = float(detail["spread_search"])
            games.append(
                {
                    "experiment": exp,
                    "index": idx,
                    "seed": int(detail["seed"]),
                    "spread": spread,
                    "wdl": "W" if spread > 0 else "D" if spread == 0 else "L",
                    "turns": sorted(
                        by_game[idx], key=lambda item: int(item["turn_index"])
                    ),
                }
            )

    if len(games) != 160:
        raise SystemExit(f"expected 160 control games, found {len(games)}")

    wdl_counts = collections.Counter(game["wdl"] for game in games)
    phase_order = ["bag31plus", "bag15_30", "bag7_14", "bag1_6", "bag0"]
    phase_summary = {}
    for wdl in ("W", "L"):
        subset = [game for game in games if game["wdl"] == wdl]
        phase_summary[wdl] = {}
        for phase in phase_order:
            s_pts, o_pts, s_n, o_n, s_50, o_50 = [], [], [], [], [], []
            for game in subset:
                s_turns = [
                    t
                    for t in game["turns"]
                    if t["agent_id"] == "search"
                    and phase_of(int(t["bag_count_before"])) == phase
                ]
                o_turns = [
                    t
                    for t in game["turns"]
                    if t["agent_id"] != "search"
                    and phase_of(int(t["bag_count_before"])) == phase
                ]
                s_pts.append(sum(float(t["move_score"]) for t in s_turns))
                o_pts.append(sum(float(t["move_score"]) for t in o_turns))
                s_n.append(len(s_turns))
                o_n.append(len(o_turns))
                s_50.append(sum(float(t["move_score"]) >= 50 for t in s_turns))
                o_50.append(sum(float(t["move_score"]) >= 50 for t in o_turns))
            phase_summary[wdl][phase] = {
                "games": len(subset),
                "search_turns_per_game": round(statistics.fmean(s_n), 3),
                "opponent_turns_per_game": round(statistics.fmean(o_n), 3),
                "search_points_per_game": round(statistics.fmean(s_pts), 2),
                "opponent_points_per_game": round(statistics.fmean(o_pts), 2),
                "net_points_per_game": round(
                    statistics.fmean(a - b for a, b in zip(s_pts, o_pts)), 2
                ),
                "search_50plus_per_game": round(statistics.fmean(s_50), 3),
                "opponent_50plus_per_game": round(statistics.fmean(o_50), 3),
            }

    regret_rows = []
    for game in games:
        for turn in game["turns"]:
            if turn["agent_id"] != "search" or "public_view_before" not in turn:
                continue
            view = turn["public_view_before"]
            board = board_from_view(view)
            rack = [
                Tile(str(t).upper(), str(t) == "?") for t in view["rack"]
            ]
            summary = native_max_play_score(board, rack, lexicon)
            chosen = float(turn["move_score"]) if turn["move_kind"] == "play" else 0.0
            regret_rows.append(
                {
                    "experiment": game["experiment"],
                    "seed": game["seed"],
                    "game_index": game["index"],
                    "wdl": game["wdl"],
                    "phase": phase_of(int(view["bag_count"])),
                    "max_score": int(summary.max_score),
                    "chosen_score": chosen,
                    "regret": int(summary.max_score) - chosen,
                    "move_kind": turn["move_kind"],
                }
            )

    regret_summary = {}
    for wdl in ("W", "L"):
        subset = [row for row in regret_rows if row["wdl"] == wdl]
        phase_regret = {}
        for phase in phase_order:
            phase_rows = [row for row in subset if row["phase"] == phase]
            phase_regret[phase] = {
                "turns": len(phase_rows),
                "mean_raw_max_score_regret": round(
                    statistics.fmean(row["regret"] for row in phase_rows), 3
                ),
                "sum_raw_max_score_regret": int(
                    sum(row["regret"] for row in phase_rows)
                ),
                "turns_regret_ge_10": sum(
                    row["regret"] >= 10 for row in phase_rows
                ),
            }
        missed_bingo = sum(
            row["max_score"] >= 50 and row["chosen_score"] < 50 for row in subset
        )
        bingo_available = sum(row["max_score"] >= 50 for row in subset)
        regret_summary[wdl] = {
            "turns": len(subset),
            "mean_raw_max_score_regret": round(
                statistics.fmean(row["regret"] for row in subset), 3
            ),
            "median_raw_max_score_regret": statistics.median(
                row["regret"] for row in subset
            ),
            "turns_zero_regret_pct": round(
                100.0
                * sum(row["regret"] == 0 for row in subset)
                / len(subset),
                1,
            ),
            "sum_raw_max_score_regret": int(sum(row["regret"] for row in subset)),
            "turns_regret_ge_10": sum(row["regret"] >= 10 for row in subset),
            "missed_bingo": missed_bingo,
            "bingo_available": bingo_available,
            "phase": phase_regret,
        }

    first_turn = {}
    for wdl in ("W", "L"):
        subset = [game for game in games if game["wdl"] == wdl]
        max_scores, chosen_scores, regrets = [], [], []
        for game in subset:
            turn = next(
                t for t in game["turns"] if t["agent_id"] == "search"
            )
            view = turn["public_view_before"]
            board = board_from_view(view)
            rack = [Tile(str(t).upper(), str(t) == "?") for t in view["rack"]]
            max_score = int(native_max_play_score(board, rack, lexicon).max_score)
            chosen = float(turn["move_score"])
            max_scores.append(max_score)
            chosen_scores.append(chosen)
            regrets.append(max_score - chosen)
        first_turn[wdl] = {
            "games": len(subset),
            "mean_first_max_score": round(statistics.fmean(max_scores), 2),
            "median_first_max_score": statistics.median(max_scores),
            "pct_first_max_score_ge_50": round(
                100.0
                * sum(value >= 50 for value in max_scores)
                / len(max_scores),
                1,
            ),
            "mean_first_chosen_score": round(statistics.fmean(chosen_scores), 2),
            "mean_first_regret": round(statistics.fmean(regrets), 2),
        }

    endgame = {}
    for wdl in ("W", "L"):
        subset = [game for game in games if game["wdl"] == wdl]
        last_actor = collections.Counter()
        last_kind = collections.Counter()
        last_move_scores = collections.defaultdict(list)
        bag0_net = []
        for game in subset:
            last = game["turns"][-1]
            last_actor[last["agent_id"]] += 1
            last_kind[(last["agent_id"], last["move_kind"])] += 1
            last_move_scores[last["agent_id"]].append(float(last["move_score"]))
            s = sum(
                float(t["move_score"])
                for t in game["turns"]
                if t["agent_id"] == "search"
                and int(t["bag_count_before"]) == 0
            )
            o = sum(
                float(t["move_score"])
                for t in game["turns"]
                if t["agent_id"] != "search"
                and int(t["bag_count_before"]) == 0
            )
            bag0_net.append(s - o)
        endgame[wdl] = {
            "last_actor": dict(last_actor),
            "last_actor_kind": {
                f"{actor}:{kind}": count
                for (actor, kind), count in last_kind.items()
            },
            "last_move_mean_score": {
                actor: round(statistics.fmean(values), 2)
                for actor, values in last_move_scores.items()
            },
            "bag0_mean_net_points": round(statistics.fmean(bag0_net), 2),
        }

    # Bounded seed-stability probe: 36 retrospective public views stratified
    # 6 per W/L x early/mid/late (outcome-conditioned hypothesis generation).
    rows = []
    for game in games:
        if game["wdl"] not in ("W", "L"):
            continue
        for turn in game["turns"]:
            if turn["agent_id"] != "search" or "public_view_before" not in turn:
                continue
            bag = int(turn["public_view_before"]["bag_count"])
            phase = "early" if bag > 30 else "mid" if bag > 14 else "late"
            rows.append(
                {
                    "experiment": game["experiment"],
                    "seed": game["seed"],
                    "game_index": game["index"],
                    "turn_index": int(turn["turn_index"]),
                    "wdl": game["wdl"],
                    "phase": phase,
                    "view": turn["public_view_before"],
                }
            )
    rng = random.Random(1464001)
    rng.shuffle(rows)
    selected = []
    counts = collections.Counter()
    for row in rows:
        key = (row["wdl"], row["phase"])
        if counts[key] < 6:
            counts[key] += 1
            selected.append(row)
        if len(selected) == 36:
            break

    stability = []
    for index, row in enumerate(selected):
        view = canonical_public_view(row["view"], lexicon)
        actions_4 = []
        times_4 = []
        for replicate in range(4):
            start = time.perf_counter()
            move = make_agent(14640000 + index * 10 + replicate, 4).choose(view)
            times_4.append((time.perf_counter() - start) * 1000.0)
            actions_4.append(move_key(move))
        modal_count = collections.Counter(actions_4).most_common(1)[0][1]
        start = time.perf_counter()
        move_16 = make_agent(14640500 + index, 16).choose(view)
        time_16 = (time.perf_counter() - start) * 1000.0
        action_16 = move_key(move_16)
        stability.append(
            {
                "wdl": row["wdl"],
                "phase": row["phase"],
                "unique_actions_4trial_4seeds": len(set(actions_4)),
                "modal_agreement_4trial": modal_count / 4.0,
                "mean_4trial_ms": round(statistics.fmean(times_4), 2),
                "max_4trial_ms": round(max(times_4), 2),
                "16trial_matches_4trial_modal": action_16
                == collections.Counter(actions_4).most_common(1)[0][0],
                "16trial_ms": round(time_16, 2),
            }
        )

    stability_summary = {}
    for wdl in ("W", "L"):
        subset = [row for row in stability if row["wdl"] == wdl]
        stability_summary[wdl] = {
            "roots": len(subset),
            "all_four_seeds_same": sum(
                row["unique_actions_4trial_4seeds"] == 1 for row in subset
            ),
            "seed_unstable_roots": sum(
                row["unique_actions_4trial_4seeds"] > 1 for row in subset
            ),
            "mean_modal_agreement": round(
                statistics.fmean(row["modal_agreement_4trial"] for row in subset),
                3,
            ),
            "16trial_differs_from_4trial_modal": sum(
                not row["16trial_matches_4trial_modal"] for row in subset
            ),
            "mean_4trial_ms": round(
                statistics.fmean(row["mean_4trial_ms"] for row in subset), 2
            ),
            "mean_16trial_ms": round(
                statistics.fmean(row["16trial_ms"] for row in subset), 2
            ),
        }
    stability_summary["all"] = {
        "roots": len(stability),
        "seed_unstable_roots": sum(
            row["unique_actions_4trial_4seeds"] > 1 for row in stability
        ),
        "16trial_differs_from_4trial_modal": sum(
            not row["16trial_matches_4trial_modal"] for row in stability
        ),
        "max_4trial_ms": max(row["max_4trial_ms"] for row in stability),
        "max_16trial_ms": max(row["16trial_ms"] for row in stability),
        "over_2000_ms_16trial": sum(
            row["16trial_ms"] > 2000.0 for row in stability
        ),
    }

    result = {
        "experiment": "M1464",
        "stage": "retrospective_postmortem_complete",
        "scope": "audited M1460/M1463 control arms only; 160 games; outcome-conditioned; no strength inference",
        "games": len(games),
        "wdl": dict(wdl_counts),
        "mean_spread_by_wdl": {
            wdl: round(
                statistics.fmean(
                    game["spread"] for game in games if game["wdl"] == wdl
                ),
                2,
            )
            for wdl in ("W", "L")
        },
        "phase_summary": phase_summary,
        "raw_max_score_regret": regret_summary,
        "first_search_turn": first_turn,
        "endgame": endgame,
        "decision_stability_probe": {
            "selection": "36 retrospective roots, 6 per W/L x early/mid/late; outcome-conditioned",
            "summary": stability_summary,
            "roots": stability,
        },
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
