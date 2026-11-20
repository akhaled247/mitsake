"""One-shot M735 public-root collection, pilot mining, and holdout evaluation."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-735_source_freeze_v02.json"
RESERVATION = EXP / "M-735_source_reservation.json"
SOURCE_SEEDS = range(7350201, 7350601)
ROOT_QUOTA = 80
TOTAL_CAP = 3600.0
ROOT_CAP = 180.0
WORKERS = EXP / "worker-state" / "M-735"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from m735_discovery import (  # noqa: E402
    evaluate_root_stage, match_roots, paired_bootstrap, select_mined_pairs,
)
from scrabble_engine.research_supervisor import supervise_panel  # noqa: E402


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def _atomic(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + f".{os.getpid()}.tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def _verify_inputs() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_COLLECTION" or digest != _canonical(body):
        raise RuntimeError("M735 source freeze status/checksum invalid")
    for item in frozen["files"] + frozen["binaries"]:
        path = REPO / item["path"]
        if (not path.is_file() or path.stat().st_size != item["bytes"]
                or _sha(path) != item["sha256"]):
            raise RuntimeError(f"frozen input changed: {item['path']}")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    reserved = dict(reservation)
    reservation_hash = reserved.pop("reservation_sha256", None)
    if (reservation.get("status") != "RESERVED_UNUSED"
            or reservation_hash != _canonical(reserved)
            or reservation.get("implementation_freeze_sha256") != digest
            or reservation.get("source_frame") != [7350201, 7350600]):
        raise RuntimeError("M735 source reservation invalid/mismatched")
    if frozen.get("fixture_seeds_retired") != [7350001, 7350002, 7350003]:
        raise RuntimeError("fixture retirement list mismatch")
    return frozen


class _Capture:
    def __init__(self, game, delegate, seed: int, target_band: str, rows: list[dict]):
        self.game, self.delegate, self.seed = game, delegate, seed
        self.target_band, self.rows = target_band, rows

    def choose(self, view):
        actual_band = "bag_1_10" if 1 <= view.bag_count <= 10 else "bag_11_20"
        if (not self.rows and actual_band == self.target_band and len(view.rack) == 7
                and view.opponent_rack_size > 0 and 1 <= view.bag_count <= 20):
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if len(plays) >= 12:
                self.game.assert_tile_invariant()
                player = int(view.player)
                rack_sizes = [0, 0]
                rack_sizes[player] = len(view.rack)
                rack_sizes[1 - player] = int(view.opponent_rack_size)
                self.rows.append({
                    "seed": self.seed, "game_index": 0,
                    "turn_index": len(self.game.history), "player": player,
                    "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if c is None else c.token()
                                              for c in line) for line in self.game.board.grid],
                    "acting_rack_before": sorted(t.token() for t in view.rack),
                    "rack_sizes_before": rack_sizes,
                    "bag_count_before": int(view.bag_count),
                    "legal_move_count": len(plays), "legal_play_count": len(plays),
                    "public_history": [
                        {"player": int(h["player"]), "notation": str(h["notation"]),
                         "score": int(h["score"]), "scores": list(h["scores"])}
                        for h in self.game.history],
                })
        return self.delegate.choose(view)


def _collect_roots(lexicon_path: str) -> dict:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(lexicon_path)
    roots, games = [], []
    started = time.monotonic()
    for offset, seed in enumerate(SOURCE_SEEDS):
        band = "bag_1_10" if offset % 2 == 0 else "bag_11_20"
        game, rows = Game.new(lexicon, seed=seed), []
        agents = [_Capture(game, RandomAgent(seed=seed * 2 + seat, mode="plays"),
                           seed, band, rows)
                  for seat in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over:
            raise RuntimeError(f"source game {seed} failed to terminate")
        game.assert_tile_invariant()
        games.append({"seed": seed, "terminal": True, "plies": len(game.history),
                      "eligible": bool(rows)})
        if rows:
            roots.append(rows[0])
        if len(roots) == ROOT_QUOTA:
            break
        if len(games) % 50 == 0:
            print(f"M735 source games={len(games)} roots={len(roots)}/80 "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)
    if len(roots) != ROOT_QUOTA:
        raise RuntimeError(f"source quota failure {len(roots)}/80; retire entire frame")
    counts = {band: sum((1 <= r["bag_count_before"] <= 10) if band == "bag_1_10"
                        else (11 <= r["bag_count_before"] <= 20) for r in roots)
              for band in ("bag_1_10", "bag_11_20")}
    if counts != {"bag_1_10": 40, "bag_11_20": 40}:
        raise RuntimeError(f"bag band quota mismatch: {counts}")
    payload = {"experiment": "M735", "status": "SOURCE_COHORT_FROZEN",
               "source_frame": [7350201, 7350600], "games_attempted": len(games),
               "root_count": len(roots), "bag_band_counts": counts,
               "generator": "two deterministic RandomAgent(mode=plays) seats",
               "elapsed_seconds": time.monotonic()-started, "games": games, "roots": roots}
    payload["cohort_sha256"] = _canonical(payload)
    return payload


def _worker(stage: str, root: dict, lexicon_path: str, deadline: float) -> dict:
    key = f"{stage}-{root['seed']}-{root['turn_index']}"
    WORKERS.mkdir(parents=True, exist_ok=True)
    req, result = WORKERS / f"{key}.request.json", WORKERS / f"{key}.result.json"
    state, log = WORKERS / f"{key}.state.json", WORKERS / f"{key}.log"
    if any(p.exists() for p in (req, result, state, log)):
        raise FileExistsError(f"worker artifact already exists: {key}")
    _atomic(req, {"stage": stage, "root": root, "lexicon_path": lexicon_path})
    budget = min(ROOT_CAP, deadline - time.monotonic())
    if budget <= 0:
        raise TimeoutError("aggregate 3,600-second cap reached")
    command = [sys.executable, str(Path(__file__).resolve()), "--worker", stage,
               "--request", str(req), "--result", str(result)]
    status = supervise_panel(command, cwd=ROOT, state_path=state, log_path=log,
                             timeout_seconds=budget)
    if status["status"] != "COMPLETE" or not result.is_file():
        raise RuntimeError(f"{stage} worker failed for seed {root['seed']}: {status['status']}")
    output = json.loads(result.read_text(encoding="utf-8"))
    output["worker_state"] = str(state.relative_to(EXP))
    return output


def _evaluate_worker(request: Path, result: Path) -> None:
    payload = json.loads(request.read_text(encoding="utf-8"))
    from scrabble_engine.lexicon import get_cached_lexicon
    lexicon = get_cached_lexicon(payload["lexicon_path"])
    _atomic(result, evaluate_root_stage(payload["root"], lexicon, payload["stage"]))


def _analyze(pilots: list[dict], holdouts: list[dict], pairs: list[dict]) -> dict:
    lookup = {(int(x["seed"]), int(x["game_index"])): x for x in holdouts}
    differences, pair_rows = [], []
    for pair in pairs:
        mined, control = pair["mined"], pair["control"]
        km = (int(mined["seed"]), int(mined["game_index"]))
        kc = (int(control["seed"]), int(control["game_index"]))
        delta = float(lookup[km]["champion_regret"]) - float(lookup[kc]["champion_regret"])
        differences.append(delta)
        pair_rows.append({"mined": list(km), "control": list(kc), "delta": delta})
    boot = paired_bootstrap(differences, resamples=20000, seed=7351901)
    return {"experiment": "M735", "status": "ANALYZED_COMPLETE",
            "primary_family": "Root candidate generation/action support",
            "source_roots": len(pilots), "selected_matched_pairs": len(pairs),
            "paired_holdout_regret_difference": boot["mean"],
            "paired_bootstrap_95": boot["ci95"], "bootstrap_resamples": 20000,
            "bootstrap_seed": 7351901,
            "advancement": boot["mean"] >= .50 and boot["ci95"][0] > 0,
            "evidence_against": boot["ci95"][1] <= 0,
            "pair_differences": pair_rows, "holdout_values": holdouts,
            "interpretation_limit": "matched enrichment diagnostic under finite support/depth-2 evaluator; no strength claim"}


def run() -> dict:
    frozen = _verify_inputs()
    names = ["M-735_public_cohort.json", "M-735_pilot_scores.json",
             "M-735_holdout_results.json", "M-735_analysis.json"]
    outputs = [EXP / name for name in names]
    if any(path.exists() for path in outputs):
        raise FileExistsError("one-shot output exists; refusing overwrite")
    started, deadline = time.monotonic(), time.monotonic() + TOTAL_CAP
    cohort = _collect_roots(frozen["runtime"]["lexicon_path"])
    _atomic(outputs[0], cohort)
    pilots = []
    for index, root in enumerate(cohort["roots"], 1):
        score = _worker("pilot", root, frozen["runtime"]["lexicon_path"], deadline)
        pilots.append({**root, **score})
        if index % 10 == 0:
            print(f"M735 pilot {index}/80", flush=True)
    _atomic(outputs[1], {"experiment": "M735", "cohort_sha256": cohort["cohort_sha256"],
                         "roots": pilots})
    matched = match_roots(pilots)
    selected = select_mined_pairs(matched, per_band=10)
    if len(selected) != 20:
        raise RuntimeError("failed to select exactly 20 matched pairs")
    holdouts = []
    for index, pair in enumerate(selected, 1):
        for role in ("mined", "control"):
            score = _worker("holdout", pair[role], frozen["runtime"]["lexicon_path"], deadline)
            holdouts.append({"role": role, **score})
        if index % 5 == 0:
            print(f"M735 holdout pairs {index}/20", flush=True)
    _atomic(outputs[2], {"experiment": "M735", "cohort_sha256": cohort["cohort_sha256"],
                         "selected_pairs": selected, "roots": holdouts})
    result = _analyze(pilots, holdouts, selected)
    result.update(cohort_sha256=cohort["cohort_sha256"],
                  input_sha256={p.name: _sha(p) for p in outputs[:3]},
                  source_freeze_sha256=_sha(FREEZE), elapsed_seconds=time.monotonic()-started)
    _atomic(outputs[3], result)
    return {k: v for k, v in result.items() if k != "holdout_values"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--worker", choices=("pilot", "holdout"))
    parser.add_argument("--request", type=Path)
    parser.add_argument("--result", type=Path)
    args = parser.parse_args()
    if args.worker:
        if not args.request or not args.result:
            parser.error("--worker requires --request and --result")
        _evaluate_worker(args.request, args.result)
    elif args.run:
        print(json.dumps(run(), indent=2))
    else:
        parser.error("choose --run or --worker")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
