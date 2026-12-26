"""M1439: bounded sound fixed-rackout-witness proof preflight."""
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

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.moves import notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_list_plays,
    native_topk_static_equity,
)

PREREG = EXP / "M1439_persistent_rackout_witness_preregistration.md"
M1438 = EXP / "M1438_results_v2.json"
M1372_TURNS = EXP / "M1372_main.turns.jsonl"
M1372_PANEL = EXP / "M1372_main.panel.json"
FREEZE = EXP / "M1439_source_freeze.json"
SMOKE_OUT = EXP / "M1439_smoke.json"
MAIN_OUT = EXP / "M1439_results.json"
LIMIT_MS, SMOKE_N, MAIN_N = 250.0, 3, 20


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def m1438_module():
    path = ROOT / "mitsake" / "scripts" / "m1438_bagzero_opponent_rackout_screen.py"
    spec = importlib.util.spec_from_file_location("m1438_shared_helpers", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load M1438 public-state helpers")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


M1438_HELPERS = m1438_module()


def freeze_paths() -> list[Path]:
    import scrabble_native

    return [PREREG, Path(__file__), M1438, M1372_TURNS, M1372_PANEL,
            default_lexicon_path(), ROOT / "mitsake" / "scrabble_engine" / "game.py",
            ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
            ROOT / "mitsake" / "scripts" / "m1438_bagzero_opponent_rackout_screen.py",
            Path(scrabble_native.__file__)]


def freeze() -> None:
    import subprocess

    data = {"experiment": "M1439", "stage": "frozen_before_smoke",
            "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                  cwd=ROOT, text=True).strip(),
            "sample": {"threat_roots": 23, "smoke": SMOKE_N, "main": MAIN_N,
                       "hash_ordered": True},
            "per_root_wall_cap_ms": LIMIT_MS,
            "sha256": {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
                       for p in freeze_paths()}}
    FREEZE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": data["stage"], "files": len(data["sha256"]),
                      "git_head": data["git_head"]}, indent=2))


def verify_freeze() -> None:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    actual = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p): sha(p)
              for p in freeze_paths()}
    if actual != frozen["sha256"]:
        raise RuntimeError("M1439 source/data freeze mismatch")


def selected_roots() -> list[tuple[dict, dict]]:
    result = json.loads(M1438.read_text(encoding="utf-8"))
    if result.get("stage") != "main_complete":
        raise RuntimeError("M1438 is not complete")
    threat_keys = {
        (int(r["seed"]), int(r["game_index"]), int(r["turn_index"]))
        for r in result["records"] if r.get("opponent_win_certificate")
    }
    rows_by_key = {}
    with M1372_TURNS.open(encoding="utf-8-sig") as stream:
        for line in stream:
            row = json.loads(line)
            key = (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
            if row.get("agent_id") == "search" and key in threat_keys:
                rows_by_key[key] = row
    baseline = {
        (int(r["seed"]), int(r["game_index"]), int(r["turn_index"])): bool(r["root_proof_complete"])
        for r in result["records"] if r.get("opponent_win_certificate")
    }
    ordered = sorted(threat_keys, key=lambda x: hashlib.sha256(
        f"M1439|root|{x[0]}|{x[1]}|{x[2]}".encode()).hexdigest())
    if len(ordered) < SMOKE_N + MAIN_N:
        raise RuntimeError("not enough M1438 public threat roots")
    return [(rows_by_key[k], {"seed": k[0], "game_index": k[1], "turn_index": k[2],
                              "m1438_root_proof_complete": baseline[k]})
            for k in ordered[:SMOKE_N + MAIN_N]]


def clone(game: Game, lex: Lexicon) -> Game:
    return Game.from_dict(game.to_dict(), lex)


def winning_fixed_rackout(game: Game, player: int) -> bool:
    return game.over and game.scores[player] > game.scores[1 - player]


def check_witness(after_root: Game, player: int, witness, opponent_actions: list,
                  lex: Lexicon, deadline: float, counters: dict) -> tuple[bool, bool]:
    for reply in opponent_actions:
        if time.perf_counter() >= deadline:
            return False, True
        branch = clone(after_root, lex)
        try:
            branch.apply(reply)
        except Exception as exc:
            raise RuntimeError("native opponent action failed Game.apply") from exc
        counters["opponent_replies_checked"] += 1
        if branch.over:
            if not winning_fixed_rackout(branch, player):
                return False, False
            continue
        try:
            branch.apply(witness)
        except Exception:
            return False, False
        counters["witness_applications"] += 1
        if not winning_fixed_rackout(branch, player):
            return False, False
    return True, False


def inspect(row: dict, baseline: dict, lex) -> dict:
    game, _ = M1438_HELPERS.public_game(row, lex)
    production = M1438_HELPERS.logged_move(game, row, lex)
    player = game.turn
    ranked = native_topk_static_equity(game.board, game.racks[player], lex, k=4)
    candidates = [m for _, m in ranked]
    ids = {notation(game.board, m) for m in candidates}
    production_id = notation(game.board, production) if production.kind == "play" else "pass"
    if production_id not in ids:
        candidates.append(production)
    # Keep one shared 250 ms root budget; an incomplete certificate remains unknown.
    started = time.perf_counter()
    deadline = started + LIMIT_MS / 1000.0
    counters = {"root_candidates": 0, "rackout_witnesses": 0,
                "opponent_replies_checked": 0, "witness_applications": 0}
    certificate = False
    timed_out = False
    terminal_root_candidates = 0
    for candidate in candidates:
        if time.perf_counter() >= deadline:
            timed_out = True
            break
        counters["root_candidates"] += 1
        after_root = clone(game, lex)
        after_root.apply(candidate)
        if after_root.over:
            terminal_root_candidates += 1
            continue  # Direct self-rackout is M1420's already-tested mechanism.
        own_rack = after_root.racks[player]
        witnesses = [m for m in native_list_plays(after_root.board, own_rack, lex)
                     if len(m.placements) == len(own_rack)]
        counters["rackout_witnesses"] += len(witnesses)
        if not witnesses:
            continue
        opp = 1 - player
        opponent_actions = native_list_plays(after_root.board, after_root.racks[opp], lex)
        opponent_actions.append(pass_move())
        if time.perf_counter() >= deadline:
            timed_out = True
            break
        for witness in witnesses:
            if time.perf_counter() >= deadline:
                timed_out = True
                break
            found, timeout = check_witness(after_root, player, witness,
                                           opponent_actions, lex, deadline, counters)
            if timeout:
                timed_out = True
                break
            if found:
                certificate = True
                break
        if certificate or timed_out:
            break
    wall_ms = (time.perf_counter() - started) * 1000
    return {**baseline, "combined_rack_tiles": sum(map(len, game.racks)),
            "m1438_root_proof_complete": baseline["m1438_root_proof_complete"],
            "certificate": certificate, "timed_out": timed_out,
            "direct_terminal_root_candidates_excluded": terminal_root_candidates,
            "wall_ms": wall_ms, **counters}


def run(stage: str) -> None:
    verify_freeze()
    lex_path = default_lexicon_path()
    from scrabble_engine.lexicon import Lexicon

    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(lex_path))
    roots = selected_roots()
    selected = roots[:SMOKE_N] if stage == "smoke" else roots[SMOKE_N:]
    records = []
    for i, (row, base) in enumerate(selected, 1):
        record = inspect(row, base, lex)
        records.append(record)
        print(json.dumps({"stage": stage, "done": i, "total": len(selected),
                          "certificate": record["certificate"],
                          "timed_out": record["timed_out"],
                          "wall_ms": round(record["wall_ms"], 2)}), flush=True)
    out = SMOKE_OUT if stage == "smoke" else MAIN_OUT
    if stage == "smoke":
        out.write_text(json.dumps({"experiment": "M1439", "stage": stage,
                                   "records": records}, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {out}", flush=True)
        return
    summary = {
        "experiment": "M1439", "stage": "main_complete", "roots": len(records),
        "certificates": sum(bool(r["certificate"]) for r in records),
        "timed_out_roots": sum(bool(r["timed_out"]) for r in records),
        "m1438_root_proofs_complete": sum(bool(r["m1438_root_proof_complete"]) for r in records),
        "median_wall_ms": statistics.median(r["wall_ms"] for r in records),
        "p95_wall_ms": sorted(r["wall_ms"] for r in records)[int(.95 * (len(records) - 1))],
        "totals": {k: sum(int(r[k]) for r in records) for k in
                   ("root_candidates", "rackout_witnesses", "opponent_replies_checked", "witness_applications")},
        "source_inputs_sha256": {p.name: sha(p) for p in (M1438, M1372_TURNS, M1372_PANEL)},
        "game_outcomes_read": False, "strength_inference_permitted": False,
        "records": records,
    }
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--freeze", action="store_true")
    modes.add_argument("--smoke", action="store_true")
    modes.add_argument("--main", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        freeze()
    else:
        run("smoke" if args.smoke else "main")


if __name__ == "__main__":
    main()
