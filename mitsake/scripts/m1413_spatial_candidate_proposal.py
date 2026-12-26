"""M1413: evaluate one frozen spatial proposal against the production move."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path[:0] = [str(ROOT / "mitsake/scripts"), str(ROOT / "training"), str(ROOT / "mitsake")]
import m1243_spatial_value as features  # noqa: E402
import m1399_cheap_serious_suffix_calibration as terminal  # noqa: E402
from m1373_spatial_outcome import OutcomeSpatialValueNet  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.board import PREMIUMS  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.m683_rollout import physical_assignment  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity  # noqa: E402

PREREG = EXP / "M1413_spatial_candidate_proposal_preregistration.md"
MODEL = EXP / "M1373_models/candidate.pt"
FREEZE = EXP / "M1413_source_freeze.json"
SMOKE = EXP / "M1413_smoke.json"
LOCK = EXP / "M1413_actions_locked.json"
PROGRESS = EXP / "M1413_progress.jsonl"
RESULT = EXP / "M1413_results.json"
START, GAMES, ROOT_MIN, WORLDS, DECISION_MS = 141310001, 60, 16, 8, 2_000
XOR = 0x4D31313231
LEX = None
MODEL_NET = None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def action_hash(move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()


def freeze() -> None:
    if any(p.exists() for p in (FREEZE, SMOKE, LOCK, PROGRESS, RESULT)):
        raise FileExistsError("M1413 artifacts already exist")
    import scrabble_native
    files = [Path(__file__), PREREG, MODEL, Path(features.__file__),
        Path(terminal.__file__), Path(terminal.prior.__file__),
        ROOT / "training/m1373_spatial_outcome.py", ROOT / "training/m1401_spatial_legal_action_order.py",
        ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/game.py",
        ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/lib.rs",
        default_lexicon_path(), Path(scrabble_native.__file__)]
    FREEZE.write_text(json.dumps({"experiment": "M1413", "seed_start": START,
        "games": GAMES, "worlds_per_changed_root": WORLDS,
        "model_sha256": sha(MODEL),
        "files": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in files}},
        indent=2) + "\n", encoding="utf-8")


def check_freeze() -> None:
    data = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in data["files"].items():
        p = ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if sha(p) != expected:
            raise RuntimeError(f"M1413 source changed after freeze: {rel}")


def initialize() -> None:
    global LEX, MODEL_NET
    torch.set_num_threads(1)
    LEX = get_cached_lexicon(str(default_lexicon_path()))
    MODEL_NET = OutcomeSpatialValueNet().cpu().eval()
    MODEL_NET.load_state_dict(torch.load(MODEL, map_location="cpu", weights_only=True)["state_dict"])


def spatial_features(game: Game, owners: np.ndarray, actor: int, ply: int) -> dict:
    board = "".join("." if t is None else t.token() for row in game.board.grid for t in row)
    rack = [t.token() for t in game.racks[actor]]
    owner = np.where(owners == actor + 1, 1, np.where(owners == (1 - actor) + 1, 2, 0)).astype(np.int64)
    rc, uc = features._rack_and_unseen(board, rack)
    chars = [x.upper() for x in rack]
    return {"tile": features._board_ids(board), "owner": owner,
        "premium": features.PREMIUMS_FLAT.copy(), "tile_counts": np.stack((rc, uc), axis=1),
        "globals": np.asarray([(game.scores[actor]-game.scores[1-actor])/500,
            game.scores[actor]/500, game.scores[1-actor]/500, len(game.bag)/100,
            board.count('.')/225, ply/180, len(chars)/7, sum(x in 'AEIOU' for x in chars)/7,
            chars.count('S')/2, chars.count('?')/2, 1, 0, 0], dtype=np.float32),
        "next_opp": np.zeros(225, dtype=np.float32), "next_self": np.zeros(225, dtype=np.float32)}


def proposal_score(pending: dict, moves: list) -> tuple[float, ...]:
    data = features._stack([pending])
    batch = features._torch_batch(data, np.asarray([0]))
    with torch.inference_mode():
        outputs = MODEL_NET(batch)
    p_self = torch.sigmoid(outputs[3][0]).numpy()
    p_win = torch.sigmoid(outputs[4][0]).numpy()
    scores = []
    for move in moves:
        squares = [placement.row * 15 + placement.col for placement in move.placements]
        vals = np.log(p_win[squares] + 1e-6) - np.log(p_self[squares] + 1e-6)
        scores.append(float(np.mean(vals)))
    return tuple(scores)


def collect_root(seed: int) -> dict | None:
    rng = random.Random(seed ^ XOR)
    game = Game.new(LEX, seed=seed, endgame_mode="wespa_double")
    owners = np.zeros(225, dtype=np.int8)
    pending = [None, None]
    for ply in range(180):
        if game.over:
            return None
        actor = game.turn
        view = game.public_view(actor)
        ranked = native_topk_static_equity(view.board, view.rack, LEX, k=32)
        pool = ranked[:min((2, 4, 8)[(seed - START) % 3], len(ranked))]
        if pool:
            style = (seed - START) % 3
            move = pool[0][1] if style == 0 else rng.choices(
                [m for _, m in pool], weights=[1 / (i + 1) ** (0.65 + 0.25 * style) for i in range(len(pool))], k=1)[0]
        else:
            exchanges = generate_exchanges(view.rack, view.bag_count)
            move = exchanges[rng.randrange(len(exchanges))] if exchanges else pass_move()
        if actor == 0 and pending[actor] is not None and view.bag_count in range(20, 46) and view.board.tile_count() >= 10 and move.kind == "play":
            legal = native_list_plays(view.board, view.rack, LEX)
            full_rank = native_topk_static_equity(view.board, view.rack, LEX, k=32)
            topkeys = {m.placement_key() for _, m in full_rank[:6]}
            candidates = [(i + 1, m) for i, (_, m) in enumerate(full_rank[6:], start=6)
                          if m.placement_key() not in topkeys]
            if candidates:
                scores = proposal_score(pending[actor], [m for _, m in candidates])
                best_i = max(range(len(candidates)), key=lambda j: (scores[j], -candidates[j][0]))
                rank, proposal = candidates[best_i]
                started = time.perf_counter()
                production = SearchAgent(seed=seed ^ 0x4D31343133, candidates=6, trials=4,
                    rollout_depth=1, exact_endgame=True, exact_endgame_tile_threshold=6,
                    total_decision_deadline_ms=float(DECISION_MS),
                    search_decision_deadline_reserve_ms=20.0, candidate_pool="equity",
                    reject_score_sacrifice_override=False).choose(view)
                chooser_ms = (time.perf_counter() - started) * 1000
                if proposal.placement_key() != production.placement_key():
                    return {"seed": seed, "ply": ply, "view": view, "proposal": proposal,
                        "baseline": production, "proposal_rank": rank, "chooser_ms": chooser_ms,
                        "proposal_hash": action_hash(proposal), "baseline_hash": action_hash(production)}
        if move.kind == "play":
            before = "".join("." if t is None else t.token() for row in game.board.grid for t in row)
        else:
            before = None
        game.apply(move)
        if before is not None:
            after = "".join("." if t is None else t.token() for row in game.board.grid for t in row)
            new = features.added_squares(before, after)
            owners[new.astype(bool)] = actor + 1
            if not game.over:
                pending[actor] = spatial_features(game, owners, actor, ply)
            else:
                pending[actor] = None
        else:
            pending[actor] = None
    raise RuntimeError(f"M1413 local game {seed} exceeded 180 plies")


def root_world(root: dict, index: int) -> dict:
    label = f"M1413:{root['seed']}:{index}"
    assignment = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "big")
    view = root["view"]
    hidden, bag = physical_assignment(view.unseen, view.opponent_rack_size, assignment)
    world_id = f"{root['seed']}:{index}"
    replay_seed = terminal.terminal_seed(world_id)
    results = []
    for name in ("proposal", "baseline"):
        play = root[name]
        end = terminal.static_terminal(view, hidden, bag, play, world_id)
        terminal.prior.replay_check(view, hidden, bag, replay_seed, play, end)
        results.append(end)
    def score(x): return 1.0 if x["outcome"] == "W" else 0.5 if x["outcome"] == "D" else 0.0
    return {"mp_delta": score(results[0]) - score(results[1]),
        "spread_delta": int(results[0]["spread"]) - int(results[1]["spread"])}


def smoke() -> None:
    check_freeze(); initialize()
    root = next((r for seed in range(141319999, 141320059) if (r := collect_root(seed)) is not None), None)
    if root is None or root["chooser_ms"] > DECISION_MS + 50:
        raise RuntimeError("M1413 smoke did not produce a legal, clocked proposal root")
    world = root_world(root, 0)
    out = {"experiment": "M1413", "stage": "smoke_passed", "seed": root["seed"],
        "proposal_rank": root["proposal_rank"], "chooser_ms": root["chooser_ms"],
        "world_replay_verified": True, "mp_delta": world["mp_delta"]}
    SMOKE.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


def run() -> None:
    check_freeze(); initialize()
    if json.loads(SMOKE.read_text(encoding="utf-8-sig")).get("stage") != "smoke_passed":
        raise RuntimeError("M1413 smoke has not passed")
    roots = []
    for seed in range(START, START + GAMES):
        root = collect_root(seed)
        if root is not None:
            roots.append(root)
    if len(roots) < ROOT_MIN:
        RESULT.write_text(json.dumps({"experiment": "M1413", "stage": "stop_low_activation",
            "changed_roots": len(roots), "required": ROOT_MIN}, indent=2) + "\n", encoding="utf-8"); return
    # Only one root per game is retained, and exact action strings/states remain in memory.
    LOCK.write_text(json.dumps({"experiment": "M1413", "stage": "public_actions_locked",
        "roots": [{"seed": r["seed"], "ply": r["ply"], "proposal_rank": r["proposal_rank"],
                   "proposal_hash": r["proposal_hash"], "baseline_hash": r["baseline_hash"]} for r in roots],
        "source_freeze_sha256": sha(FREEZE)}, indent=2) + "\n", encoding="utf-8")
    progress = []
    t0, c0 = time.perf_counter(), time.process_time()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
        for root in roots:
            worlds = [root_world(root, i) for i in range(WORLDS)]
            row = {"seed": root["seed"], "ply": root["ply"], "proposal_rank": root["proposal_rank"],
                "proposal_hash": root["proposal_hash"], "baseline_hash": root["baseline_hash"],
                "chooser_ms": root["chooser_ms"],
                "mp_delta": statistics.fmean(w["mp_delta"] for w in worlds),
                "spread_delta": statistics.fmean(w["spread_delta"] for w in worlds)}
            progress.append(row)
            stream.write(json.dumps(row, separators=(",", ":")) + "\n"); stream.flush()
    vals = np.asarray([r["mp_delta"] for r in progress], dtype=float)
    rng = np.random.default_rng(141310099)
    draws = np.asarray([np.mean(vals[rng.integers(0, len(vals), len(vals))]) for _ in range(20000)])
    ci = [float(x) for x in np.quantile(draws, [0.025, 0.975])]
    mean = float(np.mean(vals))
    out = {"experiment": "M1413", "stage": "terminal_screen_complete", "roots": len(roots),
        "worlds_per_root": WORLDS, "terminal_branch_games": len(roots) * WORLDS * 2,
        "mean_paired_mp_delta": mean, "root_cluster_bootstrap_ci95": ci,
        "mean_paired_spread_delta": statistics.fmean(r["spread_delta"] for r in progress),
        "proposal_rank_median": float(np.median([r["proposal_rank"] for r in progress])),
        "chooser_ms_median": float(np.median([r["chooser_ms"] for r in progress])),
        "advance": bool(len(roots) >= ROOT_MIN and mean > 0 and ci[0] > 0),
        "process_wall_seconds": time.perf_counter() - t0, "process_cpu_seconds": time.process_time() - c0,
        "source_freeze_sha256": sha(FREEZE), "actions_locked_sha256": sha(LOCK),
        "progress_sha256": sha(PROGRESS), "preregistration_sha256": sha(PREREG)}
    RESULT.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("freeze", "smoke", "run"), required=True)
    stage = parser.parse_args().stage
    {"freeze": freeze, "smoke": smoke, "run": run}[stage]()
