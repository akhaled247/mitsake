"""Generate, freeze, and integrity-audit the M1102 fresh outcome-model holdout."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1102_fresh_holdout_preregistration.md"
FREEZE = EXP / "M1102_holdout_source_freeze.json"
DECISIONS = EXP / "M1102_holdout_decisions.jsonl"
LABELS = EXP / "M1102_holdout_labels_sealed.jsonl"
PROGRESS = EXP / "M1102_holdout_progress.jsonl"
COMPLETE = EXP / "M1102_holdout_generation_complete.json"
STOP = EXP / "M1102_holdout_generation_stop.json"
POSITIONS = EXP / "M1102_holdout_positions_frozen.json"
EVAL_FREEZE = EXP / "M1102_holdout_evaluation_freeze.json"
SEED_START, CLUSTERS = 110300001, 15
MODEL = EXP / "M1102_outcome_model.pt"
LINEAR = EXP / "M1102_linear_baseline.pt"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def append_sync(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        stream.flush()
        import os
        os.fsync(stream.fileno())


def pair_for(offset: int) -> tuple[str, str]:
    if not 0 <= offset < CLUSTERS:
        raise ValueError(offset)
    return [("C", "G"), ("C", "D"), ("G", "D")][offset // 5]


def sources() -> list[Path]:
    return [Path(__file__), ROOT / "scripts" / "m1102_counterfactual_eval.py",
            ROOT / "scripts" / "m1102_local_outcome_train.py",
            ROOT / "scripts" / "m1102_local_outcome_selfplay.py",
            ROOT / "scrabble_engine" / "agents.py", ROOT / "scrabble_engine" / "game.py",
            ROOT / "scrabble_engine" / "moves.py", ROOT / "scrabble_engine" / "m692_public_data.py",
            ROOT / "scrabble_engine" / "native_bridge.py", ROOT / "scrabble_native" / "src" / "search.rs",
            ROOT / "scrabble_native" / "src" / "lib.rs", ROOT / "pyproject.toml",
            ROOT / "lexicons" / "nwl23.txt", MODEL, LINEAR,
            EXP / "M1102_training_result.json", EXP / "M1102_training_data_freeze.json", PREREG,
            Path(__import__("scrabble_native").__file__).resolve()]


def freeze_sources() -> dict:
    if any(p.exists() for p in (FREEZE, DECISIONS, LABELS, PROGRESS, COMPLETE, STOP,
                                POSITIONS, EVAL_FREEZE)):
        raise FileExistsError("M1102 holdout artifacts already exist; no reuse or overwrite")
    result = {"experiment_id": "M1102-HO1", "status": "FROZEN_BEFORE_HOLDOUT_SELFPLAY",
              "seed_start": SEED_START, "clusters": CLUSTERS, "games": CLUSTERS * 2,
              "preregistration_sha256": sha(PREREG),
              "model_sha256": sha(MODEL), "linear_sha256": sha(LINEAR),
              "lexicon_sha256": sha(ROOT / "lexicons" / "nwl23.txt"),
              "source_files": {str(p.relative_to(REPO)).replace("\\", "/"):
                               {"sha256": sha(p), "bytes": p.stat().st_size} for p in sources()},
              "pair_assignments": {"110300001-110300005": "C-G", "110300006-110300010": "C-D",
                                   "110300011-110300015": "G-D"},
              "seat_swaps_per_cluster": 2}
    FREEZE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def verify_sources() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["status"] != "FROZEN_BEFORE_HOLDOUT_SELFPLAY" or sha(PREREG) != frozen["preregistration_sha256"]:
        raise RuntimeError("M1102 holdout preregistration/source freeze mismatch")
    for rel, item in frozen["source_files"].items():
        path = REPO / rel
        if path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M1102 holdout source changed: {rel}")
    return frozen


def make_agents(pair: tuple[str, str], seed: int):
    from scrabble_engine.agents import GreedyAgent, SearchAgent
    agents = []
    for seat, policy in enumerate(pair):
        if policy == "G":
            agents.append(GreedyAgent())
        elif policy == "C":
            agents.append(SearchAgent(seed=seed * 3 + seat, candidates=6, trials=4,
                                      rollout_depth=1, candidate_pool="equity",
                                      exact_endgame_tile_threshold=6))
        else:
            agents.append(SearchAgent(seed=seed * 3 + seat, candidates=6, trials=4,
                                      rollout_depth=2, rollout_depth_ms_cap=350.0,
                                      depth2_objective="win_prob", candidate_pool="equity",
                                      exact_endgame_tile_threshold=6))
    return agents


def generate() -> dict:
    if any(p.exists() for p in (DECISIONS, LABELS, PROGRESS, COMPLETE, STOP)):
        raise FileExistsError("M1102 holdout generation already started; no resume")
    frozen = verify_sources()
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import serialize_view
    from scrabble_engine.moves import notation
    lexicon = get_cached_lexicon(default_lexicon_path())
    started, completed = time.perf_counter(), 0
    try:
        for offset in range(CLUSTERS):
            cluster = SEED_START + offset
            pair = pair_for(offset)
            for game_index in range(2):
                seats = pair if game_index == 0 else pair[::-1]
                game = Game.new(lexicon, seed=cluster)
                agents = make_agents(seats, cluster + 10_000 * game_index)
                turn = 0
                while not game.over and turn < 300:
                    actor = game.turn
                    view = game.public_view(actor)
                    t0 = time.perf_counter()
                    move = agents[actor].choose(view)
                    wall = (time.perf_counter() - t0) * 1000.0
                    event = {"experiment_id": "M1102-HO1", "cluster_seed": cluster,
                             "game_id": f"{cluster}:{game_index}", "game_index": game_index,
                             "turn_index": turn, "actor": actor, "actor_policy": seats[actor],
                             "seat_policies": list(seats), "public_view": serialize_view(view),
                             "action": notation(game.board, move), "move_score": int(move.score),
                             "decision_wall_ms": wall}
                    game.apply(move)
                    event["game_over_after"] = bool(game.over)
                    append_sync(DECISIONS, event)
                    turn += 1
                if not game.over:
                    raise RuntimeError(f"holdout game did not terminate: {cluster}:{game_index}")
                score = [int(game.scores[0]), int(game.scores[1])]
                label = {"game_id": f"{cluster}:{game_index}", "cluster_seed": cluster,
                         "game_index": game_index, "scores": score,
                         "winner": None if score[0] == score[1] else int(score[1] > score[0]),
                         "spread_by_actor": [score[0] - score[1], score[1] - score[0]],
                         "end_reason": game.end_reason, "turns": turn}
                append_sync(LABELS, label)
                completed += 1
                append_sync(PROGRESS, {"completed_games": completed, "cluster_seed": cluster,
                                       "game_index": game_index, "turns": turn,
                                       "end_reason": game.end_reason,
                                       "elapsed_seconds": time.perf_counter() - started})
                print(json.dumps({"completed_games": completed, "cluster_seed": cluster,
                                  "game_index": game_index, "turns": turn}, sort_keys=True), flush=True)
        result = {"experiment_id": "M1102-HO1", "status": "COMPLETE",
                  "clusters": CLUSTERS, "games": completed,
                  "decision_rows": sum(1 for _ in DECISIONS.open(encoding="utf-8")),
                  "decision_sha256": sha(DECISIONS), "labels_sha256": sha(LABELS),
                  "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
                  "elapsed_seconds": time.perf_counter() - started}
        COMPLETE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return result
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment_id": "M1102-HO1", "status": "INCOMPLETE_RETIRED",
                                    "completed_games": completed, "error_type": type(exc).__name__,
                                    "error": str(exc), "source_freeze_sha256": sha(FREEZE)},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise


def freeze_evaluation() -> dict:
    if EVAL_FREEZE.exists() or POSITIONS.exists():
        raise FileExistsError("M1102 holdout evaluation already frozen")
    generation = json.loads(COMPLETE.read_text(encoding="utf-8"))
    if generation["status"] != "COMPLETE" or generation["games"] != 30:
        raise RuntimeError("holdout generation incomplete")
    events = [json.loads(line) for line in DECISIONS.read_text(encoding="utf-8").splitlines()]
    selected = []
    bins = [(0, 7, "early", 0), (8, 17, "mid", 5), (18, 10**9, "late", 10)]
    for lower, upper, phase, offset_start in bins:
        offsets = [offset_start, offset_start + 1]
        for offset in offsets:
            cluster = SEED_START + offset
            match = next((e for e in events if e["cluster_seed"] == cluster and
                          e["game_index"] == 0 and lower <= e["turn_index"] <= upper), None)
            if match is not None:
                selected.append({"position_id": f"HO1-{phase}-{offset:02d}",
                                 "cluster_seed": cluster, "phase": phase,
                                 "turn_index": match["turn_index"],
                                 "public_view": match["public_view"]})
    posdoc = {"experiment_id": "M1102-HO1", "selection_rule": "first game-0 decision in preregistered turn bin for fixed cluster offsets; no outcome fields",
              "positions": selected}
    POSITIONS.write_text(json.dumps(posdoc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    result = {"experiment_id": "M1102-HO1", "status": "LABELS_HASHED_BEFORE_READ",
              "preregistration_sha256": sha(PREREG), "source_freeze_sha256": sha(FREEZE),
              "generation_complete_sha256": sha(COMPLETE), "decisions_sha256": sha(DECISIONS),
              "labels_sha256": sha(LABELS), "positions_sha256": sha(POSITIONS),
              "model_sha256": sha(MODEL), "linear_sha256": sha(LINEAR),
              "selected_positions": len(selected), "holdout_labels_parsed": False}
    EVAL_FREEZE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def audit() -> dict:
    frozen = json.loads(EVAL_FREEZE.read_text(encoding="utf-8"))
    for path, key in ((PREREG, "preregistration_sha256"), (FREEZE, "source_freeze_sha256"),
                      (DECISIONS, "decisions_sha256"), (LABELS, "labels_sha256"),
                      (POSITIONS, "positions_sha256"), (MODEL, "model_sha256"), (LINEAR, "linear_sha256")):
        if sha(path) != frozen[key]:
            raise RuntimeError(f"frozen holdout input changed: {path.name}")
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.macondo_move import parse_macondo_play_line
    lexicon = get_cached_lexicon(default_lexicon_path())
    events = [json.loads(line) for line in DECISIONS.read_text(encoding="utf-8").splitlines()]
    labels = [json.loads(line) for line in LABELS.read_text(encoding="utf-8").splitlines()]
    expected_games = {f"{SEED_START + i}:{g}" for i in range(CLUSTERS) for g in (0, 1)}
    label_ids = {x["game_id"] for x in labels}
    events_by_game: dict[str, list[dict]] = {}
    legal = True
    public = True
    for event in events:
        events_by_game.setdefault(event["game_id"], []).append(event)
        view = deserialize_view(event["public_view"], lexicon)
        if view.player != event["actor"]:
            public = False
        if any(key in event["public_view"] for key in ("opponent_rack", "hidden_rack", "future_bag")):
            public = False
        try:
            parse_macondo_play_line(view.board, event["action"], lexicon)
        except Exception:
            legal = False
    complete = set(events_by_game) == expected_games and label_ids == expected_games and len(labels) == 30
    for game_id, turns in events_by_game.items():
        turns.sort(key=lambda e: e["turn_index"])
        if [e["turn_index"] for e in turns] != list(range(len(turns))):
            complete = False
        if not turns or not turns[-1]["game_over_after"]:
            complete = False
    if not all((complete, legal, public)):
        raise RuntimeError(f"holdout audit failure complete={complete} legal={legal} public={public}")
    result = {"experiment_id": "M1102-HO1", "status": "HOLDOUT_INTEGRITY_PASS",
              "games": len(label_ids), "clusters": CLUSTERS, "decision_rows": len(events),
              "all_actions_legal": legal, "public_actor_views_only": public,
              "label_game_ids_linked": True, "evaluation_freeze_sha256": sha(EVAL_FREEZE),
              "decision_scoring_latency_ms_observed_in_game": {
                  "median": float(sorted(e["decision_wall_ms"] for e in events)[len(events)//2])}}
    out = EXP / "M1102_holdout_integrity_audit.json"
    if out.exists():
        raise FileExistsError("holdout audit already exists")
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    result = {"--freeze": freeze_sources, "--generate": generate,
              "--freeze-evaluation": freeze_evaluation, "--audit": audit}.get(command)
    if result is None:
        raise SystemExit("use --freeze, --generate, --freeze-evaluation, or --audit")
    print(json.dumps(result(), sort_keys=True))


if __name__ == "__main__":
    main()
