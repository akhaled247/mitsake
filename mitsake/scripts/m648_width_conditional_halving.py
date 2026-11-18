"""M648 equal-budget sequential halving for E4+S8 widths 8 through 12."""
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
COHORT = EXP / "M-648_public_state_cohort.json"
FREEZE = EXP / "M-648_implementation_freeze.json"
PANEL = EXP / "M-648_heldout_panel.json"
ANALYSIS = EXP / "M-648_sequential_halving_analysis.json"
STATE_SEEDS = list(range(64810001, 64810033))
TRAIN_ROOT = 64820001
HELDOUT_ROOT = 64830001
BOOTSTRAP_SEED = 64850001
HELDOUT_COUNT = 32
HARD_CAP_SECONDS = 1800


def _aid(move):
    return stable_candidate_id(move)


def _tile(token):
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _board_tokens(board):
    return [[None if tile is None else tile.token() for tile in row] for row in board.grid]


def _load_view(data, lex):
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


def _equity_key(board, rack, move, lex):
    from scrabble_engine.moves import tie_key
    return (equity(board, rack, move, lexicon_name=lex.name), move.score, tie_key(move))


def _extra_world_counts(k, survivors):
    """Allocate the remaining 2k calls evenly, deterministic remainder by survivor order."""
    if k not in range(8, 13) or not survivors:
        raise ValueError("width must be 8..12 and survivors nonempty")
    remaining = 2 * k
    base, remainder = divmod(remaining, len(survivors))
    return {aid: base + (1 if i < remainder else 0) for i, aid in enumerate(survivors)}


def collect():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    states = []
    for seed in STATE_SEEDS:
        game = Game.new(lex, seed=seed)
        policy_rng = random.Random(seed ^ 0x648A11)
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if ply >= 8 and view.bag_count >= 10 and len(view.rack) == 7 and len(plays) >= 40:
                states.append({"game_id": f"m648-{seed}", "seed": seed, "ply": ply,
                               "board": _board_tokens(view.board), "rack": [t.token() for t in view.rack],
                               "unseen": dict(sorted(view.unseen.items())),
                               "opponent_rack_size": view.opponent_rack_size, "bag_count": view.bag_count,
                               "scores": list(view.scores), "player": view.player,
                               "endgame_mode": view.endgame_mode, "consecutive_zeros": view.consecutive_zeros,
                               "legal_action_ids": sorted(_aid(m) for m in plays), "legal_count": len(plays)})
                break
            if plays:
                top = _rank_search_candidates(plays, view, candidates=8, candidate_pool="equity")
                game.apply(top[policy_rng.randrange(len(top))])
            else:
                exchanges = generate_exchanges(view.rack, view.bag_count)
                game.apply(exchanges[0] if exchanges else pass_move())
    payload = {"experiment_id": "M-648", "status": "PUBLIC_ONLY_COHORT",
               "lexicon": {"name": lex.name, "path": lex.path}, "state_seeds": STATE_SEEDS,
               "states": states, "distinct_games": len({s["game_id"] for s in states}),
               "hidden_rack_or_bag_order_saved": False, "rack_worlds_sampled": False}
    COHORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"states": len(states), "games": payload["distinct_games"], "path": str(COHORT)}))
    if len(states) < 24 or payload["distinct_games"] < 24:
        print("STOP: cohort minimum failed before rack-world sampling.")


def freeze():
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if len(cohort["states"]) < 24 or cohort["distinct_games"] < 24:
        raise SystemExit("M648 cohort minimum not met")
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    manifest = []
    for data in cohort["states"]:
        view = _load_view(data, lex)
        plays = native_list_plays(view.board, view.rack, lex)
        ids = sorted(_aid(m) for m in plays)
        if ids != data["legal_action_ids"]:
            raise SystemExit(f"legal root identity mismatch: {data['game_id']}")
        candidates = _rank_search_candidates(plays, view, candidates=12, candidate_pool="equity4_score8")
        cids = [_aid(m) for m in candidates]
        if not 8 <= len(cids) <= 12 or len(set(cids)) != len(cids):
            raise SystemExit(f"E4+S8 width outside 8-12: {data['game_id']} width={len(cids)}")
        manifest.append({"game_id": data["game_id"], "candidate_ids": cids, "width": len(cids)})
    import scrabble_native
    sources = [Path(__file__), ROOT / "mitsake/scrabble_engine/agents.py",
               ROOT / "mitsake/scrabble_engine/evaluate.py", ROOT / "mitsake/scrabble_engine/game.py",
               ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
               ROOT / "mitsake/scrabble_engine/search_sampling.py", ROOT / "mitsake/scrabble_native/src/lib.rs",
               ROOT / "mitsake/scrabble_native/src/movegen.rs", Path(scrabble_native.__file__)]
    hashes = {str(p.resolve().relative_to(ROOT.resolve())): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    frozen = {"experiment_id": "M-648", "status": "FROZEN_PRE_ORACLE",
              "cohort_sha256": hashlib.sha256(COHORT.read_bytes()).hexdigest(), "source_sha256": hashes,
              "candidate_manifest": manifest, "candidate_width_prechecked_before_worlds": True,
              "training_world_root": TRAIN_ROOT, "heldout_world_root": HELDOUT_ROOT,
              "heldout_world_count": HELDOUT_COUNT, "bootstrap_seed": BOOTSTRAP_SEED,
              "hard_cap_seconds": HARD_CAP_SECONDS}
    FREEZE.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "candidate_widths": [m["width"] for m in manifest],
                      "path": str(FREEZE)}))


def _world(view, root, world_id, state_seed):
    pool = [letter for letter, count in sorted(view.unseen.items()) for _ in range(count)]
    rng = random.Random(root + state_seed * 65537 + world_id * 104729)
    return [_tile(t) for t in rng.sample(pool, view.opponent_rack_size)]

def _board_after(board, move):
    result = board.copy()
    for p in move.placements:
        result.place(p.row, p.col, Tile(p.letter, p.is_blank))
    return result


def _utility(view, move, rack, lex):
    board = _board_after(view.board, move)
    replies = native_list_plays(board, rack, lex)
    best = max((equity(board, rack, reply, lexicon_name=lex.name) for reply in replies), default=0.0)
    return float(move.score) - best


def _rank(ids, values):
    return sorted(ids, key=lambda aid: (statistics.mean(values[aid]), aid), reverse=True)


def run():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["status"] != "FROZEN_PRE_ORACLE" or hashlib.sha256(COHORT.read_bytes()).hexdigest() != frozen["cohort_sha256"]:
        raise SystemExit("M648 cohort/freeze mismatch")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    started = time.monotonic()
    records = []
    for i, data in enumerate(cohort["states"]):
        if time.monotonic() - started > HARD_CAP_SECONDS:
            raise TimeoutError("M648 1,800-second cap reached")
        view = _load_view(data, lex)
        plays = native_list_plays(view.board, view.rack, lex)
        all_moves = {_aid(m): m for m in plays}
        if sorted(all_moves) != data["legal_action_ids"]:
            raise RuntimeError(f"legal root identity mismatch {data['game_id']}")
        candidates = _rank_search_candidates(plays, view, candidates=12, candidate_pool="equity4_score8")
        ids = [_aid(m) for m in candidates]
        manifest = frozen["candidate_manifest"][i]
        if data["game_id"] != manifest["game_id"] or ids != manifest["candidate_ids"]:
            raise RuntimeError("frozen E4+S8 manifest mismatch")
        k = len(ids)
        if not 8 <= k <= 12:
            raise RuntimeError("candidate width outside frozen range")

        training_worlds = {w: _world(view, TRAIN_ROOT, w, data["seed"]) for w in range(10)}
        heldout_worlds = {w: _world(view, HELDOUT_ROOT, w, data["seed"]) for w in range(HELDOUT_COUNT)}
        held_ids = [hashlib.sha256("".join(sorted(t.token() for t in heldout_worlds[w])).encode()).hexdigest()[:16]
                    for w in range(HELDOUT_COUNT)]
        train_ids = [hashlib.sha256("".join(sorted(t.token() for t in training_worlds[w])).encode()).hexdigest()[:16]
                     for w in range(10)]
        if set(train_ids) & set(held_ids):
            raise RuntimeError("training/heldout rack worlds overlap")
        cache = {}
        def get_values(aid, world_ids):
            for wid in world_ids:
                key = (aid, wid)
                if key not in cache:
                    if time.monotonic() - started > HARD_CAP_SECONDS:
                        raise TimeoutError("M648 1,800-second cap reached")
                    cache[key] = _utility(view, all_moves[aid], training_worlds[wid], lex)
            return [cache[(aid, wid)] for wid in world_ids]

        # Uniform: 8k scheduled action/world calls.
        control_vals = {aid: get_values(aid, range(8)) for aid in ids}
        control_calls = sum(len(v) for v in control_vals.values())
        control_choice = max(ids, key=lambda aid: (statistics.mean(control_vals[aid]), aid))

        # Successive halving: 6k calls to all k arms, then the remaining 2k to ceil(k/2) survivors.
        treatment_vals = {aid: get_values(aid, range(4)) for aid in ids}
        treatment_vals = {aid: get_values(aid, range(6)) for aid in ids}
        survivors = _rank(ids, treatment_vals)[: (k + 1) // 2]
        extra_counts = _extra_world_counts(k, survivors)
        for aid in survivors:
            extra = extra_counts[aid]
            treatment_vals[aid] = treatment_vals[aid] + get_values(aid, range(6, 6 + extra))
        treatment_calls = sum(len(v) for v in treatment_vals.values())
        if control_calls != 8 * k or treatment_calls != 8 * k:
            raise RuntimeError(f"per-arm budget mismatch k={k} control={control_calls} treatment={treatment_calls}")
        treatment_choice = max(survivors, key=lambda aid: (statistics.mean(treatment_vals[aid]), aid))

        c_hold = [_utility(view, all_moves[control_choice], heldout_worlds[w], lex) for w in range(HELDOUT_COUNT)]
        t_hold = c_hold if treatment_choice == control_choice else [
            _utility(view, all_moves[treatment_choice], heldout_worlds[w], lex) for w in range(HELDOUT_COUNT)]
        c_mean, t_mean = statistics.mean(c_hold), statistics.mean(t_hold)
        records.append({"game_id": data["game_id"], "seed": data["seed"], "ply": data["ply"],
                        "candidate_ids": ids, "candidate_width": k,
                        "control_choice": control_choice, "treatment_choice": treatment_choice,
                        "treatment_survivors": survivors, "treatment_extra_world_counts": extra_counts,
                        "control_training_calls": control_calls, "treatment_training_calls": treatment_calls,
                        "unique_cached_training_evaluations": len(cache), "training_world_ids": train_ids,
                        "heldout_world_ids": held_ids, "heldout_world_count": HELDOUT_COUNT,
                        "control_heldout_mean_utility": c_mean, "treatment_heldout_mean_utility": t_mean,
                        "treatment_minus_control_heldout_utility": t_mean - c_mean})
        PANEL.write_text(json.dumps({"experiment_id": "M-648", "status": "PARTIAL",
                                     "cohort_sha256": frozen["cohort_sha256"], "records": records,
                                     "elapsed_seconds": time.monotonic() - started}, indent=2) + "\n", encoding="utf-8")
        print(f"state {i+1}/{len(cohort['states'])}: {data['game_id']} k={k} delta={t_mean-c_mean:.3f} elapsed={time.monotonic()-started:.1f}s")
    final = json.loads(PANEL.read_text(encoding="utf-8"))
    final["status"] = "COMPLETE"
    PANEL.write_text(json.dumps(final, indent=2) + "\n", encoding="utf-8")


def analyze():
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    if panel["status"] != "COMPLETE":
        raise SystemExit("M648 requires a complete held-out panel")
    deltas = [float(r["treatment_minus_control_heldout_utility"]) for r in panel["records"]]
    mean = statistics.mean(deltas)
    rng = random.Random(BOOTSTRAP_SEED)
    boots = sorted(statistics.mean(deltas[rng.randrange(len(deltas))] for _ in deltas) for _ in range(20000))
    lower, upper = boots[int(.025 * len(boots))], boots[int(.975 * len(boots))]
    result = {"experiment_id": "M-648", "status": "ANALYZED_DIAGNOSTIC_ONLY",
              "games": len(deltas), "mean_treatment_minus_control_heldout_utility": mean,
              "game_cluster_bootstrap_95_ci": [lower, upper], "bootstrap_replicates": 20000,
              "bootstrap_seed": BOOTSTRAP_SEED,
              "primary_gate_pass": mean >= 1.0 and lower > 0.0,
              "evidence_against_schedule": upper <= 0.0,
              "strength_claim": False}
    ANALYSIS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("collect", "freeze", "run", "analyze"))
    stage = parser.parse_args().stage
    {"collect": collect, "freeze": freeze, "run": run, "analyze": analyze}[stage]()


if __name__ == "__main__":
    main()
