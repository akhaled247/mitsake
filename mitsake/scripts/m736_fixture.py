"""One-shot M736 public fixture and scalar/batched evaluator benchmark."""
from __future__ import annotations

import argparse
import hashlib
import json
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
FREEZE = EXP / "M-736_source_freeze.json"
RESERVATION = EXP / "M-736_fixture_reservation.json"
FRAME = range(7360001, 7360021)
QUOTAS = {"low": 0, "medium": 0, "high": 0}
MAX_TOTAL = 900.0
MAX_ROOT = 180.0
WORKERS = EXP / "worker-state" / "M-736"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from m735_discovery import move_identity  # noqa: E402
from scrabble_engine.research_supervisor import supervise_panel  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def atomic(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + f".{os.getpid()}.tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temp, path)


def verify() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_TIER2" or digest != canonical(body):
        raise RuntimeError("M736 freeze checksum/status invalid")
    for item in frozen["files"] + frozen["binaries"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M736 frozen input changed: {item['path']}")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    rbody = dict(reservation)
    rhash = rbody.pop("reservation_sha256", None)
    if (reservation.get("status") != "RESERVED_UNUSED" or rhash != canonical(rbody)
            or reservation.get("implementation_freeze_sha256") != digest
            or reservation.get("fixture_frame") != [7360001, 7360020]):
        raise RuntimeError("M736 fixture reservation invalid/mismatched")
    return frozen


def band(count: int) -> str | None:
    if 12 <= count <= 99:
        return "low"
    if 100 <= count <= 299:
        return "medium"
    if count >= 300:
        return "high"
    return None


class Capture:
    def __init__(self, game, delegate, seed: int, rows: list[dict]):
        self.game, self.delegate, self.seed, self.rows = game, delegate, seed, rows

    def choose(self, view):
        if (not self.rows and len(view.rack) == 7 and view.opponent_rack_size > 0
                and 1 <= view.bag_count <= 20):
            from scrabble_engine.moves import generate_plays
            legal = generate_plays(view.board, view.rack, view.lexicon)
            group = band(len(legal))
            if group:
                self.game.assert_tile_invariant()
                player = int(view.player)
                rack_sizes = [0, 0]
                rack_sizes[player] = len(view.rack)
                rack_sizes[1-player] = int(view.opponent_rack_size)
                self.rows.append({
                    "seed": self.seed, "game_index": 0,
                    "turn_index": len(self.game.history), "player": player,
                    "scores_before": list(view.scores),
                    "consecutive_zeros_before": int(self.game.consecutive_zeros),
                    "board_before": ["".join("." if c is None else c.token()
                                              for c in line) for line in view.board.grid],
                    "acting_rack_before": sorted(t.token() for t in view.rack),
                    "rack_sizes_before": rack_sizes,
                    "bag_count_before": int(view.bag_count),
                    "legal_move_count": len(legal), "branch_band": group,
                    "public_history": [
                        {"player": int(h["player"]), "notation": str(h["notation"]),
                         "score": int(h["score"]), "scores": list(h["scores"])}
                        for h in self.game.history],
                })
        return self.delegate.choose(view)


def collect_roots(lexicon_path: str) -> dict:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon

    lexicon = get_cached_lexicon(lexicon_path)
    roots, games, quotas = [], [], dict(QUOTAS)
    started = time.monotonic()
    for seed in FRAME:
        rows, game = [], Game.new(lexicon, seed=seed)
        agents = [Capture(game, RandomAgent(seed=seed*2+seat, mode="plays"), seed, rows)
                  for seat in range(2)]
        play_match(game, lambda player: agents[player], max_turns=120)
        if not game.over:
            raise RuntimeError(f"M736 fixture game {seed} did not terminate")
        game.assert_tile_invariant()
        if rows:
            row = rows[0]
            if quotas[row["branch_band"]] < 2:
                roots.append(row)
                quotas[row["branch_band"]] += 1
        games.append({"seed": seed, "terminal": True, "plies": len(game.history),
                      "eligible": bool(rows)})
        if all(value == 2 for value in quotas.values()):
            break
    if quotas != {"low": 2, "medium": 2, "high": 2}:
        raise RuntimeError(f"M736 fixture quota failed; retire frame: {quotas}")
    payload = {"experiment": "M736", "status": "FIXTURE_ROOTS_FROZEN",
               "fixture_frame": [7360001, 7360020], "games_attempted": len(games),
               "branch_quotas": quotas, "games": games, "roots": roots,
               "elapsed_seconds": time.monotonic()-started}
    payload["cohort_sha256"] = canonical(payload)
    return payload


def evaluate_fixture(root: dict, lexicon_path: str, round_count: int) -> dict:
    import scrabble_native
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.native_bridge import (
        native_diagnostic_depth2_trial_value,
        native_diagnostic_depth2_trial_values,
    )
    from scrabble_engine.tiles import Tile
    from scripts.m377_paired_sequential_move_identification import _root_context
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.agents import _rank_search_candidates

    lexicon = get_cached_lexicon(lexicon_path)
    view, native_top12, unseen_tokens, opponent_size = _root_context(root, lexicon)
    py_moves = generate_plays(view.board, view.rack, view.lexicon)
    py_top12 = _rank_search_candidates(py_moves, view, candidates=12,
                                       candidate_pool="equity_score_union")[:12]
    if [move_identity(x) for x in native_top12] != [move_identity(x) for x in py_top12]:
        raise RuntimeError("M736 native/Python support parity failed")
    key = f"M736:worlds:{root['seed']}:{root['turn_index']}"
    root_seed = int.from_bytes(hashlib.sha256(key.encode("ascii")).digest()[:8], "little")
    rng = random.Random(root_seed)
    worlds = []
    for index in range(8):
        rack = rng.sample(unseen_tokens, opponent_size)
        seed_payload = f"M736:evaluator:{root_seed}:{index}".encode("ascii")
        eval_seed = int.from_bytes(hashlib.sha256(seed_payload).digest()[:8], "little")
        worlds.append({"rack": rack, "evaluator_seed": eval_seed})
    before = serialize_view(view)

    def scalar():
        return [[native_diagnostic_depth2_trial_value(
            view, move, world["rack"], seed=world["evaluator_seed"],
            transition="legal_state", reply_model="max_score",
        ) for world in worlds] for move in native_top12]

    def batch():
        return native_diagnostic_depth2_trial_values(view, native_top12, worlds)

    warm_scalar, warm_batch = scalar(), batch()
    if warm_scalar != warm_batch:
        raise RuntimeError("M736 batch values differ from scalar values")
    scalar_times, batch_times = [], []
    for round_index in range(round_count):
        order = ("scalar", "batch") if (round_index + root["seed"]) % 2 == 0 else ("batch", "scalar")
        for mode in order:
            start = time.perf_counter()
            values = scalar() if mode == "scalar" else batch()
            elapsed = time.perf_counter() - start
            if values != warm_scalar:
                raise RuntimeError(f"M736 {mode} timing round changed evaluator values")
            (scalar_times if mode == "scalar" else batch_times).append(elapsed)
    if serialize_view(view) != before:
        raise AssertionError("M736 benchmark mutated public view")
    return {"seed": root["seed"], "turn_index": root["turn_index"],
            "branch_band": root["branch_band"], "legal_move_count": root["legal_move_count"],
            "candidate_count": len(native_top12), "world_count": len(worlds),
            "values_bit_exact": True, "public_view_unchanged": True,
            "scalar_seconds": scalar_times, "batch_seconds": batch_times,
            "scalar_median_seconds": statistics.median(scalar_times),
            "batch_median_seconds": statistics.median(batch_times),
            "throughput_ratio": statistics.median(scalar_times)/statistics.median(batch_times),
            "world_seed_sha256": hashlib.sha256(",".join(
                str(w["evaluator_seed"]) for w in worlds).encode("ascii")).hexdigest()}


def run_worker(request: Path, result: Path) -> None:
    payload = json.loads(request.read_text(encoding="utf-8"))
    output = evaluate_fixture(payload["root"], payload["lexicon_path"], payload["round_count"])
    atomic(result, output)


def run() -> dict:
    frozen = verify()
    output = EXP / "M-736_tier2_results.json"
    roots_path = EXP / "M-736_fixture_roots.json"
    if output.exists() or roots_path.exists():
        raise FileExistsError("M736 outputs exist; refusing a second invocation")
    started, deadline = time.monotonic(), time.monotonic()+MAX_TOTAL
    cohort = collect_roots(frozen["runtime"]["lexicon_path"])
    atomic(roots_path, cohort)
    results = []
    for root in cohort["roots"]:
        key = f"root-{root['seed']}-{root['turn_index']}"
        WORKERS.mkdir(parents=True, exist_ok=True)
        req, result = WORKERS/f"{key}.request.json", WORKERS/f"{key}.result.json"
        state, log = WORKERS/f"{key}.state.json", WORKERS/f"{key}.log"
        if any(p.exists() for p in (req, result, state, log)):
            raise FileExistsError(f"M736 worker artifact exists: {key}")
        atomic(req, {"root": root, "lexicon_path": frozen["runtime"]["lexicon_path"],
                     "round_count": 3})
        timeout = min(MAX_ROOT, deadline-time.monotonic())
        if timeout <= 0:
            raise TimeoutError("M736 aggregate 900s cap reached")
        cmd = [sys.executable, str(Path(__file__).resolve()), "--worker",
               "--request", str(req), "--result", str(result)]
        status = supervise_panel(cmd, cwd=ROOT, state_path=state, log_path=log,
                                 timeout_seconds=timeout)
        if status["status"] != "COMPLETE" or not result.is_file():
            raise RuntimeError(f"M736 root worker failed: {status['status']}")
        row = json.loads(result.read_text(encoding="utf-8"))
        row["worker_state"] = str(state.relative_to(EXP))
        results.append(row)
    ratios = [row["throughput_ratio"] for row in results]
    median_ratio = statistics.median(ratios)
    parity = all(row["values_bit_exact"] for row in results)
    per_root_gate = all(value >= 1.0 for value in ratios)
    payload = {"experiment": "M736", "status": "TIER2_COMPLETE",
               "cohort_sha256": cohort["cohort_sha256"], "root_count": len(results),
               "branch_quotas": {band: sum(row["branch_band"] == band for row in results)
                                 for band in ("low", "medium", "high")},
               "exact_value_parity": parity, "median_throughput_ratio": median_ratio,
               "per_root_min_ratio": min(ratios), "per_root_gate": per_root_gate,
               "advancement": parity and median_ratio >= 1.25 and per_root_gate,
               "results": results, "elapsed_seconds": time.monotonic()-started,
               "source_freeze_sha256": sha(FREEZE),
               "interpretation": "fixed-world correctness/performance feasibility only; no playing-strength inference"}
    if len(results) != 6 or payload["branch_quotas"] != {"low": 2, "medium": 2, "high": 2}:
        raise AssertionError("M736 quota accounting failed")
    if payload["elapsed_seconds"] > MAX_TOTAL:
        raise TimeoutError("M736 aggregate time cap exceeded")
    atomic(output, payload)
    return {k: v for k, v in payload.items() if k != "results"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--request", type=Path)
    parser.add_argument("--result", type=Path)
    args = parser.parse_args()
    if args.worker:
        if not args.request or not args.result:
            parser.error("--worker requires --request and --result")
        run_worker(args.request, args.result)
    elif args.run:
        print(json.dumps(run(), indent=2))
    else:
        parser.error("choose --run or --worker")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
