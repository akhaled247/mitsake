"""One-shot seed-free M722 full-legal 9,856-call feasibility gate."""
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
OUT = EXP / "M-722_runtime_probe.json"
WORK = EXP / "M-722_runtime_probe.worker.json"
PYTHON = Path(sys.executable)
FIXTURE_FRAME = range(7220001, 7220021)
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
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent, _rank_search_candidates
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m722_equal_call_screen import (
        DISCOVERY_CALLS, VALIDATION_WORLDS, discovery_world_counts, make_result_shell,
        screen_actions,
    )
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
            raise TimeoutError("M722 fixed fixture scan exceeded 600 seconds")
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
        raise RuntimeError("M722 fixed seed-free pool had no eligible public root")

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
        raise RuntimeError("M722 fixture replay did not reproduce captured public root")

    root_start = time.perf_counter()
    legal = generate_plays(view.board, view.rack, lexicon)
    legal_keys = [_placements_key(move) for move in legal]
    if not 12 <= len(legal) <= 300 or len(set(legal_keys)) != len(legal_keys):
        raise RuntimeError("M722 fixture has invalid or duplicate Python legal actions")
    py_order = _rank_search_candidates(legal, view, candidates=len(legal),
                                       candidate_pool="equity_score_union")
    native_order = native_rank_search_candidates(view, candidates=len(legal),
                                                  candidate_pool="equity_score_union")
    native_legal = native_list_plays(view.board, view.rack, lexicon)
    py_keys, native_keys = [_placements_key(m) for m in py_order], [_placements_key(m) for m in native_order]
    native_legal_keys = [_placements_key(m) for m in native_legal]
    if (len(native_order) != len(legal) or native_keys != py_keys
            or len(native_legal_keys) != len(legal) or set(native_legal_keys) != set(legal_keys)):
        raise RuntimeError("M722 Python/native all-legal order or legality parity failed")
    control = native_order[:12]
    if len(control) != 12 or len({_placements_key(m) for m in control}) != 12:
        raise RuntimeError("M722 native equity-score-union prefix is not 12 unique actions")
    broad_counts = discovery_world_counts(len(native_order))
    control_counts = [DISCOVERY_CALLS // 12] * 12
    key = lambda actions: [[list(p) for p in _placements_key(move)] for move in actions]
    row = make_result_shell(captured, key(native_order), broad_counts, key(control), control_counts)
    shell_bytes = len(json.dumps(row, allow_nan=False))

    tile_pool = [tile for tile, count in sorted(view.unseen.items()) for _ in range(count)]
    identity = f"M722:{seed}:{turn}"
    discovery_worlds, validation_worlds = [], []
    for wi in range(400):
        wid = digest(f"{identity}:discovery:{wi}")
        eid = digest(f"{identity}:discovery-eval:{wi}")
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        discovery_worlds.append((hand, eid, wid))
    for wi in range(VALIDATION_WORLDS):
        wid = digest(f"{identity}:validation:{wi}")
        eid = digest(f"{identity}:validation-eval:{wi}")
        hand = random.Random(wid).sample(tile_pool, view.opponent_rack_size)
        validation_worlds.append((hand, eid, wid))
    if ({w[2] for w in discovery_worlds} & {w[2] for w in validation_worlds}
            or {w[1] for w in discovery_worlds} & {w[1] for w in validation_worlds}):
        raise RuntimeError("M722 discovery/validation random streams overlap")
    if (len({w[2] for w in discovery_worlds}) != len(discovery_worlds)
            or len({w[1] for w in discovery_worlds}) != len(discovery_worlds)
            or len({w[2] for w in validation_worlds}) != len(validation_worlds)
            or len({w[1] for w in validation_worlds}) != len(validation_worlds)):
        raise RuntimeError("M722 world/evaluator stream contains duplicate identities")

    calls = 0

    def evaluate(action, world):
        nonlocal calls
        if time.perf_counter() - root_start > ROOT_CAP:
            raise TimeoutError("M722 complete 9,856-call root exceeded 180 seconds")
        hand, eval_seed, _ = world
        value = native_diagnostic_depth2_trial_value(
            view, action, hand, seed=eval_seed,
            consecutive_zeros=view.consecutive_zeros,
            transition="legal_state", reply_model="max_score")
        calls += 1
        return float(value)

    board_before = view.board.fingerprint()
    result = screen_actions(native_order, control, discovery_worlds,
                            validation_worlds, evaluate)
    elapsed = time.perf_counter() - root_start
    if elapsed > ROOT_CAP:
        raise TimeoutError("M722 full root workload exceeded the 180-second cap")
    if result["calls"] != 9856 or calls != 9856:
        raise RuntimeError("M722 runtime call count differs from amended preregistration")
    if view.board.fingerprint() != board_before:
        raise RuntimeError("M722 native evaluation mutated the root board")
    WORK.write_text(json.dumps({
        "status": "PASS", "fixture_seed": seed, "turn": turn,
        "search_seat": seat, "opponent_profile": profile,
        "games_scanned": games_scanned + 1, "legal_count": len(legal),
        "broad_world_counts_min_max": [min(broad_counts), max(broad_counts)],
        "calls": calls, "result_shell_bytes": shell_bytes,
        "all_legal_python_native_order_parity": True,
        "native_legal_set_parity": True, "shared_discovery_worlds": True,
        "independent_validation_worlds": True, "board_immutable": True,
        "numeric_values_persisted": False,
        "root_seconds": elapsed, "fixture_scan_seconds": time.perf_counter() - started - elapsed,
    }, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M722 runtime artifact")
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
                           "total_calls_per_preregistration_amendment_01": 9856})
            report["probe_sha256"] = hashlib.sha256(
                json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, indent=2))
            return
        failed = {"experiment": "M722", "status": "FAIL_STOP", "reason": failure,
                  "elapsed_seconds": time.monotonic() - started,
                  "peak_worker_rss_bytes": peak,
                  "caps": {"fixture_scan_seconds": SCAN_CAP, "root_seconds": ROOT_CAP,
                           "rss_bytes": RSS_CAP},
                  "numeric_values_persisted": False,
                  "target_seeds_reserved": False}
        failed["probe_sha256"] = hashlib.sha256(
            json.dumps(failed, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        OUT.write_text(json.dumps(failed, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError(f"M722 stops before source reservation: {failure}")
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
