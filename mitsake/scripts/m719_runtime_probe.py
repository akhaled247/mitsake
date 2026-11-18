"""One-shot parent-bounded M719 seed-free 1,536-call runtime probe."""
from __future__ import annotations

import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-719_runtime_probe.json"
WORK = EXP / "M-719_runtime_probe.worker.json"
PYTHON = Path(sys.executable)
FIXTURE_SEED = 7190001
ROOT_CAP = 180.0
RSS_CAP = 512 * 1024 * 1024
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))


def worker() -> None:
    import math
    from scrabble_engine.agents import GreedyAgent, RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m714_value_distillation import RidgeValueModel, action_features
    from scrabble_engine.m719_pairwise_ranker import PairwiseRanker
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=FIXTURE_SEED)
    delegates = ([GreedyAgent(), RandomAgent(seed=FIXTURE_SEED * 2 + 1)]
                 if FIXTURE_SEED % 2 == 0 else
                 [RandomAgent(seed=FIXTURE_SEED * 2), GreedyAgent()])
    chosen = None
    for ply in range(120):
        if game.over:
            break
        view = game.public_view()
        legal = generate_plays(view.board, view.rack, lexicon)
        if (8 <= ply <= 40 and 1 <= view.bag_count <= 80 and len(view.rack) == 7
                and view.opponent_rack_size > 0 and 12 <= len(legal) <= 40):
            chosen = (view, legal, game.consecutive_zeros, game.scores[:],
                      [dict(event) for event in game.history], len(game.history))
            break
        game.apply(delegates[game.turn].choose(view))
        game.assert_tile_invariant()
    if chosen is None:
        raise RuntimeError("fixed M719 seed-free fixture had no eligible root")
    view, legal, zeros, scores, history, turn = chosen
    from m310_candidate_audit import _placements_key, _rank_search_candidates

    started = time.perf_counter()
    py = _rank_search_candidates(legal, view, candidates=12,
                                 candidate_pool="equity_score_union")[:12]
    from scrabble_engine.native_bridge import native_rank_search_candidates
    native = native_rank_search_candidates(view, candidates=12,
                                           candidate_pool="equity_score_union")[:12]
    keys = [_placements_key(move) for move in native]
    if len(keys) != 12 or len(set(keys)) != 12 or keys != [_placements_key(move) for move in py]:
        raise RuntimeError("M719 seed-free fixture failed Python/native top-12 parity")
    features = [action_features(view, move, len(legal)) for move in native]
    model_doc = json.loads((EXP / "M-719_model_freeze.json").read_text(encoding="utf-8"))
    model_data = model_doc["model"]
    ranker = PairwiseRanker(tuple(model_data["mean"]), tuple(model_data["scale"]),
                            tuple(model_data["weights"]))
    m714_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))
    ridge_data = m714_doc["model"]
    ridge = RidgeValueModel(tuple(ridge_data["mean"]), tuple(ridge_data["scale"]),
                            tuple(ridge_data["weights"]), float(ridge_data["intercept"]),
                            float(ridge_data["alpha"]))
    inference_start = time.perf_counter()
    ranker.rank(features)
    [ridge.predict(x) for x in features]
    inference_ms = (time.perf_counter() - inference_start) * 1000

    tokens = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    world_seed = FIXTURE_SEED * 1009 + turn
    eval_seed = FIXTURE_SEED * 2027 + turn
    before = view.board.fingerprint()
    calls = 0
    for wi in range(128):
        hand = random.Random(world_seed + wi * 0x9E3779B1).sample(tokens,
                                                                  view.opponent_rack_size)
        for move in native:
            value = native_diagnostic_depth2_trial_value(
                view, move, hand, seed=eval_seed + wi, consecutive_zeros=zeros,
                transition="legal_state", reply_model="max_score")
            if not math.isfinite(value):
                raise RuntimeError("M719 runtime probe returned a nonfinite reference value")
            calls += 1
    elapsed = time.perf_counter() - started
    if calls != 1536 or view.board.fingerprint() != before:
        raise RuntimeError("M719 runtime probe call-count or immutability failure")
    WORK.write_text(json.dumps({
        "status": "PASS", "fixture_seed": FIXTURE_SEED, "turn": turn,
        "legal_count": len(legal), "candidate_count": len(native), "calls": calls,
        "elapsed_seconds": elapsed, "model_inference_ms": inference_ms,
        "python_native_top12_parity": True, "finite_values": True,
        "board_immutable": True,
    }, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M719 runtime probe artifact")
    process = subprocess.Popen([str(PYTHON), str(Path(__file__).resolve()), "--worker"], cwd=ROOT)
    try:
        import psutil

        monitored = psutil.Process(process.pid)
        started = time.monotonic()
        peak = 0
        while process.poll() is None:
            try:
                peak = max(peak, monitored.memory_info().rss)
            except psutil.Error:
                pass
            elapsed = time.monotonic() - started
            if peak > RSS_CAP:
                process.kill()
                raise MemoryError(f"M719 worker exceeded 512MiB RSS ({peak} bytes)")
            if elapsed > ROOT_CAP:
                process.kill()
                raise TimeoutError("M719 seed-free root exceeded 180-second cap")
            time.sleep(0.05)
        if process.returncode != 0 or not WORK.is_file():
            raise RuntimeError(f"M719 runtime worker failed (exit={process.returncode})")
        report = json.loads(WORK.read_text(encoding="utf-8"))
        report.update({"peak_worker_rss_bytes": peak, "wall_cap_seconds": ROOT_CAP,
                       "rss_cap_bytes": RSS_CAP})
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
