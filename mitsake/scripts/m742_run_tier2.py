"""Parent-bounded M742 legal Scrabble subgame feasibility run."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

from scrabble_engine.m742_scrabble_adapter import build_public_fixture


ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIXTURE = EXP / "M-742_fixture_public_digest.json"
OUT = EXP / "M-742_tier2_scrabble_feasibility.json"
WORK = EXP / "M-742_tier2_worker.json"
WALL_CAP = 20.0
ALGORITHM_CAP = 6.0
RSS_CAP = 512 * 1024 * 1024


def worker() -> None:
    from scrabble_engine.m742_scrabble_adapter import build_sampled_scrabble_subgame
    from scrabble_engine.m742_subgame import solve

    frozen = json.loads(FIXTURE.read_text(encoding="utf-8"))
    game, root_plays, public = build_public_fixture()
    if public["fixture_public_sha256"] != frozen["fixture_public_sha256"]:
        raise RuntimeError("reconstructed public fixture hash differs from frozen fixture")
    if public["lexicon_sha256"] != frozen["lexicon_sha256"]:
        raise RuntimeError("NWL23 lexicon hash differs from frozen fixture")
    if game.tile_total() != 100 or game.blank_total() != 2:
        raise RuntimeError("public fixture violates tile inventory")

    started = time.perf_counter()
    tree, structure = build_sampled_scrabble_subgame(game, root_plays)
    solved = solve(tree)
    elapsed = time.perf_counter() - started
    if elapsed > ALGORITHM_CAP:
        raise TimeoutError(f"M742 algorithm interval exceeded {ALGORITHM_CAP}s")
    if not structure["worlds_0_1_same_opponent_rack"]:
        raise AssertionError("worlds 0/1 do not share opponent private observation")
    if not structure["world_2_opponent_rack_distinct"]:
        raise AssertionError("world 2 did not separate the opponent private observation")
    if not structure["root_action_support_identical"]:
        raise AssertionError("root action support differs by hidden world")
    if solved["duality_gap"] > 1e-8:
        raise ArithmeticError("sequence-form LP duality gap exceeds tolerance")

    report = {
        "experiment_id": "M-742",
        "tier": 2,
        "status": "PASS_BOUNDED_SCRABBLE_FEASIBILITY",
        "fixture_public_sha256": public["fixture_public_sha256"],
        "lexicon_sha256": public["lexicon_sha256"],
        "world_count": structure["world_count"],
        "root_candidate_count": structure["root_candidate_count"],
        "information_set_count": structure["information_set_count"],
        "reply_information_set_count": structure["reply_information_set_count"],
        "decision_edge_count": structure["decision_edge_count"],
        "reply_support_sizes": structure["reply_support_sizes"],
        "sequence_form_matrix_shape": list(solved["matrix_shape"]),
        "terminal_path_count": solved["terminal_paths"],
        "worlds_0_1_same_opponent_rack": structure["worlds_0_1_same_opponent_rack"],
        "world_2_opponent_rack_distinct": structure["world_2_opponent_rack_distinct"],
        "root_action_support_identical": structure["root_action_support_identical"],
        "tile_conservation": True,
        "legal_actions": True,
        "sequence_form_duality_gap_within_1e_8": True,
        "algorithm_elapsed_seconds": elapsed,
        "algorithm_wall_cap_seconds": ALGORITHM_CAP,
        "fixture_and_lexicon_setup_excluded_from_algorithm_interval": True,
        "selected_move_payoffs_policies_and_regrets": "not persisted",
    }
    WORK.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    if OUT.exists() or WORK.exists():
        raise FileExistsError("refusing to overwrite M742 Tier 2 result")
    if not FIXTURE.is_file():
        raise FileNotFoundError(f"capture and freeze the public fixture first: {FIXTURE}")
    process = subprocess.Popen(
        [sys.executable, "-m", "scripts.m742_run_tier2", "--worker"],
        cwd=Path(__file__).resolve().parents[1],
    )
    try:
        import psutil

        monitored = psutil.Process(process.pid)
        started = time.perf_counter()
        peak_rss = 0
        while process.poll() is None:
            elapsed = time.perf_counter() - started
            try:
                rss = monitored.memory_info().rss
                peak_rss = max(peak_rss, rss)
            except psutil.Error:
                rss = peak_rss
            if rss > RSS_CAP:
                process.kill()
                raise MemoryError(f"M742 worker exceeded 512 MiB RSS ({rss} bytes)")
            if elapsed > WALL_CAP:
                process.kill()
                raise TimeoutError("M742 worker exceeded parent 20-second cap")
            time.sleep(0.01)
        if process.returncode != 0:
            raise RuntimeError(f"M742 worker exited with code {process.returncode}")
        report = json.loads(WORK.read_text(encoding="utf-8"))
        report["parent_process_wall_seconds"] = time.perf_counter() - started
        report["parent_peak_rss_bytes"] = peak_rss
        report["parent_wall_cap_seconds"] = WALL_CAP
        report["parent_rss_cap_bytes"] = RSS_CAP
        report["fixture_digest_artifact_sha256"] = hashlib.sha256(
            FIXTURE.read_bytes()).hexdigest()
        OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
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
