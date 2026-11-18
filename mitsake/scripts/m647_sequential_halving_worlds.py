"""M647 equal-budget uniform versus sequential-halving rack-world allocation."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.search_sampling import stable_candidate_id
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-647_public_state_cohort.json"
FREEZE = EXP / "M-647_implementation_freeze.json"
PANEL = EXP / "M-647_heldout_panel.json"
ANALYSIS = EXP / "M-647_sequential_halving_analysis.json"
STATE_SEEDS = list(range(64710001, 64710033))
TRAIN_ROOT = 64720001
HELDOUT_ROOT = 64730001
BOOTSTRAP_SEED = 64750001
TRAIN_BUDGET = 96
HOLDOUT_WORLDS = 32
HARD_CAP_SECONDS = 1800


def _aid(move):
    return stable_candidate_id(move)


def _tile(token):
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _dump_board(board):
    return [[None if tile is None else tile.token() for tile in row] for row in board.grid]


def _view_to_data(game, seed, ply, legal_ids):
    view = game.public_view()
    return {"game_id": f"m647-{seed}", "seed": seed, "ply": ply,
            "board": _dump_board(view.board), "rack": [t.token() for t in view.rack],
            "unseen": dict(sorted(view.unseen.items())), "opponent_rack_size": view.opponent_rack_size,
            "bag_count": view.bag_count, "scores": list(view.scores), "player": view.player,
            "endgame_mode": view.endgame_mode, "consecutive_zeros": view.consecutive_zeros,
            "legal_action_ids": sorted(legal_ids), "legal_count": len(legal_ids)}


def _view_from_data(data, lex):
    from scrabble_engine.board import Board
    board = Board()
    for r, row in enumerate(data["board"]):
        for c, token in enumerate(row):
            if token is not None:
                board.grid[r][c] = _tile(token)
    board.sync_placed_count()
    return PublicView(board, tuple(_tile(t) for t in data["rack"]), Counter(data["unseen"]),
                      data["opponent_rack_size"], data["bag_count"], tuple(data["scores"]),
                      data["player"], lex, data["endgame_mode"], data["consecutive_zeros"])


def collect():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    states = []
    for seed in STATE_SEEDS:
        game = Game.new(lex, seed=seed)
        chooser = random.Random(seed ^ 0x647A11)
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if ply >= 8 and view.bag_count >= 10 and len(view.rack) == 7 and len(plays) >= 40:
                legal_ids = {_aid(m) for m in plays}
                states.append(_view_to_data(game, seed, ply, legal_ids))
                break
            if plays:
                pool = _rank_search_candidates(plays, view, candidates=8, candidate_pool="equity")
                game.apply(pool[chooser.randrange(len(pool))])
            else:
                options = generate_exchanges(view.rack, view.bag_count)
                game.apply(options[0] if options else pass_move())
    data = {"experiment_id": "M-647", "stage": "PUBLIC_COHORT", "lexicon": {"name": lex.name, "path": lex.path},
            "state_seeds": STATE_SEEDS, "states": states,
            "distinct_games": len({s["game_id"] for s in states}), "hidden_rack_or_bag_order_saved": False,
            "oracle_values_generated": False}
    COHORT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"states": len(states), "games": data["distinct_games"], "path": str(COHORT)}))
    if len(states) < 24 or data["distinct_games"] < 24:
        print("STOP: cohort gate failed; no rack worlds or oracle values generated.")


def freeze():
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if len(cohort["states"]) < 24 or cohort["distinct_games"] < 24:
        raise SystemExit("M647 cohort minimum not met")
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    candidate_manifest = []
    for data in cohort["states"]:
        view = _view_from_data(data, lex)
        plays = native_list_plays(view.board, view.rack, lex)
        if sorted({_aid(m) for m in plays}) != data["legal_action_ids"]:
            raise SystemExit(f"root legal action identity mismatch before freeze: {data['game_id']}")
        candidates = _rank_search_candidates(plays, view, candidates=12, candidate_pool="equity4_score8")
        ids = [_aid(m) for m in candidates]
        if len(ids) != 12 or len(set(ids)) != 12:
            raise SystemExit(f"M647 E4+S8 width infeasible before rack worlds: {data['game_id']} has {len(ids)}")
        candidate_manifest.append({"game_id": data["game_id"], "candidate_ids": ids})
    import scrabble_native
    sources = [Path(__file__), ROOT / "mitsake/scrabble_engine/agents.py",
               ROOT / "mitsake/scrabble_engine/evaluate.py", ROOT / "mitsake/scrabble_engine/game.py",
               ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
               ROOT / "mitsake/scrabble_engine/search_sampling.py", ROOT / "mitsake/scrabble_native/src/lib.rs",
               ROOT / "mitsake/scrabble_native/src/movegen.rs", Path(scrabble_native.__file__)]
    hashes = {str(p.resolve().relative_to(ROOT.resolve())): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    frozen = {"experiment_id": "M-647", "status": "FROZEN_PRE_ORACLE",
              "cohort_sha256": hashlib.sha256(COHORT.read_bytes()).hexdigest(), "source_sha256": hashes,
              "training_world_root": TRAIN_ROOT, "heldout_world_root": HELDOUT_ROOT,
              "bootstrap_seed": BOOTSTRAP_SEED, "training_calls_per_arm": TRAIN_BUDGET,
              "heldout_worlds": HOLDOUT_WORLDS, "hard_cap_seconds": HARD_CAP_SECONDS,
              "candidate_manifest": candidate_manifest, "candidate_width_checked_before_rack_worlds": True,
              "heldout_opened": False}
    FREEZE.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "path": str(FREEZE)}))


def _rack_world(unseen: Counter, size: int, root: int, seed: int, world_id: int):
    tiles = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    rng = random.Random(root + seed * 65537 + world_id * 104729)
    return [_tile(token) for token in rng.sample(tiles, size)]


def _board_after(board, move):
    result = board.copy()
    for p in move.placements:
        result.place(p.row, p.col, Tile(p.letter, p.is_blank))
    return result


def _utility(view, move, rack, lex):
    after = _board_after(view.board, move)
    replies = native_list_plays(after, rack, lex)
    best = max((equity(after, rack, reply, lexicon_name=lex.name) for reply in replies), default=0.0)
    return float(move.score) - best


def _rank_ids(ids, values):
    return sorted(ids, key=lambda aid: (statistics.mean(values[aid]), aid), reverse=True)


def run():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["status"] != "FROZEN_PRE_ORACLE" or hashlib.sha256(COHORT.read_bytes()).hexdigest() != frozen["cohort_sha256"]:
        raise SystemExit("M647 cohort/freeze mismatch")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    start = time.monotonic()
    records = []
    for state_i, data in enumerate(cohort["states"]):
        if time.monotonic() - start > HARD_CAP_SECONDS:
            raise TimeoutError("M647 1,800-second cap reached")
        view = _view_from_data(data, lex)
        all_plays = native_list_plays(view.board, view.rack, lex)
        all_ids = {_aid(m): m for m in all_plays}
        if sorted(all_ids) != data["legal_action_ids"]:
            raise RuntimeError(f"root action identity mismatch {data['game_id']}")
        candidates = _rank_search_candidates(all_plays, view, candidates=12, candidate_pool="equity4_score8")
        candidate_ids = [_aid(m) for m in candidates]
        if len(candidate_ids) != 12 or len(set(candidate_ids)) != 12 or not set(candidate_ids) <= set(all_ids):
            raise RuntimeError("E4+S8 candidate legality/width failure")
        manifest_ids = frozen["candidate_manifest"][state_i]["candidate_ids"]
        if data["game_id"] != frozen["candidate_manifest"][state_i]["game_id"] or candidate_ids != manifest_ids:
            raise RuntimeError("frozen candidate manifest mismatch")

        train_worlds = {wid: _rack_world(view.unseen, view.opponent_rack_size, TRAIN_ROOT, data["seed"], wid)
                        for wid in range(10)}
        hold_worlds = {wid: _rack_world(view.unseen, view.opponent_rack_size, HELDOUT_ROOT, data["seed"], wid)
                       for wid in range(HOLDOUT_WORLDS)}
        hold_ids = [hashlib.sha256("".join(sorted(t.token() for t in hold_worlds[w])).encode()).hexdigest()[:16]
                    for w in range(HOLDOUT_WORLDS)]
        train_ids = [hashlib.sha256("".join(sorted(t.token() for t in train_worlds[w])).encode()).hexdigest()[:16]
                     for w in range(10)]
        if set(train_ids) & set(hold_ids):
            raise RuntimeError("training/held-out world overlap")

        cache = {}
        def get_values(aid, world_ids):
            move = all_ids[aid]
            for wid in world_ids:
                key = (aid, wid)
                if key not in cache:
                    if time.monotonic() - start > HARD_CAP_SECONDS:
                        raise TimeoutError("M647 1,800-second cap reached")
                    cache[key] = _utility(view, move, train_worlds[wid], lex)
            return [cache[(aid, wid)] for wid in world_ids]

        # Uniform control: 12 actions x common worlds 0..7 = 96 scheduled calls.
        control_values = {aid: get_values(aid, range(8)) for aid in candidate_ids}
        control_choice = max(candidate_ids, key=lambda aid: (statistics.mean(control_values[aid]), aid))

        # Sequential halving: 48 + 24 + 24 = 96 scheduled calls.
        treatment_values = {aid: get_values(aid, range(4)) for aid in candidate_ids}
        treatment_values = {aid: get_values(aid, range(6)) for aid in candidate_ids}
        survivors6 = _rank_ids(candidate_ids, treatment_values)[:6]
        for aid in survivors6:
            treatment_values[aid] = get_values(aid, range(10))
        survivors3 = _rank_ids(survivors6, treatment_values)[:3]
        treatment_choice = max(survivors3, key=lambda aid: (statistics.mean(treatment_values[aid]), aid))
        treatment_scheduled = sum(len(treatment_values[aid]) for aid in candidate_ids)
        control_scheduled = sum(len(control_values[aid]) for aid in candidate_ids)
        if control_scheduled != TRAIN_BUDGET or treatment_scheduled != TRAIN_BUDGET:
            raise RuntimeError(f"training budget mismatch C={control_scheduled} T={treatment_scheduled}")

        c_hold = [_utility(view, all_ids[control_choice], hold_worlds[w], lex) for w in range(HOLDOUT_WORLDS)]
        if treatment_choice == control_choice:
            t_hold = c_hold
        else:
            t_hold = [_utility(view, all_ids[treatment_choice], hold_worlds[w], lex) for w in range(HOLDOUT_WORLDS)]
        c_mean, t_mean = statistics.mean(c_hold), statistics.mean(t_hold)
        records.append({"game_id": data["game_id"], "seed": data["seed"], "ply": data["ply"],
                        "candidate_ids": candidate_ids, "control_choice": control_choice,
                        "treatment_choice": treatment_choice, "treatment_survivors6": survivors6,
                        "treatment_survivors3": survivors3, "control_training_calls": control_scheduled,
                        "treatment_training_calls": treatment_scheduled, "unique_cached_training_evaluations": len(cache),
                        "training_world_ids": train_ids, "heldout_world_ids": hold_ids,
                        "control_heldout_mean_utility": c_mean, "treatment_heldout_mean_utility": t_mean,
                        "treatment_minus_control_heldout_utility": t_mean - c_mean,
                        "heldout_world_count_per_selected_action": HOLDOUT_WORLDS})
        PANEL.write_text(json.dumps({"experiment_id": "M-647", "status": "PARTIAL",
                                     "cohort_sha256": frozen["cohort_sha256"], "records": records,
                                     "elapsed_seconds": time.monotonic() - start}, indent=2) + "\n", encoding="utf-8")
        print(f"state {state_i+1}/{len(cohort['states'])}: {data['game_id']} heldout_delta={t_mean-c_mean:.3f} elapsed={time.monotonic()-start:.1f}s")
    final = json.loads(PANEL.read_text(encoding="utf-8"))
    final["status"] = "COMPLETE"
    PANEL.write_text(json.dumps(final, indent=2) + "\n", encoding="utf-8")


def analyze():
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    if panel["status"] != "COMPLETE":
        raise SystemExit("M647 analysis requires complete panel")
    diffs = [float(r["treatment_minus_control_heldout_utility"]) for r in panel["records"]]
    mean = statistics.mean(diffs)
    rng = random.Random(BOOTSTRAP_SEED)
    boots = sorted(statistics.mean(diffs[rng.randrange(len(diffs))] for _ in diffs) for _ in range(20000))
    lower, upper = boots[int(.025 * len(boots))], boots[int(.975 * len(boots))]
    result = {"experiment_id": "M-647", "status": "ANALYZED_DIAGNOSTIC_ONLY",
              "games": len(diffs), "mean_treatment_minus_control_heldout_utility": mean,
              "game_cluster_bootstrap_95_ci": [lower, upper], "bootstrap_replicates": 20000,
              "bootstrap_seed": BOOTSTRAP_SEED,
              "primary_gate_pass": mean >= 1.0 and lower > 0.0,
              "evidence_against_schedule": upper <= 0.0,
              "mean_per_state_delta": mean, "strength_claim": False}
    ANALYSIS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("collect", "freeze", "run", "analyze"))
    stage = parser.parse_args().stage
    {"collect": collect, "freeze": freeze, "run": run, "analyze": analyze}[stage]()


if __name__ == "__main__":
    main()
