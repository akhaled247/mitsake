"""M1423: falsify score-shift invariance for paired terminal labels."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from typing import Any

import torch

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "training"))
import m1379_spatial_transfer_confirmation as m1379  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from m1373_spatial_outcome import OutcomeSpatialValueNet  # noqa: E402

PREREG = EXP / "M1423_score_shift_invariance_preregistration.md"
FREEZE = EXP / "M1423_source_freeze.json"
SMOKE = EXP / "M1423_smoke.json"
PROGRESS = EXP / "M1423_progress.jsonl"
RESULT = EXP / "M1423_results.json"
TRAIN_LOCK = EXP / "M1379_results_actions_locked.json"
TRAIN_PROGRESS = EXP / "M1379_results_progress.jsonl"
START, ROOT_COUNT, SMOKE_SEED = 137920001, 12, 137920000
SHIFTS = (-120, -40, 0, 40, 120)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def init() -> tuple[OutcomeSpatialValueNet, Lexicon, dict[int, dict[str, Any]]]:
    fit = json.loads(m1379.FIT.read_text(encoding="utf-8"))
    metadata = fit["models"][m1379.MODEL_NAME]
    model_path = Path(metadata["path"])
    if sha(model_path) != metadata["sha256"]:
        raise RuntimeError("M1373 candidate model hash mismatch")
    torch.set_num_threads(4)
    model = OutcomeSpatialValueNet().cpu()
    model.load_state_dict(torch.load(model_path, map_location="cpu", weights_only=True)["state_dict"])
    model.eval()
    lex_path = default_lexicon_path()
    lexicon = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    m1379.LEXICON = lexicon
    locked = json.loads(TRAIN_LOCK.read_text(encoding="utf-8"))
    by_seed = {int(row["seed"]): row for row in locked["roots"]}
    return model, lexicon, by_seed


def reconstruct(seed: int, model: OutcomeSpatialValueNet, lexicon: Lexicon,
                locked: dict[int, dict[str, Any]]) -> dict[str, Any]:
    root = m1379.find_root(seed, 137920000, model, lexicon)
    if root is None or seed not in locked:
        raise RuntimeError(f"M1379 root missing for seed {seed}")
    record = locked[seed]
    if root["public_root_hash"] != record["public_root_hash"]:
        raise RuntimeError(f"M1379 public-root hash mismatch for seed {seed}")
    if m1379.move_key(root["baseline_move"]) != record["baseline_action"]:
        raise RuntimeError(f"M1379 baseline action mismatch for seed {seed}")
    if m1379.move_key(root["candidate_move"]) != record["candidate_action"]:
        raise RuntimeError(f"M1379 candidate action mismatch for seed {seed}")
    return root


def run_branch(root: dict[str, Any], move: Any, shift: int,
               lexicon: Lexicon) -> dict[str, Any]:
    game = Game.from_dict(root["game"].to_dict(), lexicon)
    actor = int(root["actor"])
    original_margin = int(game.scores[actor] - game.scores[1 - actor])
    game.scores[actor] += shift
    game.apply(move)
    rng = random.Random()
    rng.setstate(root["continuation_rng_state"])
    sequence: list[str] = []
    ply = int(root["ply"]) + 1
    while not game.over and ply < 180:
        next_move = m1379.next_baseline_move(game, lexicon, int(root["style"]), rng)
        sequence.append(m1379.move_key(next_move))
        game.apply(next_move)
        ply += 1
    if not game.over:
        raise RuntimeError(f"M1379 continuation hit ply limit at seed {root['seed']}")
    final_margin = int(game.scores[actor] - game.scores[1 - actor])
    sequence_hash = hashlib.sha256("\n".join(sequence).encode()).hexdigest()
    return {"sequence_hash": sequence_hash, "plies": len(sequence),
            "terminal_margin": final_margin, "residual_margin": final_margin - original_margin - shift}


def evaluate_seed(seed: int, model: OutcomeSpatialValueNet, lexicon: Lexicon,
                  locked: dict[int, dict[str, Any]], shifts: tuple[int, ...]) -> dict[str, Any]:
    root = reconstruct(seed, model, lexicon, locked)
    actions = {"baseline": root["baseline_move"]}
    if root["candidate_move"] != root["baseline_move"]:
        actions["candidate"] = root["candidate_move"]
    branches = {name: {str(shift): run_branch(root, move, shift, lexicon)
                       for shift in shifts} for name, move in actions.items()}
    base_values = {name: values["0"]["residual_margin"] for name, values in branches.items()}
    sequence_equal = all(len({values[str(shift)]["sequence_hash"] for shift in shifts}) == 1
                         for values in branches.values())
    residual_equal = all(all(values[str(shift)]["residual_margin"] == base_values[name]
                             for shift in shifts) for name, values in branches.items())
    return {"seed": seed, "public_root_hash": root["public_root_hash"],
            "changed_action": len(actions) == 2, "branches": branches,
            "sequence_equal": sequence_equal, "residual_equal": residual_equal}


def freeze() -> None:
    if any(path.exists() for path in (FREEZE, SMOKE, PROGRESS, RESULT)):
        raise FileExistsError("M1423 artifacts already exist")
    fit = json.loads(m1379.FIT.read_text(encoding="utf-8"))
    model_path = Path(fit["models"][m1379.MODEL_NAME]["path"])
    import scrabble_native
    paths = [Path(__file__), PREREG, Path(m1379.__file__),
             ROOT / "training/m1373_spatial_outcome.py", ROOT / "training/m1243_spatial_value.py",
             m1379.FIT, model_path,
             TRAIN_LOCK, TRAIN_PROGRESS, ROOT / "mitsake/scrabble_engine/game.py",
             ROOT / "mitsake/scrabble_engine/moves.py", ROOT / "mitsake/scrabble_engine/board.py",
             ROOT / "mitsake/scrabble_engine/tiles.py", ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_native/src/lib.rs", ROOT / "mitsake/scrabble_native/src/search.rs",
             ROOT / "mitsake/scrabble_native/src/endgame.rs", Path(scrabble_native.__file__),
             default_lexicon_path()]
    FREEZE.write_text(json.dumps({"experiment": "M1423", "main_seeds": list(range(START, START + ROOT_COUNT)),
        "smoke_seed": SMOKE_SEED, "score_shifts": list(SHIFTS),
        "files": {str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path): sha(path)
                  for path in paths}}, indent=2) + "\n", encoding="utf-8")


def verify_freeze() -> None:
    for name, expected in json.loads(FREEZE.read_text(encoding="utf-8-sig"))["files"].items():
        path = ROOT / name if not Path(name).is_absolute() else Path(name)
        if sha(path) != expected:
            raise RuntimeError(f"M1423 frozen input changed: {name}")


def run(stage: str) -> None:
    verify_freeze()
    model, lexicon, locked = init()
    if stage == "smoke":
        row = evaluate_seed(SMOKE_SEED, model, lexicon, locked, (-40, 0, 40))
        result = {"experiment": "M1423", "stage": "smoke_complete", **row,
                  "smoke_pass": bool(row["sequence_equal"] and row["residual_equal"])}
        if not result["smoke_pass"]:
            raise RuntimeError("M1423 score-shift smoke falsified invariance")
        SMOKE.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2, allow_nan=False))
        return
    if json.loads(SMOKE.read_text(encoding="utf-8-sig"))["smoke_pass"] is not True:
        raise RuntimeError("M1423 smoke did not pass")
    rows = [evaluate_seed(seed, model, lexicon, locked, SHIFTS)
            for seed in range(START, START + ROOT_COUNT)]
    PROGRESS.write_text("".join(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n"
                                    for row in rows), encoding="utf-8")
    result = {"experiment": "M1423", "stage": "screen_complete", "roots": len(rows),
        "distinct_action_branches": sum(len(row["branches"]) for row in rows),
        "sequence_invariance_passes": sum(row["sequence_equal"] for row in rows),
        "residual_invariance_passes": sum(row["residual_equal"] for row in rows),
        "all_invariance_pass": all(row["sequence_equal"] and row["residual_equal"] for row in rows),
        "advance_to_margin_indexed_model_preregistration": all(
            row["sequence_equal"] and row["residual_equal"] for row in rows),
        "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
        "preregistration_sha256": sha(PREREG)}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("freeze", "smoke", "run"))
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    else:
        run(args.stage)
