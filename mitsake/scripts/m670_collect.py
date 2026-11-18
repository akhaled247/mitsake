"""M670 fresh cohort and bounded exact-fallback diagnostic."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import _fallback_exchange
from scrabble_engine.endgame import _clone_for_search, _utility
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays_best, notation
from scrabble_engine.native_bridge import native_solve_exact_bounded, native_solve_exact_bounded_diagnostic

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXP / "M-670_data"
SOURCE_FREEZE = EXP / "M-670_source_freeze.json"
COHORT_FREEZE = DATA / "cohort_freeze.json"
PROGRAM_FREEZE = EXP / "M-669_data" / "program_freeze.json"
SEEDS = range(67010001, 67010201)
SPLIT = 67010101
BUDGETS = (1200, 6000)
MAX_TILES = 10
ORACLE_MS = 60000
LABEL_CAP = 7200
FROZEN_PROGRAM = ["sub", "move_score", ["add", ["add", ["div", "leave_tile_points", "leave_count"], "leave_tile_points"], "leave_tile_points"]]


class FastScoreAgent:
    def choose(self, view):
        result = generate_plays_best(view.board, view.rack, view.lexicon)
        return result.best if result.best is not None else _fallback_exchange(view)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")), encoding="utf-8")


def verify_sources() -> None:
    freeze = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["source_sha256"].items():
        if sha(ROOT / relative) != expected:
            raise RuntimeError(f"M670 source mismatch: {relative}")
    program = json.loads(PROGRAM_FREEZE.read_text(encoding="utf-8-sig"))
    recorded = program.pop("program_freeze_sha256", None)
    canonical = json.dumps(program, sort_keys=True, separators=(",", ":")).encode()
    if recorded != hashlib.sha256(canonical).hexdigest() or program["qd_winner"]["program"] != FROZEN_PROGRAM:
        raise RuntimeError("M670 frozen M669 candidate mismatch")


def collect() -> None:
    verify_sources()
    started = time.monotonic()
    lex = load_wordlist(default_lexicon_path())
    rows = []
    for i, seed in enumerate(SEEDS):
        game = Game.new(lex, seed=seed)
        agents = (FastScoreAgent(), FastScoreAgent())
        root = None
        while not game.over:
            total = len(game.racks[0]) + len(game.racks[1])
            if root is None and not game.bag and 7 <= total <= 10:
                game.assert_tile_invariant()
                root = game.to_dict()
                root["history"] = []
            game.apply(agents[game.turn].choose(game.public_view()))
        if root is not None:
            rows.append({"seed": seed, "split": "development" if seed < SPLIT else "heldout", "state": root})
        if (i + 1) % 10 == 0:
            print(f"M670 collection {i+1}/200; eligible={len(rows)}; {time.monotonic()-started:.1f}s", flush=True)
        if time.monotonic() - started > 600:
            raise TimeoutError("M670 collection exceeded 600 seconds")
    for split in ("development", "heldout"):
        write_json(DATA / f"{split}_positions.json", [r for r in rows if r["split"] == split])
    manifest = {
        "experiment": "M670", "seed_range": [SEEDS.start, SEEDS.stop - 1],
        "development_games": sum(r["split"] == "development" for r in rows),
        "heldout_games": sum(r["split"] == "heldout" for r in rows),
        "lexicon_sha256": sha(default_lexicon_path()), "elapsed_seconds": time.monotonic() - started,
    }
    for split in ("development", "heldout"):
        manifest[f"{split}_positions_sha256"] = sha(DATA / f"{split}_positions.json")
    write_json(DATA / "collection_manifest.json", manifest)
    print(json.dumps(manifest, indent=2))


def freeze_cohort() -> None:
    verify_sources()
    names = ("collection_manifest.json", "development_positions.json", "heldout_positions.json")
    write_json(COHORT_FREEZE, {
        "experiment": "M670", "files_sha256": {n: sha(DATA / n) for n in names},
        "program_freeze_sha256": sha(PROGRAM_FREEZE),
    })


def verify_cohort() -> None:
    cohort = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    for name, expected in cohort["files_sha256"].items():
        if sha(DATA / name) != expected:
            raise RuntimeError(f"M670 cohort mismatch: {name}")
    if cohort["program_freeze_sha256"] != sha(PROGRAM_FREEZE):
        raise RuntimeError("M670 candidate freeze mismatch")


def key(move):
    return move.kind, tuple(move.placements)


def python_exact_crosscheck(state: dict) -> int | None:
    source = "import json,sys; from scrabble_engine.game import Game; from scrabble_engine.lexicon import default_lexicon_path,load_wordlist; from scrabble_engine.endgame import solve_exact; g=Game.from_dict(json.load(sys.stdin),load_wordlist(default_lexicon_path())); r=solve_exact(g,root_player=g.turn,tile_threshold=10); print(json.dumps({'score_diff':r.score_diff}))"
    try:
        process = subprocess.run(
            [sys.executable, "-c", source], input=json.dumps(state),
            cwd=ROOT / "mitsake", capture_output=True, text=True,
            timeout=ORACLE_MS / 1000,
        )
    except subprocess.TimeoutExpired:
        return None
    if process.returncode != 0:
        raise RuntimeError(f"M670 independent Python exact solver failed: {process.stderr[-1000:]}")
    return int(json.loads(process.stdout.strip().splitlines()[-1])["score_diff"])


def label(split: str) -> None:
    verify_sources()
    verify_cohort()
    if split == "heldout":
        dev_path = DATA / "development_labels.json"
        gate_path = DATA / "development_gate_freeze.json"
        if not dev_path.is_file() or not gate_path.is_file():
            raise RuntimeError("M670 development feasibility must be frozen before held-out labels")
        gate = json.loads(gate_path.read_text(encoding="utf-8"))
        if gate["labels_sha256"] != sha(dev_path) or gate["eligible_groups"] < 25:
            raise RuntimeError("M670 development feasibility gate failed or changed")
    games = json.loads((DATA / f"{split}_positions.json").read_text(encoding="utf-8"))
    lex = load_wordlist(default_lexicon_path())
    started, rows, crosschecks = time.monotonic(), [], []
    progress = (DATA / f"{split}_label_progress.jsonl").open("w", encoding="utf-8")
    for item in games:
        game = Game.from_dict(item["state"], lex)
        game.assert_tile_invariant()
        if game.bag or not 7 <= sum(map(len, game.racks)) <= 10:
            raise ValueError("M670 state outside frozen bag/rack scope")
        budgets = {}
        for budget in BUDGETS:
            arms = {}
            for name, policy in (("control", 0), ("treatment", 1)):
                result, complete, elapsed, stats = native_solve_exact_bounded_diagnostic(
                    game, time_budget_ms=budget, root_player=game.turn,
                    max_rack_tiles=MAX_TILES, preserve_completed_root_action=True,
                    root_order=0, internal_order=0, fallback_policy=policy,
                )
                arms[name] = {
                    "complete": complete, "elapsed_ms": elapsed, "nodes": result.nodes,
                    "completed_root_actions": stats["completed_root_actions"],
                    "move": result.move,
                }
            budgets[str(budget)] = arms
        eligible_budgets = [b for b in BUDGETS if all(
            not budgets[str(b)][arm]["complete"] and budgets[str(b)][arm]["completed_root_actions"] == 0
            for arm in ("control", "treatment"))]
        exact = None
        if eligible_budgets:
            root_result, root_complete, root_ms = native_solve_exact_bounded(
                game, time_budget_ms=ORACLE_MS, root_player=game.turn,
                max_rack_tiles=MAX_TILES, preserve_completed_root_action=True,
            )
            exact = {"complete": root_complete, "elapsed_ms": root_ms,
                     "best_value": root_result.score_diff if root_complete else None}
            if root_complete:
                if split == "development" and len(crosschecks) < 5:
                    independent_value = python_exact_crosscheck(item["state"])
                    if independent_value is not None and independent_value != root_result.score_diff:
                        raise AssertionError(f"M670 Python/native exact mismatch at seed {item['seed']}")
                    crosschecks.append({"seed": item["seed"], "python_value": independent_value,
                                        "status": "timeout" if independent_value is None else "matched"})
                actions = {key(budgets[str(b)][arm]["move"]): budgets[str(b)][arm]["move"]
                           for b in eligible_budgets for arm in ("control", "treatment")}
                action_values = {}
                for action_key, move in actions.items():
                    child = _clone_for_search(game)
                    child.apply(move)
                    if child.over:
                        value = _utility(child, game.turn)
                    else:
                        child_result, child_complete, _ = native_solve_exact_bounded(
                            child, time_budget_ms=ORACLE_MS, root_player=game.turn,
                            max_rack_tiles=MAX_TILES, preserve_completed_root_action=True,
                        )
                        if not child_complete:
                            raise TimeoutError("M670 child exact oracle exceeded 60 seconds")
                        value = child_result.score_diff
                    action_values[repr(action_key)] = value
                for budget in eligible_budgets:
                    arms = budgets[str(budget)]
                    for name in ("control", "treatment"):
                        value = action_values[repr(key(arms[name]["move"]))]
                        arms[name]["exact_action_value"] = value
                        arms[name]["regret"] = root_result.score_diff - value
        for arms in budgets.values():
            for arm in arms.values():
                move = arm.pop("move")
                arm["move"] = {
                    "kind": move.kind,
                    "placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
                    "notation": notation(game.board, move),
                }
        rows.append({"seed": item["seed"], "budgets": budgets, "exact_root": exact})
        progress.write(json.dumps(rows[-1], sort_keys=True, separators=(",", ":")) + "\n")
        progress.flush()
        if time.monotonic() - started > LABEL_CAP:
            raise TimeoutError(f"M670 {split} label cap exceeded")
        if len(rows) % 5 == 0:
            print(f"M670 {split} labeled {len(rows)}/{len(games)} in {time.monotonic()-started:.1f}s", flush=True)
    progress.close()
    out = DATA / f"{split}_labels.json"
    write_json(out, rows)
    eligible = sum(r["budgets"]["1200"]["control"].get("regret") is not None for r in rows)
    summary = {"split": split, "positions": len(rows), "primary_eligible": eligible,
                      "python_oracle_crosscheck_seeds": crosschecks,
                      "sha256": sha(out), "elapsed_seconds": time.monotonic()-started}
    write_json(DATA / f"{split}_label_manifest.json", summary)
    print(json.dumps(summary, indent=2))


def freeze_development() -> None:
    verify_sources()
    verify_cohort()
    path = DATA / "development_labels.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    eligible = sum(r["budgets"]["1200"]["control"].get("regret") is not None for r in rows)
    if eligible < 25:
        raise RuntimeError("M670 development timeout/oracle overlap <25 games")
    write_json(DATA / "development_gate_freeze.json", {"labels_sha256": sha(path), "eligible_groups": eligible})


def score() -> None:
    verify_sources()
    verify_cohort()
    path = DATA / "heldout_labels.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    primary_rows = [r for r in rows if "regret" in r["budgets"]["1200"]["control"]]
    pairs = [(r["budgets"]["1200"]["control"]["regret"], r["budgets"]["1200"]["treatment"]["regret"])
             for r in primary_rows]
    if len(pairs) < 25:
        raise RuntimeError("M670 held-out timeout/oracle overlap <25 groups")
    differences = [c - t for c, t in pairs]
    rng = np.random.Generator(np.random.PCG64(6705001))
    boots = sorted(float(np.mean(rng.choice(differences, len(differences), replace=True))) for _ in range(10_000))
    phases = {}
    for phase in ("movegen", "first_root"):
        subset = []
        for row in primary_rows:
            stats = row["budgets"]["1200"]["control"]
            current = "movegen" if stats["deadline_movegen_interruptions"] else "first_root"
            if current == phase:
                subset.append((stats["regret"], row["budgets"]["1200"]["treatment"]["regret"]))
        if len(subset) >= 10:
            phases[phase] = {"groups": len(subset), "control_regret": float(np.mean([x[0] for x in subset])),
                             "treatment_regret": float(np.mean([x[1] for x in subset])),
                             "improvement": float(np.mean([x[0]-x[1] for x in subset]))}
    secondary_rows = [r for r in rows if "regret" in r["budgets"]["6000"]["control"]]
    secondary = {"eligible_groups": len(secondary_rows),
                 "incomplete_rate_control": float(np.mean([not r["budgets"]["6000"]["control"]["complete"] for r in rows])),
                 "incomplete_rate_treatment": float(np.mean([not r["budgets"]["6000"]["treatment"]["complete"] for r in rows]))}
    if secondary_rows:
        secondary["control_regret"] = float(np.mean([r["budgets"]["6000"]["control"]["regret"] for r in secondary_rows]))
        secondary["treatment_regret"] = float(np.mean([r["budgets"]["6000"]["treatment"]["regret"] for r in secondary_rows]))
        secondary["improvement"] = secondary["control_regret"] - secondary["treatment_regret"]
    phase_gate = all(v["improvement"] >= -1.0 for v in phases.values())
    result = {"experiment": "M670", "groups": len(pairs), "control_regret": float(np.mean([x[0] for x in pairs])),
              "treatment_regret": float(np.mean([x[1] for x in pairs])),
              "improvement": float(np.mean(differences)), "ci95": [boots[249], boots[9749]],
              "phase_strata": phases, "phase_guard_passed": phase_gate,
              "six_second_descriptive": secondary,
              "advancement_gate_passed": float(np.mean(differences)) >= 2.0 and boots[249] > 0 and phase_gate,
              "heldout_labels_sha256": sha(path)}
    write_json(DATA / "heldout_results.json", result)
    print(json.dumps(result, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("collect", "freeze-cohort", "label-development", "freeze-development", "label-heldout", "score"))
    command = parser.parse_args().command
    if command == "collect": collect()
    elif command == "freeze-cohort": freeze_cohort()
    elif command == "label-development": label("development")
    elif command == "freeze-development": freeze_development()
    elif command == "label-heldout": label("heldout")
    else: score()


if __name__ == "__main__":
    main()
