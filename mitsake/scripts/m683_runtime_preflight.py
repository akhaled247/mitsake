"""Run the preregistered M683 fixture timing preflight under a hard deadline."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-683_runtime_preflight.json"
LOG = EXP / "M-683_runtime_preflight_worker.log"
STATUS = EXP / "M-683_runtime_preflight_worker_status.json"


def child() -> None:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m683_information_mcts import PublicInformationMCTS
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.m683_rollout import (
        PublicObservationRollout, run_repetition, top_equity_support,
    )

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=6830001)
    agents = [RandomAgent(seed=6830021), RandomAgent(seed=6830022)]
    plies = 0
    while not game.over and len(game.bag) > 3 and plies < 150:
        game.apply(agents[game.turn].choose(game.public_view(game.turn)))
        plies += 1
    if game.over or not 1 <= len(game.bag) <= 3:
        raise RuntimeError("M683 timing fixture did not reach the preregistered low-bag state")
    legal_count = len(generate_plays(game.board, game.racks[game.turn], game.lexicon))
    if legal_count != 227:
        raise RuntimeError(f"M683 timing fixture changed: expected 227 plays, found {legal_count}")

    root_player = game.turn
    root_actions = top_equity_support(game, 4)
    timing = []
    for omniscient in (False, True):
        tree = PublicInformationMCTS(
            root_player=root_player, omniscient_control=omniscient
        )
        rollout = PublicObservationRollout(
            game, root_player=root_player, root_actions=root_actions, tree=tree
        )
        started = time.monotonic()
        rewards = run_repetition(
            rollout, root_id="fixture-6830001", repetition=1, simulations=512
        )
        elapsed = time.monotonic() - started
        if len(rewards) != 512 or sum(tree.root_counts(game)) != 512:
            raise AssertionError("M683 preflight did not complete 512 simulations")
        timing.append({"simulations": 512, "elapsed_seconds": elapsed})
    print(json.dumps({"status": "COMPLETE", "arms": timing}, sort_keys=True), flush=True)


def main() -> None:
    if OUT.exists() or LOG.exists() or STATUS.exists():
        raise FileExistsError("refusing to overwrite M683 timing preflight artifacts")
    from scrabble_engine.m683_runtime import run_bounded_worker

    result = run_bounded_worker(
        [sys.executable, str(Path(__file__).resolve()), "--worker"],
        timeout_seconds=180,
        cwd=ENGINE,
        log_path=LOG,
        status_path=STATUS,
    )
    worker_payload = None
    if result["status"] == "COMPLETE":
        worker_payload = json.loads(LOG.read_text(encoding="utf-8"))
        if (worker_payload.get("status") != "COMPLETE"
                or [arm.get("simulations") for arm in worker_payload.get("arms", [])]
                != [512, 512]):
            raise SystemExit("M683 runtime preflight worker reported incomplete simulations")
    payload = {
        "experiment": "M683",
        "status": "PASS" if worker_payload else f"INFEASIBLE_{result['status']}",
        "fixture_seed": 6830001,
        "fixture_root_legal_count": 227,
        "requested_simulations_per_arm": 512,
        "parent_timeout_seconds": 180,
        "parent_status_sha256": hashlib.sha256(STATUS.read_bytes()).hexdigest(),
        "worker_log_sha256": hashlib.sha256(LOG.read_bytes()).hexdigest(),
        "worker_exited": result["worker_exited"],
        "arms": worker_payload["arms"] if worker_payload else None,
        "rewards_or_actions_persisted": False,
        "cohort_seed_used": False,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        child()
    else:
        main()
