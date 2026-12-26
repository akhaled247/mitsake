"""M1441: public pre-endgame action pairs with real tile flow to exact W/D/L."""
from __future__ import annotations

import copy
import hashlib
import json
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import notation, pass_move
from scrabble_engine.native_bridge import native_list_plays, native_solve_endgame_outcome_bounded, native_topk_static_equity
from scrabble_engine.tiles import Tile
import scrabble_native

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL = EXP / "M1372_main.panel.json"
TURNS = EXP / "M1372_main.turns.jsonl"
EXCLUDED = EXP / "M1435_results.json"
PREREG = EXP / "M1441_tile_flow_exact_boundary_preregistration.md"
FREEZE = EXP / "M1441_source_freeze.json"
SMOKE = EXP / "M1441_smoke.json"
PROGRESS = EXP / "M1441_progress.jsonl"
RESULT = EXP / "M1441_results.json"
PROOF_MS = 250
WORLDS = 8
SMOKE_N = 2
MAIN_N = 12
MAX_RACK_TILES = 14


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_paths() -> list[Path]:
    return [PREREG, EXP / "M1441_amendment01.md", Path(__file__), PANEL, TURNS, EXCLUDED, default_lexicon_path(),
            ROOT / "mitsake" / "scrabble_engine" / "game.py",
            ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
            Path(scrabble_native.__file__).resolve()]


def freeze() -> None:
    paths = frozen_paths()
    data = {"experiment": "M1441", "stage": "frozen_before_smoke",
            "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            "sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in paths}}
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "files": len(paths), "git_head": data["git_head"]}))


def verify() -> None:
    expected = json.loads(FREEZE.read_text(encoding="utf-8"))["sha256"]
    actual = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p) for p in frozen_paths()}
    if actual != expected:
        raise RuntimeError("M1441 frozen input/source/native hash changed")


def board_from(tokens) -> Board:
    b = Board()
    for r, row in enumerate(tokens):
        for c, token in enumerate(row):
            if token is not None:
                s = str(token)
                b.place(r, c, Tile(s.upper(), s.islower()))
    return b


def load_roots(lex: Lexicon) -> list[dict]:
    panel = json.loads(PANEL.read_text(encoding="utf-8-sig"))
    clusters = {int(g["index"]): int(g["pairing_key"]) for g in panel["games_detail"]}
    prior = json.loads(EXCLUDED.read_text(encoding="utf-8"))
    excluded = {(int(r["seed"]), int(r["game_index"]), int(r["turn_index"])) for r in prior["records"]}
    candidates = []
    for line in TURNS.open(encoding="utf-8-sig"):
        row = json.loads(line)
        if (row.get("agent_id") != "search" or row.get("move_kind") != "play"
                or not 2 <= int(row.get("bag_count_before", -1)) <= 6):
            continue
        key = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
        if key in excluded:
            continue
        cluster = clusters[int(row["game_index"])]
        priority = hashlib.sha256(("M1441|" + ":".join(map(str, key))).encode()).hexdigest()
        candidates.append((priority, cluster, row))
    candidates.sort(key=lambda x: x[0])
    roots, seen = [], set()
    for priority, cluster, row in candidates:
        if cluster in seen:
            continue
        v = row["public_view_before"]
        b = board_from(v["board"])
        rack = [Tile(str(t).upper(), str(t) == "?") for t in v["rack"]]
        legal = native_list_plays(b, rack, lex)
        baseline = next((m for m in legal if notation(b, m) == row["move_notation"]), None)
        if baseline is None:
            raise RuntimeError("logged public action failed legal replay")
        ranked = native_topk_static_equity(b, rack, lex, k=6)
        alternative = next((m for _, m in ranked if notation(b, m) != notation(b, baseline)), None)
        if alternative is None:
            continue
        unseen = [str(t) for t, n in sorted(v["unseen"].items()) for _ in range(int(n))]
        if len(unseen) != int(v["opponent_rack_size"]) + int(v["bag_count"]):
            raise RuntimeError("public unseen tile count mismatch")
        roots.append({"priority": priority, "row": row, "baseline": baseline, "alternative": alternative})
        seen.add(cluster)
        if len(roots) == SMOKE_N + MAIN_N:
            break
    if len(roots) != SMOKE_N + MAIN_N:
        raise RuntimeError(f"only {len(roots)} eligible disjoint roots")
    return roots


def public_world(row: dict, lex: Lexicon, world_seed: int) -> Game:
    v = row["public_view_before"]
    unseen = [Tile(str(t).upper(), str(t) == "?") for token, n in sorted(v["unseen"].items()) for t in [token] for _ in range(int(n))]
    rng = random.Random(world_seed)
    rng.shuffle(unseen)
    opp_n = int(v["opponent_rack_size"])
    player = int(v["player"])
    g = Game(lex, seed=world_seed, endgame_mode=str(v.get("endgame_mode", "wespa_double")))
    g.board = board_from(v["board"])
    g.racks = [[], []]
    g.racks[player] = [Tile(str(t).upper(), str(t) == "?") for t in v["rack"]]
    g.racks[1-player] = unseen[:opp_n]
    g.bag = unseen[opp_n:]
    g.scores = [int(x) for x in v["scores"]]
    g.turn = player
    g.consecutive_zeros = int(v["consecutive_zeros"])
    g.assert_tile_invariant()
    return g


def continuation(g: Game, lex: Lexicon) -> None:
    while not g.over and g.bag:
        # The chooser receives only its public rack and board; no sampled split.
        ranked = native_topk_static_equity(g.board, g.racks[g.turn], lex, k=1)
        g.apply(ranked[0][1] if ranked else pass_move())


def value(g: Game, actor: int) -> tuple[float | None, str, int, float]:
    if g.over:
        margin = g.scores[actor] - g.scores[1-actor]
        return (1.0 if margin > 0 else 0.5 if margin == 0 else 0.0), "terminal", 0, 0.0
    if g.bag:
        raise RuntimeError("continuation stopped before bag empty")
    start = time.perf_counter()
    category, _, complete, nodes, elapsed = native_solve_endgame_outcome_bounded(
        g, time_budget_ms=PROOF_MS, root_player=g.turn, max_rack_tiles=MAX_RACK_TILES)
    if not complete:
        return None, "unknown", int(nodes), max(float(elapsed), (time.perf_counter()-start)*1000)
    category_for_actor = int(category) if g.turn == actor else -int(category)
    mp = 1.0 if category_for_actor > 0 else 0.5 if category_for_actor == 0 else 0.0
    return mp, "exact", int(nodes), max(float(elapsed), (time.perf_counter()-start)*1000)


def run(main: bool) -> None:
    verify()
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    roots = load_roots(lex)
    chosen = roots[SMOKE_N:] if main else roots[:SMOKE_N]
    rows, reached, resolved = [], 0, 0
    out_path = RESULT if main else SMOKE
    progress = PROGRESS.open("a" if main else "w", encoding="utf-8", newline="\n")
    try:
        for root_i, root in enumerate(chosen):
            row = root["row"]
            actor = int(row["player"])
            root_pairs = []
            for world_i in range(WORLDS):
                world_seed = int(hashlib.sha256(f"M1441|{root['priority']}|{world_i}".encode()).hexdigest()[:16], 16)
                start = public_world(row, lex, world_seed)
                vals = []
                for label, action in (("base", root["baseline"]), ("alt", root["alternative"])):
                    g = copy.deepcopy(start)
                    g.apply(action)
                    if g.over:
                        reached += 1
                    else:
                        continuation(g, lex)
                        reached += 1
                    v, how, nodes, ms = value(g, actor)
                    vals.append({"mp": v, "how": how, "nodes": nodes, "proof_ms": ms})
                pair_complete = vals[0]["mp"] is not None and vals[1]["mp"] is not None
                if pair_complete:
                    resolved += 1
                root_pairs.append({"base": vals[0], "alt": vals[1], "complete_pair": pair_complete})
                record = {"experiment": "M1441", "stage": "main" if main else "smoke",
                          "root": root_i, "world": world_i, "complete_pair": pair_complete,
                          "base_how": vals[0]["how"], "alt_how": vals[1]["how"]}
                progress.write(json.dumps(record) + "\n")
                progress.flush()
            rows.append({"seed": int(row["seed"]), "game_index": int(row["game_index"]),
                         "turn_index": int(row["turn_index"]), "bag": int(row["bag_count_before"]),
                         "pairs": root_pairs})
            print(json.dumps({"root": root_i, "complete_pairs": sum(p["complete_pair"] for p in root_pairs)}), flush=True)
    finally:
        progress.close()
    changed_roots = sum(any(p["complete_pair"] and p["base"]["mp"] != p["alt"]["mp"] for p in r["pairs"]) for r in rows)
    known_delta = sum(p["alt"]["mp"] - p["base"]["mp"] for r in rows for p in r["pairs"] if p["complete_pair"])
    unknown_pairs = len(rows)*WORLDS - resolved
    payload = {"experiment": "M1441", "stage": "main_complete" if main else "smoke_complete",
               "roots": len(rows), "worlds_per_root": WORLDS, "branch_pair_count": len(rows)*WORLDS,
               "branch_solver_boundary_reached": reached, "complete_pairs": resolved,
               "roots_with_resolved_wdl_action_difference": changed_roots,
               "resolved_pair_mean_mp_delta_alt_minus_base": known_delta/resolved if resolved else None,
               "conservative_all_pair_mp_delta_bounds": [(known_delta-unknown_pairs)/(len(rows)*WORLDS),
                                                         (known_delta+unknown_pairs)/(len(rows)*WORLDS)] if rows else [None, None],
               "records": rows, "historical_outcomes_read": False,
               "strength_inference_permitted": False}
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--main", action="store_true")
    args = ap.parse_args()
    if args.freeze:
        freeze()
    elif args.smoke or args.main:
        run(args.main)
    else:
        ap.error("choose --freeze, --smoke, or --main")
