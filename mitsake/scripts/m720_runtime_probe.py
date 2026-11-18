"""One-shot M720 fixture discovery, parity, and common-world runtime probe."""
from __future__ import annotations

import hashlib
import json
import math
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-720_runtime_probe.json"
WORK = EXP / "M-720_runtime_probe.worker.json"
PYTHON = Path(sys.executable)
FIXTURE_FRAME = range(7200001, 7200101)
FIXTURE_SCAN_CAP = 600.0
ROOT_CAP = 180.0
RSS_CAP = 512 * 1024 * 1024
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))


def worker() -> None:
    from scrabble_engine.agents import GreedyAgent, RandomAgent, _rank_search_candidates
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m714_value_distillation import action_features
    from scrabble_engine.m720_behavior_cell_support import (
        equity_top_support,
        select_behavior_cell_support,
    )
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import (
        native_diagnostic_depth2_trial_value,
        native_rank_search_candidates,
    )
    from m310_candidate_audit import _placements_key

    scan_started = time.perf_counter()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    chosen = None
    games_scanned = 0
    for seed in FIXTURE_FRAME:
        if time.perf_counter() - scan_started > FIXTURE_SCAN_CAP:
            raise TimeoutError("M720 fixture scan exceeded 600-second cap")
        game = Game.new(lexicon, seed=seed)
        captured = None
        if seed % 2 == 0:
            delegates = [GreedyAgent(), RandomAgent(seed=seed * 2 + 1)]
        else:
            delegates = [RandomAgent(seed=seed * 2), GreedyAgent()]
        while not game.over and len(game.history) < 120:
            view = game.public_view()
            ply = len(game.history)
            legal = generate_plays(view.board, view.rack, lexicon)
            if (8 <= ply <= 40 and 1 <= view.bag_count <= 80 and len(view.rack) == 7
                    and view.opponent_rack_size > 0 and 12 <= len(legal) <= 40):
                game.assert_tile_invariant()
                captured = (seed, ply, view, legal, game.consecutive_zeros)
                break
            game.apply(delegates[game.turn].choose(view))
            game.assert_tile_invariant()
        games_scanned += 1
        if captured is not None:
            chosen = captured
            break
        if not game.over:
            raise RuntimeError(f"M720 fixture source game incomplete at seed {seed}")
    if chosen is None:
        raise RuntimeError("M720 fixed 100-seed fixture pool had no eligible root")

    seed, ply, view, legal, zeros = chosen
    root_started = time.perf_counter()
    py_order = _rank_search_candidates(legal, view, candidates=len(legal),
                                       candidate_pool="equity_score_union")
    native_order = native_rank_search_candidates(view, candidates=len(legal),
                                                  candidate_pool="equity_score_union")
    if [_placements_key(m) for m in py_order] != [_placements_key(m) for m in native_order]:
        raise RuntimeError("M720 full legal support failed Python/native order parity")
    if len(py_order) != len(legal):
        raise RuntimeError("M720 frozen candidate order did not preserve all legal actions")
    features = [action_features(view, move, len(legal)) for move in py_order]
    treatment = select_behavior_cell_support(py_order, features)
    control = equity_top_support(py_order)
    union = list(dict.fromkeys((*treatment, *control)))
    if any(move not in legal for move in union):
        raise RuntimeError("M720 support contains an illegal move")

    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    world_base = 7200801 + seed * 31 + ply
    eval_base = 7200902 + seed * 37 + ply
    before = view.board.fingerprint()
    for world_index in range(128):
        if time.perf_counter() - root_started > ROOT_CAP:
            raise TimeoutError("M720 root reference exceeded 180-second cap")
        hand = random.Random(world_base + world_index * 0x9E3779B1).sample(
            unseen, view.opponent_rack_size)
        for action in union:
            value = native_diagnostic_depth2_trial_value(
                view, action, hand, seed=eval_base + world_index,
                consecutive_zeros=zeros, transition="legal_state", reply_model="max_score")
            if not math.isfinite(value):
                raise RuntimeError("M720 reference returned a nonfinite value")
    elapsed = time.perf_counter() - root_started
    if view.board.fingerprint() != before:
        raise RuntimeError("M720 native reference mutated the root board")
    report = {
        "experiment": "M720", "status": "PASS", "fixture_seed": seed,
        "fixture_turn": ply, "fixture_games_scanned": games_scanned,
        "legal_actions": len(legal), "treatment_support": len(treatment),
        "control_support": len(control), "union_support": len(union),
        "treatment_control_overlap": len(set(map(_placements_key, treatment))
                                          & set(map(_placements_key, control))),
        "treatment_cell_elites": 8,
        "calls": 128 * len(union), "calls_per_action": 128,
        "root_runtime_seconds": elapsed, "fixture_scan_seconds":
            time.perf_counter() - scan_started - elapsed,
        "python_native_full_order_parity": True, "physical_world_count": 128,
        "finite_values": True, "board_immutable": True,
        "numeric_values_persisted": False,
    }
    WORK.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M720 runtime probe artifact")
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
            if peak > RSS_CAP:
                process.kill()
                raise MemoryError(f"M720 worker exceeded 512MiB RSS ({peak} bytes)")
            if time.monotonic() - started > FIXTURE_SCAN_CAP + ROOT_CAP:
                process.kill()
                raise TimeoutError("M720 parent exceeded fixture-scan plus root cap")
            time.sleep(0.05)
        if process.returncode != 0 or not WORK.is_file():
            raise RuntimeError(f"M720 worker failed (exit={process.returncode})")
        report = json.loads(WORK.read_text(encoding="utf-8"))
        report.update({"peak_worker_rss_bytes": peak, "fixture_scan_cap_seconds": FIXTURE_SCAN_CAP,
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
