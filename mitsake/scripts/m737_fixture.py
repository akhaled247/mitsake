"""One-shot local M737 decision-latency and legality feasibility fixture."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-737_source_freeze_v03.json"
RES = EXP / "M-737_fixture_reservation_v03.json"
FRAME = range(7370201, 7370221)
QUOTA = 6
TOTAL_CAP = 900.0
ROOT_CAP = 180.0
WORKERS = EXP / "worker-state" / "M-737-v03"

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


def verify_inputs() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_TIER2" or digest != canonical(body):
        raise RuntimeError("M737 freeze checksum/status invalid")
    for item in frozen["files"] + frozen["binaries"]:
        path = REPO / item["path"]
        if (not path.is_file() or path.stat().st_size != item["bytes"]
                or sha(path) != item["sha256"]):
            raise RuntimeError(f"M737 frozen input changed: {item['path']}")
    reservation = json.loads(RES.read_text(encoding="utf-8"))
    rb = dict(reservation)
    recorded = rb.pop("reservation_sha256", None)
    if (reservation.get("status") != "RESERVED_UNUSED" or recorded != canonical(rb)
            or reservation.get("implementation_freeze_sha256") != digest
            or reservation.get("fixture_frame") != [7370201, 7370220]):
        raise RuntimeError("M737 fixture reservation invalid/mismatched")
    return frozen


def _run_seed(seed: int, result_path: Path) -> None:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.m737_agent import BatchDiagnosticAgent

    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=seed)
    diagnostic = BatchDiagnosticAgent(seed=seed ^ 0x737)
    random_agents = [RandomAgent(seed=seed*2+seat, mode="plays") for seat in range(2)]
    captured: list[dict] = []

    class Capture:
        def __init__(self, seat: int):
            self.seat = seat

        def choose(self, view):
            if not captured and len(view.rack) == 7 and 8 <= view.bag_count <= 20 \
                    and view.opponent_rack_size > 0:
                legal = generate_plays(view.board, view.rack, view.lexicon)
                if len(legal) >= 12:
                    game.assert_tile_invariant()
                    before = serialize_view(view)
                    action = diagnostic.choose(view)
                    stats = dict(diagnostic.last_decision_stats)
                    if stats.get("mode") != "batch_diagnostic" or int(stats.get("worlds", 0)) != 4:
                        raise RuntimeError(f"M737 root did not complete the registered 4-world batch: {stats}")
                    if move_identity(action) not in {move_identity(x) for x in legal}:
                        raise RuntimeError("M737 action was illegal")
                    if serialize_view(view) != before:
                        raise RuntimeError("M737 decision mutated the public view")
                    elapsed = float(stats["elapsed_ms"])
                    if elapsed > 1200.0:
                        raise TimeoutError(f"M737 decision exceeded 1,200ms: {elapsed:.3f}")
                    branch = "low" if len(legal) < 100 else "higher"
                    captured.append({
                        "seed": seed, "turn_index": len(game.history),
                        "bag_count": int(view.bag_count),
                        "legal_move_count": len(legal), "branch_band": branch,
                        "mode": str(stats["mode"]), "worlds": int(stats["worlds"]),
                        "candidates": int(stats["candidates"]),
                        "elapsed_ms": elapsed,
                        "public_view_sha256": hashlib.sha256(before.encode("utf-8")).hexdigest(),
                        "action_legal": True, "public_view_unchanged": True,
                        "tile_invariant_before": True,
                    })
                    return action
            return random_agents[self.seat].choose(view)

    agents = [Capture(0), Capture(1)]
    play_match(game, lambda player: agents[player], max_turns=120)
    if not game.over:
        raise RuntimeError(f"M737 fixture game {seed} did not terminate")
    game.assert_tile_invariant()
    result = {"seed": seed, "game_terminal": True, "plies": len(game.history),
              "root_found": bool(captured), "decision": captured[0] if captured else None,
              "terminal_tile_invariant": True}
    atomic(result_path, result)


def run_worker(request: Path, result: Path) -> None:
    payload = json.loads(request.read_text(encoding="utf-8"))
    _run_seed(int(payload["seed"]), result)


def run() -> dict:
    frozen = verify_inputs()
    roots_path = EXP / "M-737_fixture_results_v03.json"
    if roots_path.exists():
        raise FileExistsError("M737 fixture output exists; refusing rerun")
    started, deadline = time.monotonic(), time.monotonic()+TOTAL_CAP
    games, decisions = [], []
    for seed in FRAME:
        WORKERS.mkdir(parents=True, exist_ok=True)
        key = f"seed-{seed}"
        req, result = WORKERS/f"{key}.request.json", WORKERS/f"{key}.result.json"
        state, log = WORKERS/f"{key}.state.json", WORKERS/f"{key}.log"
        if any(path.exists() for path in (req, result, state, log)):
            raise FileExistsError(f"M737 worker artifact exists: {key}")
        atomic(req, {"seed": seed})
        timeout = min(ROOT_CAP, deadline-time.monotonic())
        if timeout <= 0:
            raise TimeoutError("M737 aggregate 900s cap reached")
        command = [sys.executable, str(Path(__file__).resolve()), "--worker",
                   "--request", str(req), "--result", str(result)]
        status = supervise_panel(command, cwd=ROOT, state_path=state, log_path=log,
                                 timeout_seconds=timeout)
        games.append({"seed": seed, "worker_status": status["status"],
                      "elapsed_seconds": status.get("elapsed_seconds")})
        if status["status"] != "COMPLETE" or not result.is_file():
            raise RuntimeError(f"M737 fixture game worker failed: {status['status']}")
        row = json.loads(result.read_text(encoding="utf-8"))
        if row["root_found"]:
            decisions.append(row["decision"])
        if len(decisions) == QUOTA:
            break
    if len(decisions) != QUOTA:
        raise RuntimeError(f"M737 fixture quota failed: {len(decisions)}/6; retire frame")
    bands = {key: sum(row["branch_band"] == key for row in decisions)
             for key in ("low", "higher")}
    if sum(value > 0 for value in bands.values()) < 2:
        raise RuntimeError(f"M737 fixture did not span two branching ranges: {bands}")
    if any(row["elapsed_ms"] > 1200.0 or row["mode"] != "batch_diagnostic" or row["worlds"] != 4
           or not row["action_legal"] or not row["public_view_unchanged"] for row in decisions):
        raise RuntimeError("M737 registered decision feasibility gate failed")
    payload = {"experiment": "M737", "status": "TIER2_PASS",
               "fixture_frame": [7370201, 7370220], "games_attempted": len(games),
               "decision_count": len(decisions), "branch_counts": bands,
               "all_decisions_batch": True, "all_actions_legal": True,
               "all_decisions_within_1200ms": True, "decisions": decisions,
               "games": games, "elapsed_seconds": time.monotonic()-started,
               "source_freeze_sha256": sha(FREEZE),
               "interpretation": "local decision feasibility only; no equity or strength outcome retained"}
    if payload["elapsed_seconds"] > TOTAL_CAP:
        raise TimeoutError("M737 aggregate cap exceeded")
    atomic(roots_path, payload)
    return {key: value for key, value in payload.items() if key not in {"decisions", "games"}}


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
