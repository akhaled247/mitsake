"""Find a frozen SearchAgent fixture and run M721's one-root runtime gate."""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-721_runtime_probe.json"
WORK = EXP / "M-721_runtime_probe.worker.json"
PYTHON = Path(sys.executable)
FIXTURE_FRAME = range(7210001, 7210021)
SCAN_CAP, ROOT_CAP = 600.0, 180.0
RSS_CAP = 512 * 1024 * 1024
CONFIG = {"candidates": 6, "trials": 4, "exact_endgame": True, "rollout_depth": 1,
          "rollout_utility": "legacy", "reply_eval": "max_score",
          "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))


class RootCaptured(Exception):
    pass


class CaptureSearch:
    def __init__(self, game, search, root_box, opponent_profile):
        self.game, self.search, self.root_box = game, search, root_box
        self.opponent_profile = opponent_profile

    def choose(self, view):
        from scrabble_engine.moves import generate_plays
        game = self.game
        turn = len(game.history)
        if not self.root_box and 8 <= turn <= 40:
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if (1 <= view.bag_count <= 80 and len(view.rack) == 7
                    and view.opponent_rack_size > 0 and 12 <= len(plays) <= 300):
                self.root_box.update({"source_seed": int(game.seed), "turn_index": int(turn),
                                      "player": int(view.player), "search_seat": int(view.player),
                                      "opponent_profile": self.opponent_profile})
                raise RootCaptured
        return self.search.choose(view)


def worker() -> None:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent, _rank_search_candidates
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m714_value_distillation import RidgeValueModel, action_features
    from scrabble_engine.m719_pairwise_ranker import PairwiseRanker
    from scrabble_engine.m721_transfer import make_result_shell
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates
    from m310_candidate_audit import _placements_key

    scan_started = time.perf_counter()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    model_pair_doc = json.loads((EXP / "M-719_model_freeze.json").read_text(encoding="utf-8"))["model"]
    model_ridge_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))["model"]
    pair = PairwiseRanker(tuple(model_pair_doc["mean"]), tuple(model_pair_doc["scale"]),
                          tuple(model_pair_doc["weights"]))
    ridge = RidgeValueModel(tuple(model_ridge_doc["mean"]), tuple(model_ridge_doc["scale"]),
                            tuple(model_ridge_doc["weights"]), float(model_ridge_doc["intercept"]),
                            float(model_ridge_doc["alpha"]))
    found = None
    games_scanned = 0
    for seed in FIXTURE_FRAME:
        if time.perf_counter() - scan_started > SCAN_CAP:
            raise TimeoutError("M721 20-seed fixture scan exceeded 600 seconds")
        ordinal = seed - FIXTURE_FRAME.start
        search_seat = ordinal % 2
        opponent_profile = "greedy" if (ordinal // 2) % 2 == 0 else "random"
        game = Game.new(lexicon, seed=seed)
        search = SearchAgent(seed=seed, **CONFIG)
        opponent = GreedyAgent() if opponent_profile == "greedy" else RandomAgent(seed=seed * 2 + 1)
        root_box = {}
        agents = [None, None]
        agents[search_seat] = CaptureSearch(game, search, root_box, opponent_profile)
        agents[1 - search_seat] = opponent
        try:
            while not game.over and len(game.history) < 120:
                game.apply(agents[game.turn].choose(game.public_view()))
                game.assert_tile_invariant()
        except RootCaptured:
            found = (seed, len(game.history), search_seat, opponent_profile)
            break
        games_scanned += 1
    if found is None:
        raise RuntimeError("M721 fixed 20-seed pool had no eligible SearchAgent root")

    seed, turn, search_seat, profile = found
    game = Game.new(lexicon, seed=seed)
    search = SearchAgent(seed=seed, **CONFIG)
    opponent = GreedyAgent() if profile == "greedy" else RandomAgent(seed=seed * 2 + 1)
    agents = [None, None]
    agents[search_seat], agents[1-search_seat] = search, opponent
    for _ in range(turn):
        game.apply(agents[game.turn].choose(game.public_view()))
        game.assert_tile_invariant()
    view = game.public_view()
    if game.turn != search_seat or len(game.history) != turn:
        raise AssertionError("M721 fixture replay did not reconstruct captured SearchAgent root")
    root_started = time.perf_counter()
    legal = generate_plays(view.board, view.rack, lexicon)
    py = _rank_search_candidates(legal, view, candidates=12,
                                 candidate_pool="equity_score_union")[:12]
    native = native_rank_search_candidates(view, candidates=12,
                                           candidate_pool="equity_score_union")[:12]
    if len(native) != 12 or [_placements_key(m) for m in native] != [_placements_key(m) for m in py]:
        raise RuntimeError("M721 fixture failed Python/native top-12 parity")
    features = [action_features(view, move, len(legal)) for move in native]
    keys = [[list(p) for p in _placements_key(move)] for move in native]
    infer_started = time.perf_counter()
    pair_scores = pair.scores(features)
    ridge_scores = [ridge.predict(row) for row in features]
    inference_ms = (time.perf_counter() - infer_started) * 1000.0
    shell = make_result_shell({"source_seed": seed, "turn_index": turn, "player": view.player,
                               "search_seat": search_seat, "opponent_profile": profile},
                              keys, pair_scores, ridge_scores,
                              [float(row[0]) for row in features])
    shell_bytes = len(json.dumps(shell, allow_nan=False))
    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    world_base = seed * 1009 + turn
    eval_base = seed * 2027 + turn
    before = view.board.fingerprint()
    calls = 0
    for wi in range(128):
        if time.perf_counter() - root_started > ROOT_CAP:
            raise TimeoutError("M721 runtime root exceeded 180 seconds")
        hand = random.Random(world_base + wi * 0x9E3779B1).sample(unseen, view.opponent_rack_size)
        for move in native:
            value = native_diagnostic_depth2_trial_value(
                view, move, hand, seed=eval_base + wi,
                consecutive_zeros=view.consecutive_zeros,
                transition="legal_state", reply_model="max_score")
            if not math.isfinite(value):
                raise RuntimeError("M721 runtime probe returned nonfinite value")
            calls += 1
    elapsed = time.perf_counter() - root_started
    if calls != 1536 or view.board.fingerprint() != before:
        raise RuntimeError("M721 runtime probe call-count or immutability failure")
    WORK.write_text(json.dumps({
        "status": "PASS", "fixture_seed": seed, "turn": turn,
        "search_seat": search_seat, "opponent_profile": profile,
        "games_scanned": games_scanned + 1, "legal_count": len(legal),
        "candidate_count": 12, "calls": calls, "result_shell_bytes": shell_bytes,
        "pairwise_inference_ms": inference_ms, "root_seconds": elapsed,
        "python_native_top12_parity": True, "finite_reference_values": True,
        "board_immutable": True, "numeric_values_persisted": False,
        "fixture_scan_seconds": time.perf_counter() - scan_started - elapsed,
    }, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M721 runtime probe")
    process = subprocess.Popen([str(PYTHON), str(Path(__file__).resolve()), "--worker"], cwd=ROOT)
    try:
        import psutil

        monitored = psutil.Process(process.pid)
        started = time.monotonic(); peak = 0
        while process.poll() is None:
            try:
                peak = max(peak, monitored.memory_info().rss)
            except psutil.Error:
                pass
            if peak > RSS_CAP:
                process.kill()
                raise MemoryError(f"M721 worker exceeded 512MiB RSS ({peak} bytes)")
            if time.monotonic() - started > SCAN_CAP + ROOT_CAP:
                process.kill()
                raise TimeoutError("M721 parent exceeded fixture-scan plus root caps")
            time.sleep(0.05)
        if process.returncode != 0 or not WORK.is_file():
            raise RuntimeError(f"M721 runtime worker failed (exit={process.returncode})")
        report = json.loads(WORK.read_text(encoding="utf-8"))
        report.update({"peak_worker_rss_bytes": peak, "fixture_scan_cap_seconds": SCAN_CAP,
                       "root_cap_seconds": ROOT_CAP, "rss_cap_bytes": RSS_CAP})
        report["probe_sha256"] = hashlib.sha256(
            json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        WORK.unlink()
        print(json.dumps(report, indent=2))
    except BaseException:
        if process.poll() is None:
            process.kill()
        process.wait()
        if WORK.exists():
            WORK.unlink()
        raise


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        main()
