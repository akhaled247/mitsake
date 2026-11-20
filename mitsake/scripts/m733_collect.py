"""One-shot, supervised M733 disagreement-mining experiment.

No production agent settings are modified. Source data are public-state only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-733_implementation_freeze.json"
RESERVATION = EXP / "M-733_seed_reservation.json"
SOURCE_FRAME = range(7330201, 7330601)
ROOT_QUOTA = 60
ROOT_TIMEOUT_SECONDS = 180.0
TOTAL_TIMEOUT_SECONDS = 7200.0
SELECTION_SEED = 7331900
BOOTSTRAP_SEED = 7331901
WORKER_DIR = EXP / "worker-state" / "M-733"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from m733_disagreement import (  # noqa: E402
    candidate0_holdout_regret,
    derive_world_seed,
    pilot_disagreement,
    select_cohorts,
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + f".{os.getpid()}.tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def _run_child(command: list[str], timeout: float) -> subprocess.CompletedProcess:
    """Run a direct child with a hard wall timeout; subprocess.run kills on expiry."""
    return subprocess.run(command, capture_output=True, text=True,
                          timeout=timeout, check=False)


def verify_freeze() -> dict[str, Any]:
    if not FREEZE.is_file():
        raise RuntimeError("M733 source freeze is required before any source seed")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    recorded = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_COLLECTION" or recorded != _canonical_sha256(body):
        raise RuntimeError("M733 freeze status/checksum is invalid")
    for item in frozen["frozen_files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] \
                or _sha256(path) != item["sha256"]:
            raise RuntimeError(f"M733 frozen input changed: {item['path']}")
    for path_key, bytes_key, sha_key in (
        ("native_extension", "native_bytes", "native_sha256"),
        ("lexicon_path", "lexicon_bytes", "lexicon_sha256"),
    ):
        path = Path(frozen[path_key])
        if not path.is_file() or path.stat().st_size != frozen[bytes_key] \
                or _sha256(path) != frozen[sha_key]:
            raise RuntimeError(f"M733 frozen artifact changed: {path_key}")
    if not RESERVATION.is_file():
        raise RuntimeError("M733 source seed reservation is required before collection")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    reservation_body = dict(reservation)
    reservation_sha = reservation_body.pop("reservation_sha256", None)
    if reservation.get("status") != "RESERVED_UNUSED" \
            or reservation_sha != _canonical_sha256(reservation_body) \
            or reservation.get("implementation_freeze_sha256") != frozen["freeze_sha256"] \
            or reservation.get("source_frame") != [SOURCE_FRAME.start, SOURCE_FRAME.stop - 1]:
        raise RuntimeError("M733 source reservation is invalid or mismatches freeze")
    return frozen


class _CaptureAgent:
    def __init__(self, game, delegate, seed: int, seat: int, captured: list[bool], rows: list[dict]):
        self.game, self.delegate = game, delegate
        self.seed, self.seat, self.captured, self.rows = seed, seat, captured, rows

    def choose(self, view):
        if not self.captured[0] and not self.game.over and len(view.rack) == 7 \
                and 1 <= view.bag_count <= 20 and view.opponent_rack_size > 0:
            from scrabble_engine.moves import generate_plays

            plays = generate_plays(view.board, view.rack, view.lexicon)
            if len(plays) >= 12:
                self.game.assert_tile_invariant()
                racks = [0, 0]
                racks[view.player] = len(view.rack)
                racks[1 - view.player] = int(view.opponent_rack_size)
                self.rows.append({
                    "seed": self.seed,
                    "game_index": 0,
                    "turn_index": len(self.game.history),
                    "player": int(view.player),
                    "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if cell is None else cell.token()
                                               for cell in line)
                                     for line in self.game.board.grid],
                    "acting_rack_before": sorted(tile.token() for tile in view.rack),
                    "rack_sizes_before": racks,
                    "bag_count_before": int(view.bag_count),
                    "legal_play_count": len(plays),
                    "public_history": [
                        {"player": int(event["player"]), "notation": event["notation"],
                         "score": int(event["score"]), "scores": list(event["scores"])}
                        for event in self.game.history
                    ],
                })
                self.captured[0] = True
        return self.delegate.choose(view)


def collect_source(output: Path, lexicon_path: str | None = None) -> dict[str, Any]:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(lexicon_path or str(default_lexicon_path()))
    roots, games = [], []
    started = time.monotonic()
    for index, seed in enumerate(SOURCE_FRAME, 1):
        game = Game.new(lexicon, seed=seed)
        captured, rows = [False], []
        agents = [
            _CaptureAgent(game, RandomAgent(seed=seed * 2 + seat), seed, seat,
                          captured, rows)
            for seat in range(2)
        ]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over:
            raise RuntimeError(f"M733 source game {seed} did not terminate")
        game.assert_tile_invariant()
        games.append({"seed": seed, "terminal": True, "plies": len(game.history),
                      "eligible": captured[0]})
        if captured[0]:
            if len(rows) != 1:
                raise AssertionError("M733 source game yielded multiple roots")
            roots.append(rows[0])
        if len(roots) == ROOT_QUOTA:
            break
        if index % 50 == 0:
            print(f"M733 source games={index}; eligible={len(roots)}/{ROOT_QUOTA}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    payload = {
        "experiment": "M733", "status": "COHORT_FROZEN" if len(roots) == ROOT_QUOTA else "QUOTA_FAILURE",
        "source_frame": [SOURCE_FRAME.start, SOURCE_FRAME.stop - 1],
        "games_attempted": len(games), "root_count": len(roots),
        "generator": "two deterministic RandomAgent(mode=plays) seats",
        "lexicon_name": lexicon.name, "lexicon_sha256": _sha256(Path(lexicon.path)),
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "games": games, "roots": roots,
    }
    payload["cohort_sha256"] = _canonical_sha256(payload)
    _atomic_json(output, payload)
    return payload


def evaluate_root(request_path: Path, result_path: Path) -> dict[str, Any]:
    from m377_paired_sequential_move_identification import _draw_world, _root_context
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    request = json.loads(request_path.read_text(encoding="utf-8"))
    row = request["root"]
    stage = request["stage"]
    lexicon = get_cached_lexicon(request.get("lexicon_path") or str(default_lexicon_path()))
    started = time.monotonic()
    view, candidates, unseen, opponent_size = _root_context(row, lexicon)
    if len(candidates) != 12:
        raise ValueError("M733 root must have exactly 12 legal, ordered candidates")
    root_seed = int.from_bytes(hashlib.sha256(
        f"M733:{stage}:{row['seed']}:{row['game_index']}:{row['turn_index']}".encode("ascii")
    ).digest()[:8], "little")
    count = 8 if stage == "pilot" else 256
    stream = "pilot" if stage == "pilot" else "holdout"
    rng_seed = root_seed if stage == "pilot" else root_seed ^ 0x733256
    rng = random.Random(rng_seed)
    worlds = [_draw_world(rng, unseen, opponent_size) for _ in range(count)]
    matrix = []
    for move in candidates:
        values = []
        for world_index, world in enumerate(worlds):
            value = float(native_diagnostic_depth2_trial_value(
                view, move, world,
                seed=derive_world_seed(root_seed, world_index, stream),
            ))
            if not math.isfinite(value):
                raise ValueError("M733 native evaluator returned a nonfinite value")
            values.append(value)
        matrix.append(values)
    summary = (pilot_disagreement(matrix) if stage == "pilot"
               else candidate0_holdout_regret(matrix))
    result = {
        "experiment": "M733", "stage": stage, "seed": int(row["seed"]),
        "game_index": int(row["game_index"]), "turn_index": int(row["turn_index"]),
        "bag_count": int(row["bag_count_before"]), "calls": 12 * count,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "root_public_sha256": _canonical_sha256(row), **summary,
    }
    if result["elapsed_seconds"] > ROOT_TIMEOUT_SECONDS:
        raise TimeoutError("M733 root exceeded 180-second cap")
    _atomic_json(result_path, result)
    return result


def _worker_call(stage: str, root: dict, lexicon_path: str,
                 deadline: float) -> dict[str, Any]:
    key = f"{stage}-{root['seed']}-{root['game_index']}-{root['turn_index']}"
    WORKER_DIR.mkdir(parents=True, exist_ok=True)
    request_path = WORKER_DIR / f"{key}.request.json"
    result_path = WORKER_DIR / f"{key}.result.json"
    status_path = WORKER_DIR / f"{key}.status.json"
    log_path = WORKER_DIR / f"{key}.log"
    if any(path.exists() for path in (request_path, result_path, status_path, log_path)):
        raise FileExistsError(f"M733 worker artifact already exists: {key}")
    _atomic_json(request_path, {"stage": stage, "root": root, "lexicon_path": lexicon_path})
    remaining = min(ROOT_TIMEOUT_SECONDS, deadline - time.monotonic())
    if remaining <= 0:
        raise TimeoutError("M733 total 7,200-second cap reached")
    command = [sys.executable, str(Path(__file__).resolve()), "--worker", stage,
               "--request", str(request_path), "--result", str(result_path)]
    try:
        completed = _run_child(command, remaining)
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        log_path.write_text(stdout + "\n--- STDERR ---\n" + stderr, encoding="utf-8")
        _atomic_json(status_path, {"status": "TIMEOUT", "stage": stage,
                                   "seed": root["seed"], "timeout_seconds": remaining})
        raise TimeoutError(f"M733 {stage} worker timed out for seed {root['seed']}") from exc
    log_path.write_text(completed.stdout + "\n--- STDERR ---\n" + completed.stderr,
                        encoding="utf-8")
    if completed.returncode != 0 or not result_path.is_file():
        _atomic_json(status_path, {"status": "FAILED", "stage": stage,
                                   "seed": root["seed"], "exit_code": completed.returncode})
        raise RuntimeError(f"M733 {stage} worker failed for seed {root['seed']}: "
                           f"exit={completed.returncode}; {completed.stderr[-1200:]}")
    _atomic_json(status_path, {"status": "COMPLETE", "stage": stage,
                               "seed": root["seed"], "exit_code": 0})
    return json.loads(result_path.read_text(encoding="utf-8"))


def _analyze(pilots: list[dict], holdouts: list[dict]) -> dict[str, Any]:
    pilot_by_key = {(row["seed"], row["game_index"]): row for row in pilots}
    holdout_by_key = {(row["seed"], row["game_index"]): row for row in holdouts}
    cohorts = select_cohorts(pilots, selection_seed=SELECTION_SEED)
    mined_keys = {(r["seed"], r["game_index"]) for r in cohorts["mined"]}
    random_keys = {(r["seed"], r["game_index"]) for r in cohorts["random"]}
    if mined_keys & random_keys:
        raise AssertionError("M733 mined and random cohorts overlap")
    missing = (mined_keys | random_keys) - set(holdout_by_key)
    if missing:
        raise ValueError(f"M733 missing holdout roots: {len(missing)}")
    mined_regrets = [float(holdout_by_key[key]["candidate0_regret"]) for key in mined_keys]
    random_regrets = [float(holdout_by_key[key]["candidate0_regret"]) for key in random_keys]
    observed = statistics.fmean(mined_regrets) - statistics.fmean(random_regrets)
    import numpy as np
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    deltas = []
    for _ in range(20_000):
        a = rng.choice(mined_regrets, size=20, replace=True)
        b = rng.choice(random_regrets, size=20, replace=True)
        deltas.append(float(a.mean() - b.mean()))
    ci = [float(np.quantile(deltas, .025)), float(np.quantile(deltas, .975))]
    return {
        "experiment": "M733", "status": "ANALYZED_COMPLETE",
        "primary_family": "Other: adversarial diagnostic position generation",
        "source_roots": len(pilots), "mined_roots": len(mined_regrets),
        "random_roots": len(random_regrets),
        "mined_candidate0_mean_regret": statistics.fmean(mined_regrets),
        "random_candidate0_mean_regret": statistics.fmean(random_regrets),
        "mined_minus_random_regret": observed,
        "root_bootstrap_95": ci, "bootstrap_seed": BOOTSTRAP_SEED,
        "advancement": observed >= .50 and ci[0] > 0,
        "evidence_against": ci[1] <= 0,
        "mined_seed_games": sorted([list(key) for key in mined_keys]),
        "random_seed_games": sorted([list(key) for key in random_keys]),
        "holdout_values": holdouts,
        "interpretation_limit": "diagnostic enrichment under a fixed 12-action depth-2 evaluator; no strength claim",
    }


def run_collection() -> dict[str, Any]:
    frozen = verify_freeze()
    outputs = [EXP / name for name in (
        "M-733_public_cohort.json", "M-733_pilot_scores.json", "M-733_holdout_results.json",
        "M-733_analysis.json",
    )]
    if any(path.exists() for path in outputs):
        raise FileExistsError("M733 one-shot output already exists; refusing to overwrite")
    started = time.monotonic()
    deadline = started + TOTAL_TIMEOUT_SECONDS
    cohort_path = outputs[0]
    cohort_command = [sys.executable, str(Path(__file__).resolve()), "--collect-source",
                      "--output", str(cohort_path), "--lexicon", frozen["lexicon_path"]]
    remaining = deadline - time.monotonic()
    WORKER_DIR.mkdir(parents=True, exist_ok=True)
    source_log = WORKER_DIR / "source-collection.log"
    source_status = WORKER_DIR / "source-collection.status.json"
    if source_log.exists() or source_status.exists():
        raise FileExistsError("M733 source collection worker artifacts already exist")
    try:
        completed = _run_child(cohort_command, remaining)
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        source_log.write_text(stdout + "\n--- STDERR ---\n" + stderr, encoding="utf-8")
        _atomic_json(source_status, {"status": "TIMEOUT", "timeout_seconds": remaining})
        raise TimeoutError("M733 source generation reached total cap; retire the full frame") from exc
    source_log.write_text(completed.stdout + "\n--- STDERR ---\n" + completed.stderr,
                          encoding="utf-8")
    _atomic_json(source_status, {"status": "COMPLETE" if completed.returncode == 0 else "FAILED",
                                 "exit_code": completed.returncode})
    if completed.returncode != 0 or not cohort_path.is_file():
        raise RuntimeError(f"M733 source collection failed; exit={completed.returncode}; "
                           f"{completed.stderr[-1200:]}")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_FROZEN" or len(cohort.get("roots", [])) != ROOT_QUOTA:
        raise RuntimeError("M733 source frame failed the 60-root quota; retire all source seeds")
    pilots, holdouts = [], []
    for index, root in enumerate(cohort["roots"], 1):
        pilot = _worker_call("pilot", root, frozen["lexicon_path"], deadline)
        pilots.append({**root, **pilot})
        if index % 10 == 0:
            print(f"M733 pilot {index}/60", flush=True)
    _atomic_json(outputs[1], {"experiment": "M733", "roots": pilots,
                              "cohort_sha256": cohort["cohort_sha256"]})
    selected = select_cohorts(pilots, selection_seed=SELECTION_SEED)
    selected_roots = selected["mined"] + selected["random"]
    for index, root in enumerate(selected_roots, 1):
        result = _worker_call("holdout", root, frozen["lexicon_path"], deadline)
        holdouts.append(result)
        if index % 10 == 0:
            print(f"M733 holdout {index}/40", flush=True)
    _atomic_json(outputs[2], {"experiment": "M733", "roots": holdouts,
                              "cohort_sha256": cohort["cohort_sha256"]})
    analysis = _analyze(pilots, holdouts)
    analysis["input_sha256"] = {path.name: _sha256(path) for path in outputs[:3]}
    analysis["implementation_freeze_sha256"] = _sha256(FREEZE)
    analysis["elapsed_seconds"] = round(time.monotonic() - started, 6)
    _atomic_json(outputs[3], analysis)
    return {key: value for key, value in analysis.items() if key != "holdout_values"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", choices=("pilot", "holdout"))
    parser.add_argument("--request", type=Path)
    parser.add_argument("--result", type=Path)
    parser.add_argument("--collect-source", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--lexicon")
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.worker:
        if not args.request or not args.result:
            parser.error("--worker requires --request and --result")
        evaluate_root(args.request, args.result)
    elif args.collect_source:
        if not args.output:
            parser.error("--collect-source requires --output")
        if args.output.exists():
            raise FileExistsError(args.output)
        collect_source(args.output, args.lexicon)
    elif args.run:
        print(json.dumps(run_collection(), indent=2))
    else:
        parser.error("choose --worker, --collect-source, or --run")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
