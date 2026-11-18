"""One-shot seed-free M724 full-legal 9,856-call feasibility gate."""
from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-724_runtime_probe_attempt02.json"
WORK = EXP / "M-724_runtime_probe_attempt02.worker.json"
PYTHON = Path(sys.executable)
FIXTURE_FRAME = range(7240101, 7240121)
SCAN_CAP, ROOT_CAP = 600.0, 180.0
RSS_CAP = 512 * 1024 * 1024
SEARCH_CONFIG = {
    "candidates": 6, "trials": 4, "exact_endgame": True, "rollout_depth": 1,
    "rollout_utility": "legacy", "reply_eval": "max_score",
    "reject_score_sacrifice_override": True, "candidate_pool": "equity",
}
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))


def digest(value: str) -> int:
    return int.from_bytes(hashlib.sha256(value.encode("ascii")).digest()[:8], "little")


class RootCaptured(Exception):
    pass


class CaptureSearch:
    def __init__(self, game, search, profile: str):
        self.game, self.search, self.profile = game, search, profile

    def choose(self, view):
        from scrabble_engine.moves import generate_plays

        turn = len(self.game.history)
        if not self.game.over and 8 <= turn <= 40:
            legal = generate_plays(view.board, view.rack, view.lexicon)
            if (1 <= view.bag_count <= 80 and len(view.rack) == 7
                    and view.opponent_rack_size > 0 and 12 <= len(legal) <= 300):
                self.game.assert_tile_invariant()
                raise RootCaptured({
                    "source_seed": int(self.game.seed), "turn_index": int(turn),
                    "search_seat": int(view.player), "opponent_profile": self.profile,
                })
        return self.search.choose(view)


def worker() -> None:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m724_successive_halving import TOTAL_CALLS, VALIDATION_WORLDS, run_paired_race
    from scrabble_engine.m724_candidate_support import validate_top12_support
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import (
        native_diagnostic_depth2_trial_value, native_list_plays, native_rank_search_candidates,
    )
    from m310_candidate_audit import _placements_key

    started = time.perf_counter()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    captured, games_scanned = None, 0
    for seed in FIXTURE_FRAME:
        if time.perf_counter() - started > SCAN_CAP:
            raise TimeoutError("M724 fixed fixture scan exceeded 600 seconds")
        ordinal = seed - FIXTURE_FRAME.start
        seat = ordinal % 2
        profile = "greedy" if ordinal // 2 % 2 == 0 else "random"
        game = Game.new(lexicon, seed=seed)
        search = SearchAgent(seed=seed, **SEARCH_CONFIG)
        opponent = GreedyAgent() if profile == "greedy" else RandomAgent(seed=seed * 2 + 1)
        agents = [None, None]
        agents[seat] = CaptureSearch(game, search, profile)
        agents[1 - seat] = opponent
        try:
            while not game.over and len(game.history) < 120:
                game.apply(agents[game.turn].choose(game.public_view()))
                game.assert_tile_invariant()
        except RootCaptured as result:
            captured = result.args[0]
            break
        games_scanned += 1
    if captured is None:
        raise RuntimeError("M724 fixed seed-free pool had no eligible public root")

    seed, turn = captured["source_seed"], captured["turn_index"]
    seat, profile = captured["search_seat"], captured["opponent_profile"]
    game = Game.new(lexicon, seed=seed)
    search = SearchAgent(seed=seed, **SEARCH_CONFIG)
    opponent = GreedyAgent() if profile == "greedy" else RandomAgent(seed=seed * 2 + 1)
    agents = [None, None]
    agents[seat], agents[1 - seat] = search, opponent
    for _ in range(turn):
        game.apply(agents[game.turn].choose(game.public_view()))
        game.assert_tile_invariant()
    view = game.public_view()
    if game.turn != seat or len(game.history) != turn:
        raise RuntimeError("M724 fixture replay did not reproduce captured public root")

    root_start = time.perf_counter()
    legal = generate_plays(view.board, view.rack, lexicon)
    legal_keys = [_placements_key(move) for move in legal]
    if not 12 <= len(legal) <= 300 or len(set(legal_keys)) != len(legal_keys):
        raise RuntimeError("M724 fixture has invalid or duplicate Python legal actions")
    native_legal = native_list_plays(view.board, view.rack, lexicon)
    python_keys = [_placements_key(m) for m in legal]
    native_legal_keys = [_placements_key(m) for m in native_legal]
    prefix = native_rank_search_candidates(view, candidates=12,
                                            candidate_pool="equity_score_union")
    prefix_keys = [_placements_key(m) for m in prefix]
    parity = validate_top12_support(python_keys, native_legal_keys, prefix_keys)
    control = prefix
    row = {"candidate_count": 12, "treatment_discovery_calls": 192,
           "control_discovery_calls": 192, "validation_calls": 256,
           "total_calls": TOTAL_CALLS, "values": None}
    shell_bytes = len(json.dumps(row, allow_nan=False))

    tile_pool = [tile for tile, count in sorted(view.unseen.items()) for _ in range(count)]
    identity = f"M724:{seed}:{turn}"
    treatment_stages, control_worlds, validation_worlds = [], [], []
    for stage, count in enumerate((4, 8, 16, 24)):
        worlds = []
        for wi in range(count):
            wid = digest(f"{identity}:treatment-{stage}-rack:{wi}")
            eid = digest(f"{identity}:treatment-{stage}-eval:{wi}")
            hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
            worlds.append((hand, eid, wid))
        treatment_stages.append(worlds)
    for wi in range(16):
        wid = digest(f"{identity}:control-rack:{wi}")
        eid = digest(f"{identity}:control-eval:{wi}")
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        control_worlds.append((hand, eid, wid))
    for wi in range(VALIDATION_WORLDS):
        wid = digest(f"{identity}:validation:{wi}")
        eid = digest(f"{identity}:validation-eval:{wi}")
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        validation_worlds.append((hand, eid, wid))
    discovery_worlds = [w for stage in treatment_stages for w in stage] + control_worlds
    if ({w[2] for w in discovery_worlds} & {w[2] for w in validation_worlds}
            or {w[1] for w in discovery_worlds} & {w[1] for w in validation_worlds}):
        raise RuntimeError("M724 discovery/validation random streams overlap")
    if (len({w[2] for w in discovery_worlds}) != len(discovery_worlds)
            or len({w[1] for w in discovery_worlds}) != len(discovery_worlds)
            or len({w[2] for w in validation_worlds}) != len(validation_worlds)
            or len({w[1] for w in validation_worlds}) != len(validation_worlds)):
        raise RuntimeError("M724 world/evaluator stream contains duplicate identities")

    calls = 0

    def evaluate(action, world):
        nonlocal calls
        if time.perf_counter() - root_start > ROOT_CAP:
            raise TimeoutError("M724 complete 640-call root exceeded 180 seconds")
        hand, eval_seed, _ = world
        value = native_diagnostic_depth2_trial_value(
            view, action, hand, seed=eval_seed,
            consecutive_zeros=view.consecutive_zeros,
            transition="legal_state", reply_model="max_score")
        calls += 1
        return float(value)

    board_before = view.board.fingerprint()
    result = run_paired_race(control, treatment_stages, control_worlds,
                             validation_worlds, evaluate)
    elapsed = time.perf_counter() - root_start
    if elapsed > ROOT_CAP:
        raise TimeoutError("M724 full root workload exceeded the 180-second cap")
    if result["calls"] != TOTAL_CALLS or calls != TOTAL_CALLS:
        raise RuntimeError("M724 runtime call count differs from preregistration")
    if view.board.fingerprint() != board_before:
        raise RuntimeError("M724 native evaluation mutated the root board")
    WORK.write_text(json.dumps({
        "status": "PASS", "fixture_seed": seed, "turn": turn,
        "search_seat": seat, "opponent_profile": profile,
        "games_scanned": games_scanned + 1, "legal_count": len(legal),
        "treatment_stage_world_counts": [len(stage) for stage in treatment_stages],
        "calls": calls, "result_shell_bytes": shell_bytes,
        "parity_checks": parity,
        "shared_discovery_worlds": True,
        "independent_validation_worlds": True, "board_immutable": True,
        "numeric_values_persisted": False,
        "root_seconds": elapsed, "fixture_scan_seconds": time.perf_counter() - started - elapsed,
    }, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M724 runtime artifact")
    process = subprocess.Popen([str(PYTHON), str(Path(__file__).resolve()), "--worker"], cwd=ROOT)
    peak, started = 0, time.monotonic()
    failure = None
    try:
        import psutil
        monitored = psutil.Process(process.pid)
        while process.poll() is None:
            try:
                peak = max(peak, monitored.memory_info().rss)
            except psutil.Error:
                pass
            if peak > RSS_CAP:
                process.kill(); failure = f"worker RSS cap exceeded ({peak} bytes)"; break
            if time.monotonic() - started > SCAN_CAP + ROOT_CAP:
                process.kill(); failure = "parent fixture-scan plus root cap exceeded"; break
            time.sleep(0.05)
        process.wait()
        if process.returncode != 0 or not WORK.is_file():
            failure = failure or f"runtime worker failed (exit={process.returncode})"
        if failure is None:
            report = json.loads(WORK.read_text(encoding="utf-8"))
            report.update({"peak_worker_rss_bytes": peak, "fixture_scan_cap_seconds": SCAN_CAP,
                           "root_cap_seconds": ROOT_CAP, "rss_cap_bytes": RSS_CAP,
                           "registered_total_calls_per_root": 640})
            report["probe_sha256"] = hashlib.sha256(
                json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, indent=2))
            return
        failed = {"experiment": "M724", "status": "FAIL_STOP", "reason": failure,
                  "elapsed_seconds": time.monotonic() - started,
                  "peak_worker_rss_bytes": peak,
                  "caps": {"fixture_scan_seconds": SCAN_CAP, "root_seconds": ROOT_CAP,
                           "rss_bytes": RSS_CAP},
                  "numeric_values_persisted": False,
                  "target_seeds_reserved": False}
        failed["probe_sha256"] = hashlib.sha256(
            json.dumps(failed, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        OUT.write_text(json.dumps(failed, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError(f"M724 stops before source reservation: {failure}")
    finally:
        if process.poll() is None:
            process.kill(); process.wait()
        if WORK.exists():
            WORK.unlink()


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        main()
