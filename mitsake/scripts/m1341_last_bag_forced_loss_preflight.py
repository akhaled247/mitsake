"""M1341: public-only last-bag rack-out threat activation screen."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1341_last_bag_forced_loss_preflight.json"
PREREG = EXP / "M1341_last_bag_forced_loss_preflight_preregistration.md"
SOURCE = EXP / "M1331_main_control_turns.jsonl"
AUDIT = EXP / "M1331_main_control_audit.json"
EXCLUSIONS = EXP / "M1332_source_roots.json"
ROOT_COUNT = 20
WORLDS = 32
EQUITY_LOSS = 5.0
BOOTSTRAP_SEED = 13410101
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, _rank_search_candidates  # noqa: E402
from scrabble_engine.endgame import _clone_for_search  # noqa: E402
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.moves import generate_plays  # noqa: E402
from scrabble_engine.native_bridge import native_best_play  # noqa: E402
from scrabble_engine.m682_rollout import physical_scenario_assignment  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def hash_action(move) -> str:
    raw = repr((move.kind, move.placement_key(), tuple(move.exchange))).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def load_roots(lexicon):
    audit = json.loads(AUDIT.read_text(encoding="utf-8-sig"))
    source_hash = digest(SOURCE)
    if (audit.get("stage") != "integrity_pass" or not audit.get("outcome_fields_excluded")
            or audit.get("input_sha256", {}).get(SOURCE.name) != source_hash):
        raise RuntimeError("M1331 outcome-excluding audit/hash verification failed")
    excluded_data = json.loads(EXCLUSIONS.read_text(encoding="utf-8-sig"))
    excluded = {
        (int(row["seed"]), int(row["game_index"]), int(row["turn_index"]))
        for row in excluded_data["roots"]
    }
    by_cluster = {}
    with SOURCE.open(encoding="utf-8-sig") as stream:
        for line in stream:
            record = json.loads(line)
            if record.get("event_type") != "completed_decision":
                continue
            bag = int(record.get("bag_count_before", -1))
            if not 1 <= bag <= 6:
                continue
            cluster = int(record["seed"])
            game_index = int(record["game_index"])
            turn_index = int(record["turn_index"])
            if (cluster, game_index, turn_index) in excluded:
                continue
            raw_view = record.get("public_view_before")
            if not isinstance(raw_view, dict):
                continue
            view = deserialize_view(raw_view, lexicon)
            if view.bag_count != bag or sum(view.unseen.values()) != view.opponent_rack_size + bag:
                raise RuntimeError("public unseen-tile conservation failed")
            root_id = hashlib.sha256(
                f"M1341-root:{cluster}:{game_index}:{turn_index}".encode("ascii")
            ).hexdigest()[:24]
            rank = hashlib.sha256(
                f"M1341-boundary:{cluster}:{game_index}:{turn_index}".encode("ascii")
            ).hexdigest()
            cluster_rank = hashlib.sha256(f"M1341-cluster:{cluster}".encode("ascii")).hexdigest()
            item = (rank, cluster_rank, root_id, view)
            if cluster not in by_cluster or rank < by_cluster[cluster][0]:
                by_cluster[cluster] = item
    selected = sorted(by_cluster.items(), key=lambda pair: pair[1][1])[:ROOT_COUNT]
    roots = [(cluster, item[2], item[3]) for cluster, item in selected]
    if len(roots) != ROOT_COUNT:
        raise RuntimeError(f"M1341 requires {ROOT_COUNT} fresh clusters; found {len(roots)}")
    return roots, len(by_cluster), source_hash


def root_support(view, stream: int):
    agent = SearchAgent(
        seed=stream, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )
    start = time.perf_counter()
    selected = agent.choose(view)
    decision_ms = (time.perf_counter() - start) * 1000.0
    plays = generate_plays(view.board, view.rack, view.lexicon)
    support = _rank_search_candidates(
        plays, view, candidates=6, candidate_pool="equity",
    )
    if all(hash_action(move) != hash_action(selected) for move in support):
        support.append(selected)
    unique = {}
    for move in support:
        unique.setdefault(hash_action(move), move)
    return selected, list(unique.values()), decision_ms


def fresh_world(view, world_seed: int) -> Game:
    opponent_tokens, bag_order = physical_scenario_assignment(
        view.unseen, view.opponent_rack_size, world_seed,
    )
    game = Game(view.lexicon, seed=0, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.scores = [int(view.scores[0]), int(view.scores[1])]
    game.turn = int(view.player)
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    game.racks[view.player] = list(view.rack)
    game.racks[1 - view.player] = [tile(token) for token in opponent_tokens]
    game.bag = [tile(token) for token in reversed(bag_order)]
    game.assert_tile_invariant()
    return game


def opponent_immediate_winning_rackout(view, action, world_seed: int) -> bool:
    game = fresh_world(view, world_seed)
    root = view.player
    game.apply(action)
    if game.over or game.bag or game.turn == root:
        return False
    opponent = game.turn
    opponent_rack_size = len(game.racks[opponent])
    replies = generate_plays(game.board, tuple(game.racks[opponent]), game.lexicon)
    for reply in replies:
        if len(reply.placements) != opponent_rack_size:
            continue
        child = _clone_for_search(game)
        child.apply(reply)
        if child.over and child.scores[root] - child.scores[opponent] < 0:
            return True
    return False


def main() -> int:
    if OUT.exists() or not PREREG.is_file():
        raise SystemExit("M1341 output exists or preregistration is missing")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lexicon_path)
    import scrabble_native

    roots, available_clusters, source_hash = load_roots(lexicon)
    frozen_paths = (
        Path(__file__).resolve(), PREREG, SOURCE, AUDIT, EXCLUSIONS,
        ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/game.py",
        ROOT / "scrabble_engine/moves.py", ROOT / "scrabble_engine/evaluate.py",
        ROOT / "scrabble_engine/m682_rollout.py", ROOT / "scrabble_engine/m692_public_data.py",
        ROOT / "scrabble_native/src/lib.rs", ROOT / "scrabble_native/src/search.rs",
        lexicon_path, Path(scrabble_native.__file__).resolve(),
    )
    freeze = {
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                   check=True, capture_output=True, text=True).stdout.strip(),
        "sha256": {path.relative_to(REPO).as_posix(): digest(path) for path in frozen_paths},
        "m1331_turn_source_sha256": source_hash,
        "selected_root_count": len(roots), "fresh_worlds_per_root": WORLDS,
    }
    run_started = time.perf_counter()
    root_records = []
    for cluster, root_id, view in roots:
        stream = int.from_bytes(hashlib.sha256(f"M1341-search:{cluster}:{root_id}".encode()).digest()[:8], "big")
        selected, support, decision_ms = root_support(view, stream)
        selected_id = hash_action(selected)
        action_values = {}
        selected_equity = equity(
            view.board, view.rack, selected, lexicon_name=view.lexicon.name,
        ) if selected.kind == "play" else 0.0
        for action in support:
            action_id = hash_action(action)
            action_equity = equity(
                view.board, view.rack, action, lexicon_name=view.lexicon.name,
            ) if action.kind == "play" else 0.0
            risk_count = 0
            for world_index in range(WORLDS):
                seed_material = f"M1341-world:v1:{root_id}:{world_index}".encode("ascii")
                world_seed = int.from_bytes(hashlib.sha256(seed_material).digest()[:8], "big")
                risk_count += int(opponent_immediate_winning_rackout(view, action, world_seed))
            action_values[action_id] = {
                "risk_count": risk_count, "equity": float(action_equity),
            }
        selected_risk = action_values[selected_id]["risk_count"] / WORLDS
        admissible = [
            value["risk_count"] / WORLDS for action_id, value in action_values.items()
            if value["equity"] >= selected_equity - EQUITY_LOSS
        ]
        best_risk = min(admissible) if admissible else selected_risk
        root_records.append({
            "seed_cluster": cluster, "root_id": root_id,
            "selected_action_id": selected_id, "support_size": len(support),
            "worlds": WORLDS, "selected_risk_count": action_values[selected_id]["risk_count"],
            "selected_risk_rate": selected_risk,
            "best_admissible_risk_rate": best_risk,
            "risk_reduction": selected_risk - best_risk,
            "decision_wall_ms": decision_ms,
            "action_numeric_records": action_values,
        })

    current_rates = [float(row["selected_risk_rate"]) for row in root_records]
    reductions = [float(row["risk_reduction"]) for row in root_records]
    rng = random.Random(BOOTSTRAP_SEED)
    boot = sorted(statistics.fmean(current_rates[rng.randrange(ROOT_COUNT)] for _ in range(ROOT_COUNT))
                  for _ in range(20_000))
    current_ci = [boot[499], boot[19_499]]
    current_probability = statistics.fmean(current_rates)
    materially_reduced_roots = sum(value >= 0.125 for value in reductions)
    advance = current_probability >= 0.05 and materially_reduced_roots >= 4
    result = {
        "experiment": "M1341", "source_freeze": freeze,
        "available_unused_seed_clusters": available_clusters,
        "roots_analyzed": len(root_records), "worlds_per_root_action": WORLDS,
        "current_immediate_winning_rackout_probability": current_probability,
        "current_risk_cluster_bootstrap_95": current_ci,
        "mean_best_admissible_risk_reduction": statistics.fmean(reductions),
        "roots_with_reduction_at_least_12_5pp": materially_reduced_roots,
        "preflight_gate_passed": advance,
        "mean_current_decision_wall_ms": statistics.fmean(row["decision_wall_ms"] for row in root_records),
        "elapsed_seconds": time.perf_counter() - run_started,
        "hidden_information_persisted": False,
        "world_assignments_persisted": False,
        "root_records": root_records,
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "root_records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
