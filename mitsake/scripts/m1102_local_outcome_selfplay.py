"""Generate frozen, policy-diverse local native self-play for M1102."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1102_local_outcome_value_preregistration.md"
PREFLIGHT = EXP / "M1102_preflight.json"
FREEZE = EXP / "M1102_source_freeze.json"
DECISIONS = EXP / "M1102_selfplay_decisions.jsonl"
PROGRESS = EXP / "M1102_game_progress.jsonl"
LABELS = {"training": EXP / "M1102_labels_train.jsonl",
          "validation": EXP / "M1102_labels_validation.jsonl",
          "test": EXP / "M1102_labels_test_sealed.jsonl"}
COMPLETE = EXP / "M1102_generation_complete.json"
STOP = EXP / "M1102_generation_stop.json"
SEED_START, CLUSTERS = 110200001, 60

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def policy_for_cluster(seed: int) -> tuple[str, str, str, int]:
    offset = seed - SEED_START
    if not 0 <= offset < CLUSTERS:
        raise ValueError(seed)
    block, local = divmod(offset, 20)
    pair = [("C", "G"), ("C", "D"), ("G", "D")][block]
    split = "training" if local < 10 else "validation" if local < 15 else "test"
    return pair[0], pair[1], split, local


def source_paths() -> list[Path]:
    return [
        Path(__file__), ROOT / "scripts" / "m1102_local_outcome_train.py",
        ROOT / "scripts" / "m1102_counterfactual_eval.py",
        ROOT / "scrabble_engine" / "agents.py", ROOT / "scrabble_engine" / "game.py",
        ROOT / "scrabble_engine" / "moves.py", ROOT / "scrabble_engine" / "evaluate.py",
        ROOT / "scrabble_engine" / "board.py", ROOT / "scrabble_engine" / "m692_public_data.py",
        ROOT / "scrabble_engine" / "lexicon.py", ROOT / "scripts" / "m657_dataset.py",
        ROOT / "scripts" / "m659_cpu_feasibility.py", ROOT / "scrabble_engine" / "native_bridge.py",
        ROOT / "scrabble_native" / "src" / "search.rs", ROOT / "scrabble_native" / "src" / "lib.rs",
        ROOT / "pyproject.toml", PREREG,
        PREFLIGHT,
        Path(__import__("scrabble_native").__file__).resolve(),
        ROOT / "lexicons" / "nwl23.txt",
    ]


def create_freeze() -> dict:
    if any(path.exists() for path in (FREEZE, DECISIONS, PROGRESS, COMPLETE, STOP,
                                      *LABELS.values())):
        raise FileExistsError("M1102 outputs already exist; refusing seed or artifact reuse")
    sources = source_paths()
    frozen = {
        "experiment_id": "M1102", "status": "FROZEN_BEFORE_SELFPLAY",
        "preregistration_sha256": sha(PREREG), "seed_start": SEED_START,
        "clusters": CLUSTERS, "games": 2 * CLUSTERS,
        "source_files": {str(path.relative_to(REPO)).replace("\\", "/"):
                         {"sha256": sha(path), "bytes": path.stat().st_size} for path in sources},
        "policy_assignments": {"0-19": "C-G", "20-39": "C-D", "40-59": "G-D"},
        "within_pair_split": {"0-9": "training", "10-14": "validation", "15-19": "test"},
        "local_lexicon_sha256": sha(ROOT / "lexicons" / "nwl23.txt"),
    }
    FREEZE.write_text(json.dumps(frozen, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return frozen


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_SELFPLAY" or sha(PREREG) != frozen["preregistration_sha256"]:
        raise RuntimeError("M1102 preregistration/source freeze invalid")
    for rel, spec in frozen["source_files"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != spec["bytes"] or sha(path) != spec["sha256"]:
            raise RuntimeError(f"M1102 frozen source changed: {rel}")
    return frozen


def agents_for(pair: tuple[str, str], game_seed: int):
    from scrabble_engine.agents import GreedyAgent, SearchAgent

    result = []
    for seat, policy in enumerate(pair):
        if policy == "G":
            result.append(GreedyAgent())
        elif policy == "C":
            result.append(SearchAgent(seed=game_seed * 3 + seat, candidates=6, trials=4,
                                      rollout_depth=1, candidate_pool="equity",
                                      exact_endgame_tile_threshold=6))
        elif policy == "D":
            result.append(SearchAgent(seed=game_seed * 3 + seat, candidates=6, trials=4,
                                      rollout_depth=2, rollout_depth_ms_cap=350.0,
                                      depth2_objective="win_prob", candidate_pool="equity",
                                      exact_endgame_tile_threshold=6))
        else:
            raise ValueError(policy)
    return result


def append_sync(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        stream.flush()
        import os
        os.fsync(stream.fileno())


def collect() -> dict:
    if any(path.exists() for path in (DECISIONS, PROGRESS, COMPLETE, STOP, *LABELS.values())):
        raise FileExistsError("M1102 collection outputs already exist; never resume or rerun seeds")
    frozen = verify_freeze()
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.moves import notation

    lexicon = get_cached_lexicon(default_lexicon_path())
    started = time.perf_counter()
    completed_games = 0
    try:
        for seed_offset in range(CLUSTERS):
            cluster_seed = SEED_START + seed_offset
            left, right, split, local = policy_for_cluster(cluster_seed)
            for game_index in range(2):
                game_seed = cluster_seed
                seat_pair = (left, right) if game_index == 0 else (right, left)
                game_id = f"{cluster_seed}:{game_index}"
                game = Game.new(lexicon, seed=game_seed)
                agents = agents_for(seat_pair, game_seed + 10_000 * game_index)
                turn_index = 0
                while not game.over and turn_index < 300:
                    actor = game.turn
                    view = game.public_view(actor)
                    started_turn = time.perf_counter()
                    move = agents[actor].choose(view)
                    wall_ms = (time.perf_counter() - started_turn) * 1000.0
                    action_text = notation(game.board, move)
                    event = {
                        "experiment_id": "M1102", "event": "decision",
                        "cluster_seed": cluster_seed, "game_id": game_id,
                        "game_index": game_index, "split": split,
                        "matchup": f"{left}-{right}", "seat_policies": list(seat_pair),
                        "turn_index": turn_index, "actor": actor,
                        "actor_policy": seat_pair[actor], "public_view": serialize_view(view),
                        "action": action_text, "move_score": int(move.score),
                        "decision_wall_ms": wall_ms,
                    }
                    game.apply(move)
                    event["game_over_after"] = bool(game.over)
                    append_sync(DECISIONS, event)
                    turn_index += 1
                if not game.over:
                    raise RuntimeError(f"game {game_id} did not terminate by 300 turns")
                scores = [int(game.scores[0]), int(game.scores[1])]
                label = {
                    "experiment_id": "M1102", "game_id": game_id,
                    "cluster_seed": cluster_seed, "game_index": game_index,
                    "split": split, "scores": scores,
                    "winner": None if scores[0] == scores[1] else int(scores[1] > scores[0]),
                    "spread_by_actor": [scores[0] - scores[1], scores[1] - scores[0]],
                    "end_reason": game.end_reason, "turns": turn_index,
                }
                append_sync(LABELS[split], label)
                completed_games += 1
                # Deliberately omit outcomes/scores from durable public progress.
                append_sync(PROGRESS, {"completed_games": completed_games,
                                       "cluster_seed": cluster_seed, "game_index": game_index,
                                       "game_id": game_id, "split": split, "turns": turn_index,
                                       "end_reason": game.end_reason,
                                       "elapsed_seconds": time.perf_counter() - started})
                print(json.dumps({"completed_games": completed_games, "cluster_seed": cluster_seed,
                                  "game_index": game_index, "split": split, "turns": turn_index},
                                 sort_keys=True), flush=True)
        result = {
            "experiment_id": "M1102", "status": "COMPLETE",
            "clusters": CLUSTERS, "complete_games": completed_games,
            "decision_rows": sum(1 for _ in DECISIONS.open(encoding="utf-8")),
            "decision_log_sha256": sha(DECISIONS),
            "label_log_sha256": {split: sha(path) for split, path in LABELS.items()},
            "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
            "elapsed_seconds": time.perf_counter() - started,
            "labels_separated_by_split": True, "test_labels_not_reported": True,
        }
        COMPLETE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return result
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment_id": "M1102", "status": "INCOMPLETE_RETIRED",
                                    "completed_games": completed_games,
                                    "error_type": type(exc).__name__, "error": str(exc),
                                    "source_freeze_sha256": sha(FREEZE)},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise


def preflight() -> dict:
    if PREFLIGHT.exists() or FREEZE.exists() or DECISIONS.exists():
        raise FileExistsError("M1102 preflight has already been recorded")
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.moves import generate_plays
    from scripts.m1102_local_outcome_train import INPUT_SIZE, MultiTaskValue, row_feature
    import torch

    view_path = EXP / "M1101_positions_frozen.json"
    sample = json.loads(view_path.read_text(encoding="utf-8"))["positions"][0]["public_view"]
    lexicon = get_cached_lexicon(default_lexicon_path())
    view = deserialize_view(sample, lexicon)
    move = generate_plays(view.board, view.rack, lexicon)[0]
    feature = row_feature(view, move, lexicon, 2)
    logits, spread = MultiTaskValue()(torch.tensor(feature).unsqueeze(0))
    pair_counts = {"C-G": 0, "C-D": 0, "G-D": 0}
    split_counts = {"training": 0, "validation": 0, "test": 0}
    for seed in range(SEED_START, SEED_START + CLUSTERS):
        left, right, split, _ = policy_for_cluster(seed)
        pair_counts[f"{left}-{right}"] += 1
        split_counts[split] += 1
    agents_for(("C", "D"), 110200000)
    GreedyAgent()
    checks = {
        "fixed_feature_shape_139": feature.shape == (INPUT_SIZE,) == (139,),
        "wdl_spread_model_output_shape": logits.shape == (1, 3) and spread.shape == (1,),
        "policy_configs_construct": True,
        "pair_assignment_20_each": pair_counts == {"C-G": 20, "C-D": 20, "G-D": 20},
        "cluster_splits_30_15_15": split_counts == {"training": 30, "validation": 15, "test": 15},
        "no_local_games_or_outcomes_run": True,
    }
    if not all(checks.values()):
        raise RuntimeError(f"M1102 preflight failed: {checks}")
    result = {"experiment_id": "M1102", "status": "PASS", "checks": checks,
              "feature_size": INPUT_SIZE, "pair_clusters": pair_counts,
              "split_clusters": split_counts, "no_game_seed_consumed": True}
    PREFLIGHT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    if "--preflight" in sys.argv:
        print(json.dumps(preflight(), sort_keys=True))
    elif "--freeze" in sys.argv:
        print(json.dumps(create_freeze(), sort_keys=True))
    else:
        print(json.dumps(collect(), sort_keys=True))


if __name__ == "__main__":
    main()
