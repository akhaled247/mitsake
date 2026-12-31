"""M1489 mechanism-development probe: M1373 decision-state leaf after one opponent reply."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"),
                str(ROOT / "training"), str(ROOT / "docs" / "research" / "discovery" / "tools")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")
import m1243_spatial_value as base  # noqa: E402
import m1373_spatial_outcome as outcome  # noqa: E402
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from plateau_references import control_data, digest, load  # noqa: E402
from scrabble_engine.agents import (  # noqa: E402
    SearchAgent,
    _rank_search_candidates,
)
from scrabble_engine.evaluate import equity, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_best_play,
    native_topk_static_equity,
)
from scrabble_engine.tiles import Tile  # noqa: E402

MODEL = VAULT / "M1373_models" / "candidate.pt"
FIT = VAULT / "M1373_models" / "fit.json"
OUT = VAULT / "M1489_development_probe.json"
SEED_SELECT_COUNT = 30
NWORLDS = 4
LEAF_WORLD_START = 149410000
PROXY_WORLD_START = 149430000
BOOTSTRAP_SEED = 149400123
BOOTSTRAPS = 20_000


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def board_text(game: Game) -> str:
    return "".join("." if tile is None else tile.token()
                   for row in game.board.grid for tile in row)


def move_key(move) -> str:
    payload = [move.kind, sorted((p.row, p.col, p.letter, bool(p.is_blank))
                                 for p in move.placements),
               sorted(move.exchange)]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def apply_with_owner(game: Game, move, owner_abs: np.ndarray):
    actor = int(game.turn)
    before = board_text(game)
    game.apply(move)
    after = board_text(game)
    for pos, (old, new) in enumerate(zip(before, after)):
        if old == "." and new != ".":
            owner_abs[pos] = actor + 1
        elif old != "." and old != new:
            raise RuntimeError("board tile changed or removed")
    return owner_abs


def feature_row(view, owner_abs: np.ndarray, actor: int, board: str, rack: list[str],
                scores: list[int], bag: int, ply: int) -> dict:
    rack_counts, unseen_counts = base._rack_and_unseen(board, rack)
    owner_rel = np.where(owner_abs == actor + 1, 1,
                         np.where(owner_abs == (1 - actor) + 1, 2, 0)).astype(np.int64)
    score_me, score_opp = int(scores[actor]), int(scores[1 - actor])
    rack_chars = [t.upper() for t in rack]
    return {
        "tile": base._board_ids(board),
        "owner": owner_rel,
        "premium": base.PREMIUMS_FLAT.copy(),
        "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
        "globals": np.asarray([
            (score_me - score_opp) / 500.0, score_me / 500.0, score_opp / 500.0,
            int(bag) / 100.0, board.count(".") / 225.0, int(ply) / 180.0,
            len(rack_chars) / 7.0, sum(t in "AEIOU" for t in rack_chars) / 7.0,
            rack_chars.count("S") / 2.0, rack_chars.count("?") / 2.0,
            1.0, 0.0, 0.0,
        ], dtype=np.float32),
        "next_opp": np.zeros(225, dtype=np.float32),
        "next_self": np.zeros(225, dtype=np.float32),
        "opp_mask": 0.0, "self_mask": 0.0,
    }


def collect_roots(lex: Lexicon):
    path, _ = control_data("M1474")
    games = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") == "completed_decision":
                games[(int(r["seed"]), int(r["game_index"]))].append(r)
    best_by_seed = {}
    for (seed, gi), rows in games.items():
        rows = sorted(rows, key=lambda r: int(r["turn_index"]))
        owner_abs = np.zeros(225, dtype=np.int16)
        prev_board = "." * 225
        for r in rows:
            board_before = "".join(str(x) for x in r["board_before"])
            board_after = "".join(str(x) for x in r["board_after"])
            if board_before != prev_board or len(board_before) != 225 or len(board_after) != 225:
                raise RuntimeError("board continuity mismatch")
            if r.get("agent_id") == "search" and 1 <= int(r["bag_count_before"]) <= 6:
                pv = r.get("public_view_before")
                if isinstance(pv, dict) and "rack" in pv:
                    key = hashlib.sha256(f"M1489|{seed}|{r['turn_index']}".encode()).hexdigest()
                    old = best_by_seed.get(seed)
                    if old is None or key < old[0]:
                        best_by_seed[seed] = (key, seed, gi, r, owner_abs.copy(), rows)
            for pos, (old_ch, new_ch) in enumerate(zip(board_before, board_after)):
                if old_ch == "." and new_ch != ".":
                    owner_abs[pos] = int(r["player"]) + 1
                elif old_ch != "." and new_ch != old_ch:
                    raise RuntimeError("board mutation mismatch")
            prev_board = board_after
    ordered = sorted(best_by_seed.values(), key=lambda x: x[0])[:SEED_SELECT_COUNT]
    roots = []
    for _, seed, gi, r, owner, _ in ordered:
        view = deserialize_view(r["public_view_before"], lex)
        if view.bag_count != int(r["bag_count_before"]):
            raise RuntimeError("bag mismatch")
        roots.append((seed, gi, int(r["turn_index"]), r, owner, view))
    if len(roots) != SEED_SELECT_COUNT:
        raise RuntimeError(f"expected {SEED_SELECT_COUNT} roots, got {len(roots)}")
    return roots


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    fit = load(FIT)
    if sha256(MODEL) != fit["models"]["candidate"]["sha256"]:
        raise RuntimeError("model hash mismatch")
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    m1381.LEXICON = lex
    m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    model = outcome.OutcomeSpatialValueNet().cpu()
    state = torch.load(MODEL, map_location="cpu", weights_only=True)
    if state.get("supervision") not in ("candidate", "outcome"):
        raise RuntimeError("unexpected supervision")
    model.load_state_dict(state["state_dict"])
    model.eval()
    roots = collect_roots(lex)
    started = time.perf_counter()
    rows_out = []
    changed = 0
    walls = []
    for index, (seed, gi, turn, raw_row, owner_root, view) in enumerate(roots):
        actor = int(view.player)
        agent = SearchAgent(
            seed=149400000 + index,
            candidates=6, trials=4, rollout_depth=1,
            rollout_depth_ms_cap=2500.0, exact_endgame=True,
            exact_endgame_tile_threshold=6, candidate_pool="equity",
            reply_eval="max_score", rollout_utility="legacy",
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
        control = agent.choose(view)
        t0 = time.perf_counter()
        plays = generate_plays(view.board, view.rack, lex)
        moves = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if len(moves) < 2:
            continue
        leaf_rows = []
        leaf_positions = []  # (candidate_index, world_index, row_index or terminal value)
        values = [[None] * NWORLDS for _ in moves]
        for ci, move in enumerate(moves):
            for wi in range(NWORLDS):
                wseed = LEAF_WORLD_START + index * NWORLDS + wi
                game = m1381.terminal.make_world(view, wseed)
                owners = owner_root.copy()
                apply_with_owner(game, move, owners)
                if game.over:
                    diff = game.scores[actor] - game.scores[1 - actor]
                    values[ci][wi] = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
                    continue
                opp_view = game.public_view()
                reply = native_best_play(opp_view.board, opp_view.rack, lex).best
                if reply is None:
                    reply = m1381.terminal.static_pick(game)
                apply_with_owner(game, reply, owners)
                if game.over:
                    diff = game.scores[actor] - game.scores[1 - actor]
                    values[ci][wi] = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
                    continue
                after = board_text(game)
                rack_chars = ["?" if t.is_blank else t.letter for t in game.racks[actor]]
                frow = feature_row(None, owners, actor, after, rack_chars,
                                   list(game.scores), len(game.bag), turn + 2)
                row_idx = len(leaf_rows)
                leaf_rows.append(frow)
                leaf_positions.append((ci, wi, row_idx))
        if leaf_rows:
            data = base._stack(leaf_rows)
            batch = base._torch_batch(data, np.arange(len(leaf_rows)))
            with torch.inference_mode():
                probs = torch.softmax(model(batch)[0], dim=-1).cpu().numpy()
            for (ci, wi, ri) in leaf_positions:
                values[ci][wi] = float(probs[ri, 2] + 0.5 * probs[ri, 1])
        means = [statistics.fmean(v for v in row if v is not None) for row in values]
        best_idx = max(range(len(moves)), key=lambda i: (means[i], -i))
        if moves[best_idx].score < moves[0].score:
            best_idx = 0
        candidate = moves[best_idx]
        candidate_wall_ms = (time.perf_counter() - t0) * 1000.0
        walls.append(candidate_wall_ms)
        differs = move_key(candidate) != move_key(control)
        changed += int(differs)
        mp_d, sp_d = [], []
        for wi in range(NWORLDS):
            wseed = PROXY_WORLD_START + index * NWORLDS + wi
            vals = {}
            for arm, move in (("control", control), ("candidate", candidate)):
                game = m1381.terminal.make_world(view, wseed)
                game.apply(move)
                scores = m1381.terminal.finish(game, random.Random(wseed ^ 0x4D313438))
                diff = int(scores[actor]) - int(scores[1 - actor])
                vals[arm] = (1.0 if diff > 0 else 0.5 if diff == 0 else 0.0, diff)
            mp_d.append(vals["candidate"][0] - vals["control"][0])
            sp_d.append(vals["candidate"][1] - vals["control"][1])
        rows_out.append({
            "root_index": index, "seed": seed, "game_index": gi, "turn": turn,
            "bag": int(view.bag_count), "candidate_count": len(moves),
            "changed": differs, "control_score": int(control.score),
            "candidate_score": int(candidate.score),
            "candidate_wall_ms": round(candidate_wall_ms, 3),
            "mp_delta": statistics.fmean(mp_d), "spread_delta": statistics.fmean(sp_d),
            "model_means": [round(x, 6) for x in means],
        })
        print(json.dumps({"root": index, "seed": seed, "bag": int(view.bag_count),
                          "changed": differs, "wall_ms": round(candidate_wall_ms, 2)}), flush=True)

    def boot_ci(vals, seed):
        rng = random.Random(seed)
        n = len(vals)
        draws = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n))
                       for _ in range(BOOTSTRAPS))
        return [draws[int(0.025 * BOOTSTRAPS) - 1], draws[int(0.975 * BOOTSTRAPS)]]

    mp = [r["mp_delta"] for r in rows_out]
    sp = [r["spread_delta"] for r in rows_out]
    result = {
        "experiment": "M1489",
        "research_stage": "mechanism_development",
        "claim_scope": "mechanism_development_only",
        "question": "Can frozen M1373 decision-state WDL leaf after one sampled opponent reply improve candidate selection in late game?",
        "model_sha256": sha256(MODEL),
        "input_turns_sha256": "M1474_control_released",
        "roots": len(rows_out),
        "selected_seed_count": SEED_SELECT_COUNT,
        "action_changes": changed,
        "candidate_wall_ms": {
            "mean": round(statistics.fmean(walls), 3),
            "max": round(max(walls), 3),
        },
        "proxy_mp_delta_mean": statistics.fmean(mp),
        "proxy_mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED),
        "proxy_spread_delta_mean": statistics.fmean(sp),
        "proxy_spread_delta_ci95": boot_ci(sp, BOOTSTRAP_SEED + 1),
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "rows": rows_out,
    }
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
