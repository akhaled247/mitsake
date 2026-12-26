"""M1442: test a frozen contrastive spatial signal as a root proposal."""
from __future__ import annotations

import argparse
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
import m1400_frozen_spatial_proposal_screen as m1400
import m1243_spatial_value as base
from m1373_spatial_outcome import OutcomeSpatialValueNet
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity
from scrabble_engine.board import PREMIUMS

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MODEL = EXP / "M1373_models" / "candidate.pt"
FIT = EXP / "M1373_models" / "fit.json"
PREREG = EXP / "M1442_contrastive_spatial_proposal_preregistration.md"
FREEZE = EXP / "M1442_source_freeze.json"
OUTPUT = EXP / "M1442_results.json"
SMOKE_OUTPUT = EXP / "M1442_smoke.json"
START = 14420001
GAMES = 120
BOOT_SEED = 14420123
XOR = 0x4D31313231
MODEL_SHA = "5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze() -> None:
    import scrabble_native
    paths = [Path(__file__).resolve(), PREREG, FIT, MODEL,
             ROOT / "training/m1400_frozen_spatial_proposal_screen.py",
             ROOT / "training/m1401_spatial_legal_action_order.py",
             ROOT / "training/m1373_spatial_outcome.py",
             ROOT / "training/m1243_spatial_value.py",
             ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/evaluate.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_native/src/lib.rs",
             default_lexicon_path(), Path(scrabble_native.__file__).resolve()]
    payload = {"experiment": "M1442", "stage": "frozen_before_invocation",
               "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
               "sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}}
    FREEZE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": payload["stage"], "files": len(paths), "git_head": payload["git_head"]}))


def verify_freeze() -> None:
    import scrabble_native
    f = json.loads(FREEZE.read_text(encoding="utf-8"))
    paths = [Path(__file__).resolve(), PREREG, FIT, MODEL,
             ROOT / "training/m1400_frozen_spatial_proposal_screen.py",
             ROOT / "training/m1401_spatial_legal_action_order.py",
             ROOT / "training/m1373_spatial_outcome.py",
             ROOT / "training/m1243_spatial_value.py",
             ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/evaluate.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_native/src/lib.rs",
             default_lexicon_path(), Path(scrabble_native.__file__).resolve()]
    actual = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}
    if actual != f["sha256"] or sha(MODEL) != MODEL_SHA:
        raise RuntimeError("M1442 frozen inputs or native build changed")


def key(move):
    return move.placement_key()


def collect(seed: int, lex) -> list[dict]:
    style = (seed - START) % 3
    rng = random.Random(seed ^ XOR)
    game = Game.new(lex, seed=seed, endgame_mode="wespa_double")
    owners = np.zeros(225, dtype=np.int8)
    pending = [None, None]
    rows = []
    ply = 0
    while not game.over and ply < 180:
        actor = game.turn
        view = game.public_view(actor)
        move = m1400.policy_move(game, lex, rng, style)
        if pending[actor] is not None and move.kind == "play":
            legal = native_list_plays(view.board, view.rack, lex)
            static = native_topk_static_equity(view.board, view.rack, lex, k=6)
            if len(static) < 2:
                pending[actor] = None
            else:
                rows.append({"seed": seed, "features": pending[actor], "board": view.board,
                             "rack": view.rack, "legal": legal, "static": static,
                             "actual_key": key(move)})
        before = m1400.board_text(game)
        game.apply(move)
        after = m1400.board_text(game)
        new = base.added_squares(before, after)
        owners[new.astype(bool)] = actor + 1
        pending[actor] = None
        if not game.over:
            pending[actor] = m1400.feature_row(game, owners, actor, ply, move.kind)
        ply += 1
    if not game.over:
        raise RuntimeError(f"M1442 local game exceeded 180 plies: {seed}")
    return rows


def lse(logits: np.ndarray) -> np.ndarray:
    return -np.logaddexp(0.0, -np.clip(logits, -40.0, 40.0))


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def main() -> None:
    destination = SMOKE_OUTPUT if GAMES == 3 else OUTPUT
    if destination.exists():
        raise SystemExit(f"refusing to overwrite M1442 artifact: {destination.name}")
    verify_freeze()
    torch.set_num_threads(1)
    model = OutcomeSpatialValueNet().cpu().eval()
    model.load_state_dict(torch.load(MODEL, map_location="cpu", weights_only=True)["state_dict"])
    lex = get_cached_lexicon(str(default_lexicon_path()))
    start_time = time.perf_counter()
    records = []
    per_game: dict[int, list[dict]] = {s: [] for s in range(START, START + GAMES)}
    for seed in range(START, START + GAMES):
        rs = collect(seed, lex)
        records.extend(rs)
    if not records:
        raise RuntimeError("M1442 produced no eligible legal-play states")
    batch = base._torch_batch(base._stack([r["features"] for r in records]), np.arange(len(records)))
    with torch.inference_mode():
        outputs = model(batch)
        unconditional = lse(outputs[2].numpy())
        conditional = lse(outputs[4].numpy())
        win_probability = 1.0 / (1.0 + np.exp(-np.clip(outputs[4].numpy(), -40, 40)))
    changed = 0
    near10 = 0
    near20 = 0
    additive_changed = 0
    gaps = []
    by_game = {s: {"eligible": 0, "contrastive_changed": 0, "contrastive_near10": 0,
                   "contrastive_near20": 0, "additive_changed": 0, "mean_equity_gap": []}
               for s in range(START, START + GAMES)}
    for i, r in enumerate(records):
        legal = r["legal"]
        static = r["static"]
        protected = {key(static[0][1]), key(max(legal, key=lambda move: move.score))}
        victim = next(((eq, move) for eq, move in reversed(static) if key(move) not in protected), None)
        if victim is None:
            continue
        squares = [[p.row * 15 + p.col for p in move.placements] for move in legal]
        contrasts = [float(sum(conditional[i, sq] - unconditional[i, sq] for sq in cells)) for cells in squares]
        additive = [float(sum(win_probability[i, sq] for sq in cells)) for cells in squares]
        proposal_index = max(range(len(legal)), key=lambda j: contrasts[j])
        additive_index = max(range(len(legal)), key=lambda j: additive[j])
        proposal, add = legal[proposal_index], legal[additive_index]
        game_metrics = by_game[r["seed"]]
        game_metrics["eligible"] += 1
        if key(proposal) != key(victim[1]) and key(proposal) not in protected:
            gap = float(victim[0] - equity(r["board"], r["rack"], proposal, lexicon_name="NWL23"))
            if key(proposal) not in {key(m) for _, m in static}:
                changed += 1
                game_metrics["contrastive_changed"] += 1
                game_metrics["mean_equity_gap"].append(gap)
                gaps.append(gap)
                if gap <= 10:
                    near10 += 1
                    game_metrics["contrastive_near10"] += 1
                if gap <= 20:
                    near20 += 1
                    game_metrics["contrastive_near20"] += 1
        if key(add) != key(victim[1]) and key(add) not in protected and key(add) not in {key(m) for _, m in static}:
            additive_changed += 1
            game_metrics["additive_changed"] += 1
    rates = [by_game[s]["contrastive_near10"] / max(1, by_game[s]["eligible"]) for s in by_game]
    per_game = []
    for seed, row in by_game.items():
        gaps_for_game = row.pop("mean_equity_gap")
        per_game.append({"seed": seed, **row,
                         "mean_equity_gap": statistics.fmean(gaps_for_game) if gaps_for_game else None})
    result = {"experiment": "M1442", "stage": "smoke_complete" if GAMES == 3 else "activation_screen_complete", "games": GAMES,
              "seed_start": START, "eligible_roots": len(records), "distinct_proposals_outside_static6": changed,
              "outside6_rate": changed / len(records), "within10_of_static6_rate": near10 / len(records),
              "within20_of_static6_rate": near20 / len(records), "mean_equity_gap_when_outside6": statistics.fmean(gaps) if gaps else None,
              "median_equity_gap_when_outside6": statistics.median(gaps) if gaps else None,
              "additive_head_outside6": additive_changed,
              "game_cluster_bootstrap_ci95_near10_rate": bootstrap(rates, BOOT_SEED),
              "mean_seconds_per_game": (time.perf_counter() - start_time) / GAMES,
              "model_sha256": sha(MODEL), "per_game": per_game,
              "historical_outcomes_or_hidden_tiles_read": False, "strength_inference_permitted": False}
    result["advance"] = GAMES == 120 and result["within10_of_static6_rate"] >= 0.05 and result["game_cluster_bootstrap_ci95_near10_rate"][0] > 0
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "per_game"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        freeze()
    else:
        if args.smoke:
            START, GAMES = 14429101, 3
        main()
