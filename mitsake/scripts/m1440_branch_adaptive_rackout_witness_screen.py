"""M1440: exact bagless proof with a reply-specific own rackout witness."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_list_plays,
    native_topk_static_equity,
)

PREREG = EXP / "M1440_branch_adaptive_rackout_witness_preregistration.md"
M1438 = EXP / "M1438_results_v2.json"
M1439 = EXP / "M1439_results.json"
M1439_SMOKE = EXP / "M1439_smoke.json"
TURNS = EXP / "M1372_main.turns.jsonl"
PANEL = EXP / "M1372_main.panel.json"
FREEZE = EXP / "M1440_source_freeze.json"
SMOKE_OUT = EXP / "M1440_smoke.json"
RESULT = EXP / "M1440_results.json"
TIME_MS, SMOKE_N, MAIN_N = 250.0, 2, 15


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def helper():
    path = ROOT / "mitsake" / "scripts" / "m1438_bagzero_opponent_rackout_screen.py"
    spec = importlib.util.spec_from_file_location("m1438_public_state", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load M1438 public-state helpers")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


H = helper()


def paths() -> list[Path]:
    import scrabble_native

    return [PREREG, Path(__file__), M1438, M1439, M1439_SMOKE, TURNS, PANEL,
            default_lexicon_path(), ROOT / "mitsake" / "scrabble_engine" / "game.py",
            ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
            ROOT / "mitsake" / "scripts" / "m1438_bagzero_opponent_rackout_screen.py",
            Path(scrabble_native.__file__)]


def freeze() -> None:
    import subprocess

    data = {"experiment": "M1440", "stage": "frozen_before_smoke",
            "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                  cwd=ROOT, text=True).strip(),
            "sample": {"remaining_threat_roots": 17, "smoke": SMOKE_N, "main": MAIN_N},
            "per_root_wall_cap_ms": TIME_MS,
            "sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                       for p in paths()}}
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "files": len(data["sha256"]),
                      "git_head": data["git_head"]}, indent=2))


def verify_freeze() -> None:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    current = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
               for p in paths()}
    if current != data["sha256"]:
        raise RuntimeError("M1440 frozen input/source hash mismatch")


def sample() -> list[tuple[dict, dict]]:
    threats = json.loads(M1438.read_text(encoding="utf-8"))["records"]
    keys = {(int(r["seed"]), int(r["game_index"]), int(r["turn_index"]))
            for r in threats if r.get("opponent_win_certificate")}
    used = json.loads(M1439.read_text(encoding="utf-8"))["records"]
    used += json.loads(M1439_SMOKE.read_text(encoding="utf-8"))["records"]
    used_keys = {(int(r["seed"]), int(r["game_index"]), int(r["turn_index"])) for r in used}
    keys -= used_keys
    rows = {}
    with TURNS.open(encoding="utf-8-sig") as f:
        for line in f:
            row = json.loads(line)
            key = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
            if key in keys and row.get("agent_id") == "search":
                rows[key] = row
    ordered = sorted(keys, key=lambda k: hashlib.sha256(
        f"M1440|root|{k[0]}|{k[1]}|{k[2]}".encode()).hexdigest())
    if len(ordered) != 17:
        raise RuntimeError(f"expected 17 disjoint threat roots, found {len(ordered)}")
    return [(rows[k], {"seed": k[0], "game_index": k[1], "turn_index": k[2]})
            for k in ordered]


def clone(game, lex):
    from scrabble_engine.game import Game

    return Game.from_dict(game.to_dict(), lex)


def inspect(row: dict, root_id: dict, lex) -> dict:
    game, _ = H.public_game(row, lex)
    production = H.logged_move(game, row, lex)
    player = game.turn
    ranked = native_topk_static_equity(game.board, game.racks[player], lex, k=4)
    candidates = [m for _, m in ranked]
    ids = {notation(game.board, m) for m in candidates}
    production_id = notation(game.board, production) if production.kind == "play" else "pass"
    if production_id not in ids:
        candidates.append(production)
    started = time.perf_counter()
    deadline = started + TIME_MS / 1000.0
    stats = {"candidate_actions": 0, "direct_terminal_actions_skipped": 0,
             "opponent_replies": 0, "replies_with_winning_rackout": 0,
             "root_rackout_moves_tested": 0}
    certificate = False
    timed_out = False
    for candidate in candidates:
        if time.perf_counter() >= deadline:
            timed_out = True
            break
        stats["candidate_actions"] += 1
        after_root = clone(game, lex)
        after_root.apply(candidate)
        if after_root.over:
            stats["direct_terminal_actions_skipped"] += 1
            continue
        opponent_actions = native_list_plays(after_root.board, after_root.racks[1 - player], lex)
        opponent_actions.append(pass_move())
        candidate_safe = True
        for reply in opponent_actions:
            if time.perf_counter() >= deadline:
                timed_out = True
                candidate_safe = False
                break
            branch = clone(after_root, lex)
            branch.apply(reply)
            stats["opponent_replies"] += 1
            if branch.over:
                if branch.scores[player] > branch.scores[1 - player]:
                    stats["replies_with_winning_rackout"] += 1
                    continue
                candidate_safe = False
                break
            rack = branch.racks[player]
            rackouts = [m for m in native_list_plays(branch.board, rack, lex)
                        if len(m.placements) == len(rack)]
            branch_won = False
            for own_reply in rackouts:
                if time.perf_counter() >= deadline:
                    timed_out = True
                    candidate_safe = False
                    break
                stats["root_rackout_moves_tested"] += 1
                terminal = clone(branch, lex)
                terminal.apply(own_reply)
                if terminal.over and terminal.scores[player] > terminal.scores[1 - player]:
                    branch_won = True
                    stats["replies_with_winning_rackout"] += 1
                    break
            if timed_out or not branch_won:
                candidate_safe = False
                break
        if timed_out:
            break
        if candidate_safe:
            certificate = True
            break
    return {**root_id, "certificate": certificate, "timed_out": timed_out,
            "wall_ms": (time.perf_counter() - started) * 1000.0, **stats}


def run(stage: str) -> None:
    verify_freeze()
    all_roots = sample()
    chosen = all_roots[:SMOKE_N] if stage == "smoke" else all_roots[SMOKE_N:]
    lp = default_lexicon_path()
    lex = Lexicon(lp.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lp))
    records = []
    for i, (row, rid) in enumerate(chosen, 1):
        rec = inspect(row, rid, lex)
        records.append(rec)
        print(json.dumps({"stage": stage, "done": i, "total": len(chosen),
                          "certificate": rec["certificate"], "timed_out": rec["timed_out"],
                          "wall_ms": round(rec["wall_ms"], 2)}), flush=True)
    out = SMOKE_OUT if stage == "smoke" else RESULT
    if stage == "smoke":
        out.write_text(json.dumps({"experiment": "M1440", "stage": stage,
                                   "records": records}, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {out}", flush=True)
        return
    summary = {"experiment": "M1440", "stage": "main_complete", "roots": len(records),
               "certificates": sum(bool(r["certificate"]) for r in records),
               "timed_out_roots": sum(bool(r["timed_out"]) for r in records),
               "median_wall_ms": statistics.median(r["wall_ms"] for r in records),
               "p95_wall_ms": sorted(r["wall_ms"] for r in records)[int(.95 * (len(records) - 1))],
               "totals": {k: sum(int(r[k]) for r in records) for k in
                          ("candidate_actions", "direct_terminal_actions_skipped", "opponent_replies",
                           "replies_with_winning_rackout", "root_rackout_moves_tested")},
               "input_sha256": {p.name: sha(p) for p in (M1438, M1439, M1439_SMOKE, TURNS, PANEL)},
               "game_outcomes_read": False, "strength_inference_permitted": False,
               "records": records}
    RESULT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--freeze", action="store_true")
    group.add_argument("--smoke", action="store_true")
    group.add_argument("--main", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        freeze()
    else:
        run("smoke" if args.smoke else "main")


if __name__ == "__main__":
    main()
