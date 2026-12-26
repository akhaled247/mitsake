"""M1443: matched terminal simulation of contrastive spatial proposals."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
import m1400_frozen_spatial_proposal_screen as m1400
import m1243_spatial_value as base
from m1373_spatial_outcome import OutcomeSpatialValueNet
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, notation, pass_move
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MODEL = EXP / "M1373_models" / "candidate.pt"
PREREG = EXP / "M1443_contrastive_spatial_terminal_screen_preregistration.md"
FREEZE = EXP / "M1443_source_freeze.json"
PROGRESS = EXP / "M1443_progress.jsonl"
RESULT = EXP / "M1443_results.json"
SMOKE = EXP / "M1443_smoke.json"
START = 14430001
GAMES = 60
ROOTS = 24
WORLDS = 16
BOOT_SEED = 14430123
XOR = 0x4D31313231


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_paths() -> list[Path]:
    import scrabble_native
    return [Path(__file__).resolve(), PREREG, MODEL,
            ROOT / "training/m1400_frozen_spatial_proposal_screen.py",
            ROOT / "training/m1401_spatial_legal_action_order.py",
            ROOT / "training/m1373_spatial_outcome.py", ROOT / "training/m1243_spatial_value.py",
            ROOT / "training/m1442_contrastive_spatial_proposal.py",
            ROOT / "mitsake/scrabble_engine/game.py", ROOT / "mitsake/scrabble_engine/evaluate.py",
            ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/lib.rs",
            default_lexicon_path(), Path(scrabble_native.__file__).resolve()]


def freeze() -> None:
    paths = frozen_paths()
    data = {"experiment": "M1443", "stage": "frozen_before_smoke",
            "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            "sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}}
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "files": len(paths), "git_head": data["git_head"]}))


def verify() -> None:
    expected = json.loads(FREEZE.read_text(encoding="utf-8"))["sha256"]
    actual = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in frozen_paths()}
    if actual != expected:
        raise RuntimeError("M1443 source, model, native build, or data hash mismatch")


def move_key(move):
    return move.placement_key()


def collect_public(seed: int, lex) -> list[dict]:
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
            if len(static) >= 2:
                rows.append({"seed": seed, "turn": ply, "features": pending[actor],
                             "view": view, "legal": legal, "static": static})
        before = m1400.board_text(game)
        game.apply(move)
        after = m1400.board_text(game)
        added = base.added_squares(before, after)
        owners[added.astype(bool)] = actor + 1
        pending[actor] = None
        if not game.over:
            pending[actor] = m1400.feature_row(game, owners, actor, ply, move.kind)
        ply += 1
    if not game.over:
        raise RuntimeError(f"M1443 game exceeded 180 plies: {seed}")
    return rows


def proposals(rows: list[dict], model: OutcomeSpatialValueNet, lex) -> list[dict]:
    batch = base._torch_batch(base._stack([r["features"] for r in rows]), np.arange(len(rows)))
    with torch.inference_mode():
        outputs = model(batch)
        all_logp = -np.logaddexp(0.0, -np.clip(outputs[2].numpy(), -40, 40))
        win_logp = -np.logaddexp(0.0, -np.clip(outputs[4].numpy(), -40, 40))
    eligible = []
    for i, row in enumerate(rows):
        legal, static = row["legal"], row["static"]
        protected = {move_key(static[0][1]), move_key(max(legal, key=lambda x: x.score))}
        victim = next(((eq, move) for eq, move in reversed(static) if move_key(move) not in protected), None)
        if victim is None:
            continue
        contrast = []
        for move in legal:
            cells = [p.row * 15 + p.col for p in move.placements]
            contrast.append(float(sum(win_logp[i, s] - all_logp[i, s] for s in cells)))
        proposal = legal[max(range(len(legal)), key=lambda j: contrast[j])]
        if move_key(proposal) in protected or move_key(proposal) in {move_key(m) for _, m in static}:
            continue
        gap = float(victim[0] - __import__("scrabble_engine.evaluate", fromlist=["equity"]).equity(
            row["view"].board, row["view"].rack, proposal, lexicon_name="NWL23"))
        if gap > 10.0:
            continue
        row.update({"proposal": proposal, "victim": victim[1], "equity_gap": gap,
                    "actor": int(row["view"].player)})
        eligible.append(row)
    # One root per game, then deterministic selection among game roots.
    per_game = defaultdict(list)
    for row in eligible:
        per_game[row["seed"]].append(row)
    selected = []
    for seed, game_rows in per_game.items():
        selected.append(min(game_rows, key=lambda r: hashlib.sha256(f"M1443|{seed}|{r['turn']}".encode()).hexdigest()))
    selected.sort(key=lambda r: hashlib.sha256(f"M1443|select|{r['seed']}|{r['turn']}".encode()).hexdigest())
    return selected


def root_world(view, lex, seed: int) -> Game:
    unseen = [Tile(str(t).upper(), str(t) == "?")
              for token, count in sorted(view.unseen.items()) for t in [token] for _ in range(int(count))]
    if len(unseen) != int(view.opponent_rack_size) + int(view.bag_count):
        raise RuntimeError("M1443 public unseen inventory mismatch")
    rng = random.Random(seed)
    rng.shuffle(unseen)
    g = Game(lex, seed=seed, endgame_mode=view.endgame_mode)
    g.board = view.board.copy()
    g.racks = [[], []]
    g.racks[view.player] = list(view.rack)
    g.racks[1-view.player] = unseen[:view.opponent_rack_size]
    g.bag = unseen[view.opponent_rack_size:]
    g.scores = list(view.scores)
    g.turn = int(view.player)
    g.consecutive_zeros = int(view.consecutive_zeros)
    g.assert_tile_invariant()
    return g


def continue_public(g: Game, lex) -> None:
    for _ in range(181):
        if g.over:
            return
        ranked = native_topk_static_equity(g.board, g.racks[g.turn], lex, k=1)
        if ranked:
            move = ranked[0][1]
        else:
            exchanges = generate_exchanges(g.racks[g.turn], len(g.bag))
            move = exchanges[0] if exchanges else pass_move()
        g.apply(move)
    raise RuntimeError("M1443 continuation exceeded 181 plies")


def mp_margin(g: Game, actor: int) -> tuple[float, int]:
    margin = int(g.scores[actor] - g.scores[1-actor])
    return (1.0 if margin > 0 else 0.5 if margin == 0 else 0.0), margin


def bootstrap(values: list[float]) -> list[float]:
    rng = random.Random(BOOT_SEED)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values) for _ in range(20_000))
    return [draws[499], draws[19_499]]


def run(smoke: bool) -> None:
    verify()
    torch.set_num_threads(1)
    model = OutcomeSpatialValueNet().cpu().eval()
    model.load_state_dict(torch.load(MODEL, map_location="cpu", weights_only=True)["state_dict"])
    lex = get_cached_lexicon(str(default_lexicon_path()))
    n_games = 3 if smoke else GAMES
    seed_start = 14439101 if smoke else START
    t0 = time.perf_counter()
    all_rows = []
    for seed in range(seed_start, seed_start+n_games):
        all_rows.extend(collect_public(seed, lex))
    selected = proposals(all_rows, model, lex)
    if smoke:
        selected = selected[:3]
        worlds = 1
        out_path = SMOKE
    else:
        if len(selected) < ROOTS:
            raise RuntimeError(f"only {len(selected)} distinct eligible roots from {GAMES} games")
        selected = selected[:ROOTS]
        worlds = WORLDS
        out_path = RESULT
    if out_path.exists():
        raise SystemExit(f"refusing to overwrite {out_path.name}")
    progress = PROGRESS.open("a" if not smoke else "w", encoding="utf-8", newline="\n")
    by_root = []
    try:
        for root_index, row in enumerate(selected):
            actor = row["actor"]
            paired = []
            for world_index in range(worlds):
                world_seed = int(hashlib.sha256(f"M1443|{row['seed']}|{row['turn']}|{world_index}".encode()).hexdigest()[:16], 16)
                base_start = root_world(row["view"], lex, world_seed)
                values = []
                for move in (row["victim"], row["proposal"]):
                    g = copy.deepcopy(base_start)
                    g.apply(move)
                    continue_public(g, lex)
                    values.append(mp_margin(g, actor))
                pair = {"base_mp": values[0][0], "proposal_mp": values[1][0],
                        "mp_delta": values[1][0]-values[0][0],
                        "spread_delta": values[1][1]-values[0][1]}
                paired.append(pair)
                progress.write(json.dumps({"root": root_index, "seed": row["seed"], "world": world_index,
                                           **pair}, allow_nan=False)+"\n")
                progress.flush()
            by_root.append({"seed": row["seed"], "turn": row["turn"], "equity_gap": row["equity_gap"],
                            "mp_delta": statistics.fmean(x["mp_delta"] for x in paired),
                            "spread_delta": statistics.fmean(x["spread_delta"] for x in paired),
                            "proposal_wins": sum(x["proposal_mp"] == 1.0 for x in paired),
                            "proposal_draws": sum(x["proposal_mp"] == 0.5 for x in paired),
                            "proposal_losses": sum(x["proposal_mp"] == 0.0 for x in paired),
                            "victim_wins": sum(x["base_mp"] == 1.0 for x in paired),
                            "victim_draws": sum(x["base_mp"] == 0.5 for x in paired),
                            "victim_losses": sum(x["base_mp"] == 0.0 for x in paired)})
    finally:
        progress.close()
    deltas = [r["mp_delta"] for r in by_root]
    spread = [r["spread_delta"] for r in by_root]
    result = {"experiment": "M1443", "stage": "smoke_complete" if smoke else "terminal_screen_complete",
              "games_generated": n_games, "roots": len(by_root), "worlds_per_root": worlds,
              "paired_continuations": len(by_root)*worlds,
              "mean_candidate_mp_delta": statistics.fmean(deltas) if deltas else None,
              "cluster_bootstrap_ci95_mp": bootstrap(deltas) if len(deltas) >= 2 else [None, None],
              "mean_spread_delta": statistics.fmean(spread) if spread else None,
              "cluster_bootstrap_ci95_spread": bootstrap(spread) if len(spread) >= 2 else [None, None],
              "mean_seconds_per_generated_game": (time.perf_counter()-t0)/n_games,
              "roots_detail": by_root, "historical_outcomes_or_hidden_tiles_read": False,
              "strength_inference_permitted": False}
    result["advance"] = (not smoke and result["mean_candidate_mp_delta"] >= 0.03
                         and result["cluster_bootstrap_ci95_mp"][0] > 0)
    out_path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "roots_detail"}, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    if args.freeze:
        freeze()
    else:
        run(args.smoke)
