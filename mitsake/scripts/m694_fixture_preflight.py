"""Frozen isolated M694 fixture and full-budget feasibility preflight."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FIXTURE = EXP / "M-694_fixture_6940001_retry1.json"
OUT = EXP / "M-694_runtime_preflight_retry1.json"
LOG = EXP / "M-694_runtime_preflight_worker_retry1.log"
STATUS = EXP / "M-694_runtime_preflight_worker_status_retry1.json"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_freeze() -> dict:
    freeze_path = EXP / "M-694_implementation_freeze_retry1.json"
    frozen = json.loads(freeze_path.read_text(encoding="utf-8"))
    body = dict(frozen)
    recorded = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if frozen.get("status") != "FROZEN_PRE_COLLECTION" or actual != recorded:
        raise RuntimeError("M694 source freeze verification failed")
    for item in frozen["frozen_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or digest(path) != item["sha256"]:
            raise RuntimeError(f"M694 source changed: {item['path']}")
    if digest(Path(frozen["native_extension"])) != frozen["native_sha256"]:
        raise RuntimeError("M694 native binary changed")
    return frozen


class FixtureCapture:
    def __init__(self, game, delegate, rows: list[dict], captured: list[bool]):
        self.game, self.delegate = game, delegate
        self.rows, self.captured = rows, captured

    def choose(self, view):
        game = self.game
        if (not self.captured[0] and not game.over and len(view.rack) == 7
                and view.bag_count in (1, 2, 3) and view.opponent_rack_size > 0):
            from scrabble_engine.moves import generate_plays
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 4 <= len(plays) <= 40:
                self.rows.append({
                    "source_seed": 6940001, "turn_index": len(game.history),
                    "player": int(view.player), "scores": [int(x) for x in view.scores],
                    "consecutive_zeros": int(game.consecutive_zeros),
                    "board": [[None if cell is None else cell.token() for cell in line]
                              for line in game.board.grid],
                    "rack": sorted(tile.token() for tile in view.rack),
                    "unseen": {k: int(v) for k, v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size),
                    "bag_count": int(view.bag_count), "legal_play_count": len(plays),
                    "public_history": [
                        {"player": int(event["player"]), "notation": event["notation"],
                         "score": int(event["score"]), "scores": list(event["scores"])}
                        for event in game.history
                    ],
                })
                self.captured[0] = True
        return self.delegate.choose(view)


def child() -> None:
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import public_state_to_template
    from scrabble_engine.m683_rollout import top_equity_support
    from scrabble_engine.m694_decision_value import evaluate_both_arms, train_root

    frozen = _verify_freeze()
    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    game = Game.new(lexicon, seed=6940001)
    captured, rows = [False], []
    agents = [FixtureCapture(game, RandomAgent(seed=6940021 + player), rows, captured)
              for player in (0, 1)]
    plies = 0
    while not game.over and plies < 120 and not captured[0]:
        player = game.turn
        move = agents[player].choose(game.public_view(player))
        if captured[0]:
            break
        game.apply(move)
        plies += 1
    if not captured[0] or len(rows) != 1:
        raise RuntimeError("fixed M694 fixture seed did not yield one eligible public root")
    row = rows[0]
    forbidden = {"opponent_rack", "opponent_tiles", "hidden_rack", "actual_rack",
                 "ordered_bag", "bag_order", "rack_label"}
    if forbidden.intersection(row):
        raise RuntimeError("M694 fixture contains a forbidden hidden-state field")
    row_sha = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if FIXTURE.exists():
        raise FileExistsError(FIXTURE)
    FIXTURE.write_text(json.dumps({"experiment": "M694", "fixture_seed": 6940001,
                                   "public_root_sha256": row_sha, "public_state": row},
                                  sort_keys=True, indent=2) + "\n", encoding="utf-8")
    template = public_state_to_template(row, lexicon)
    actions = top_equity_support(template, count=4)
    arms = train_root(template, actions, root_player=int(row["player"]),
                      root_id="M694-fixture-6940001", repetitions=5, simulations=512)
    selected = {name: [item["selected_root_index"] for item in reps]
                for name, reps in arms.items()}
    treatment_eval, control_eval = evaluate_both_arms(
        template, actions, selected["treatment"][0], selected["control"][0],
        root_player=int(row["player"]), root_id="M694-fixture-heldout-smoke",
        repetitions=1, worlds_per_repetition=2,
    )
    if len(treatment_eval[0]["world_seeds"]) != 2 or treatment_eval[0]["world_seeds"] != control_eval[0]["world_seeds"]:
        raise AssertionError("M694 fixture evaluator did not pair heldout worlds")
    cpu = {name: sum(x["cpu_seconds"] for x in reps) for name, reps in arms.items()}
    cpu_per_sim = {name: value / (5 * 512) for name, value in cpu.items()}
    cpu_ratio = max(cpu_per_sim.values()) / min(cpu_per_sim.values()) - 1.0
    if cpu_ratio > 0.10:
        raise RuntimeError(f"M694 fixture arms differ by >10% CPU/simulation: {cpu_ratio:.4f}")
    print(json.dumps({
        "status": "PASS", "root_legal_count": int(row["legal_play_count"]),
        "root_support": len(actions), "treatment_simulations": 5 * 512,
        "control_simulations": 5 * 512,
        "treatment_evaluation_worlds": 2, "control_evaluation_worlds": 2,
        "cpu_seconds": cpu, "cpu_seconds_per_simulation": cpu_per_sim,
        "relative_cpu_per_simulation_difference": cpu_ratio,
        "hidden_state_fields_serialized": False,
        "selected_actions_or_utility_values_persisted": False,
    }, sort_keys=True), flush=True)


def main() -> None:
    if OUT.exists() or LOG.exists() or STATUS.exists() or FIXTURE.exists():
        raise FileExistsError("refusing to overwrite M694 fixture/preflight artifacts")
    _verify_freeze()
    from scrabble_engine.m683_runtime import run_bounded_worker
    result = run_bounded_worker(
        [sys.executable, str(Path(__file__).resolve()), "--worker"],
        timeout_seconds=180, cwd=ENGINE, log_path=LOG,
        status_path=STATUS, memory_limit_bytes=2 * 1024**3,
    )
    worker_payload = None
    if result["status"] == "COMPLETE":
        lines = [line for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]
        worker_payload = json.loads(lines[-1]) if lines else None
    payload = {
        "experiment": "M694", "kind": "fixed fixture full-budget feasibility preflight",
        "status": "PASS" if worker_payload and worker_payload.get("status") == "PASS" else f"INFEASIBLE_{result['status']}",
        "fixture_seed": 6940001, "parent_timeout_seconds": 180,
        "implementation_freeze_sha256": digest(EXP / "M-694_implementation_freeze_retry1.json"),
        "worker_exited": result["worker_exited"],
        "worker_status_sha256": digest(STATUS), "worker_log_sha256": digest(LOG),
        "worker_result": worker_payload,
        "cohort_seeds_used": False,
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M694 fixture preflight failed; do not reserve source seeds")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        child()
    else:
        main()
