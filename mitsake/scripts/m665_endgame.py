"""M665 public bag-empty root reconstruction, exact oracle, and paired search.

All value access is downstream of the M665 raw-input freeze. The collector
replays only public information and never uses a game-summary row.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import math
import os
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "mitsake"
OUT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-665_data"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.native_bridge import native_solve_exact_bounded
from scrabble_engine.tiles import DISTRIBUTION, Tile, ZERO_TURNS_TO_END
from scripts.m657_dataset import _rack_tokens, _write_board
from scripts.m665_protocol import SPLITS, active_freeze_path, game_uid, sha256, verify

LEXICON_PATH = ROOT / "lexicons" / "nwl23.txt"
NODE_CAP = 150_000
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 6_655_001
DEV_CAP_S = 1_800.0
HELDOUT_CAP_S = 2_400.0


class OracleCapped(RuntimeError):
    pass


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def move_identity(move) -> dict[str, Any]:
    return {
        "kind": move.kind,
        "placements": [
            {"row": p.row, "col": p.col, "letter": p.letter, "is_blank": p.is_blank}
            for p in move.placements
        ],
        "exchange": list(move.exchange),
    }


def action_list(game: Game):
    return generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon) + [pass_move()]


class SearchPosition:
    """Small bag-empty search state; skips Game serialization and invariant scans."""

    def __init__(self, source):
        self.board = source.board.copy()
        self.racks = [list(source.racks[0]), list(source.racks[1])]
        self.scores = list(source.scores)
        self.turn = source.turn
        self.consecutive_zeros = source.consecutive_zeros
        self.over = source.over
        self.end_reason = source.end_reason
        self.endgame_mode = source.endgame_mode
        self.lexicon = source.lexicon
        self.bag = []

    def clone(self):
        return SearchPosition(self)

    def apply(self, move) -> None:
        actor = self.turn
        rack = self.racks[actor]
        if move.kind == "play":
            for placement in move.placements:
                found = next((i for i, tile in enumerate(rack) if
                    (placement.is_blank and tile.is_blank and tile.letter == "?") or
                    (not placement.is_blank and not tile.is_blank and tile.letter == placement.letter)), None)
                if found is None:
                    raise ValueError("oracle move cannot be formed from acting rack")
                rack.pop(found)
            for placement in move.placements:
                self.board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
            score = move.score
        elif move.kind == "pass":
            score = 0
        else:
            raise ValueError(f"unsupported bag-empty oracle action: {move.kind}")

        self.scores[actor] += score
        self.consecutive_zeros = self.consecutive_zeros + 1 if score == 0 else 0
        if not rack:
            self.scores[actor] += 2 * sum(tile.value for tile in self.racks[1 - actor])
            self.over = True
            self.end_reason = "playout"
        elif self.consecutive_zeros >= ZERO_TURNS_TO_END:
            self.scores[0] -= sum(tile.value for tile in self.racks[0])
            self.scores[1] -= sum(tile.value for tile in self.racks[1])
            self.over = True
            self.end_reason = "six_zeros"
        if not self.over:
            self.turn = 1 - actor


class ExactOracle:
    """Independent move-ordered alpha-beta minimax with exact-only transpositions."""

    def __init__(self, root_player: int, deadline: float, node_cap: int = NODE_CAP):
        self.root_player = root_player
        self.deadline = deadline
        self.node_cap = node_cap
        self.nodes = 0
        self.memo: dict[tuple, int] = {}

    def value(self, game: SearchPosition, alpha: int = -10**9, beta: int = 10**9) -> int:
        self.nodes += 1
        if self.nodes > self.node_cap:
            raise OracleCapped("per_root_node_cap")
        if self.nodes % 128 == 0 and time.perf_counter() > self.deadline:
            raise OracleCapped("cohort_wall_cap")
        key = (
            tuple(tuple(c.token() if c else None for c in row) for row in game.board.grid),
            tuple(sorted(t.token() for t in game.racks[0])),
            tuple(sorted(t.token() for t in game.racks[1])), game.turn,
            tuple(game.scores), game.consecutive_zeros, game.over, game.end_reason,
        )
        cached = self.memo.get(key)
        if cached is not None:
            return cached
        if game.over:
            result = game.scores[self.root_player] - game.scores[1 - self.root_player]
        else:
            actions = action_list(game)
            actions.sort(key=lambda move: (
                -move.score if game.turn == self.root_player else move.score,
                json.dumps(move_identity(move), sort_keys=True),
            ))
            best = -10**9 if game.turn == self.root_player else 10**9
            fully_resolved = True
            for move in actions:
                child = game.clone()
                child.apply(move)
                child_value = self.value(child, alpha, beta)
                if game.turn == self.root_player:
                    best = max(best, child_value)
                    alpha = max(alpha, best)
                else:
                    best = min(best, child_value)
                    beta = min(beta, best)
                if alpha >= beta:
                    fully_resolved = False
                    break
            result = best
            if fully_resolved:
                self.memo[key] = result
            return result
        self.memo[key] = result
        return result

    def action_value(self, game: Game, move) -> int:
        child = SearchPosition(game)
        child.apply(move)
        return self.value(child)


def _actor(value: str) -> int:
    names = {"p1": 0, "player1": 0, "Player1": 0, "p2": 1, "player2": 1, "Player2": 1}
    try:
        return names[value]
    except KeyError as exc:
        raise ValueError(f"unknown Macondo actor {value!r}") from exc


def _make_public_root(board: Board, rack, unseen: Counter, scores, actor: int,
                      zero_count: int, lexicon) -> Game:
    view = PublicView(
        board=board.copy(), rack=tuple(rack), unseen=unseen,
        opponent_rack_size=sum(unseen.values()), bag_count=0,
        scores=(scores[0], scores[1]), player=actor, lexicon=lexicon,
        endgame_mode="wespa_double", consecutive_zeros=zero_count,
    )
    game = game_from_public_view(view)
    game.assert_tile_invariant()
    return game


def build_roots(split: str, out_dir: Path = OUT) -> dict[str, Any]:
    if split not in SPLITS:
        raise ValueError(split)
    freeze = verify(out_dir)
    raw = json.loads((out_dir / "raw_input_freeze.json").read_text(encoding="utf-8"))
    if raw.get("status") != "FROZEN_BEFORE_ROOT_VALUE_ACCESS":
        raise ValueError("M665 raw inputs are not frozen")
    if raw.get(f"{split}_values_read") is not False:
        raise ValueError(f"M665 {split} values have already been accessed")
    folder = out_dir / split
    target = folder / "roots.json"
    if target.exists():
        raise FileExistsError(f"refusing to replace {target}")
    start, count = SPLITS[split]
    seeds = {game_uid(seed): seed for seed in range(start, start + count)}
    turn_path = folder / f"M665-{split}.txt"
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE turns (game_id TEXT, ordinal INTEGER, row_json TEXT, PRIMARY KEY(game_id,ordinal))")
    ordinals: dict[str, int] = {}
    with turn_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"playerID", "gameID", "turn", "rack", "play", "score", "totalscore", "tilesremaining", "oppscore"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"M665 turn header missing {sorted(required-set(reader.fieldnames or []))}")
        batch = []
        for row in reader:
            uid = row["gameID"]
            if uid not in seeds:
                raise ValueError(f"unexpected turn gameID {uid!r}")
            ordinal = ordinals.get(uid, 0)
            ordinals[uid] = ordinal + 1
            batch.append((uid, ordinal, json.dumps(row, separators=(",", ":"))))
            if len(batch) >= 10_000:
                connection.executemany("INSERT INTO turns VALUES (?,?,?)", batch)
                batch.clear()
        if batch:
            connection.executemany("INSERT INTO turns VALUES (?,?,?)", batch)
    connection.commit()
    if set(ordinals) != set(seeds):
        raise ValueError("M665 turn log does not cover reserved game IDs")

    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    roots: list[dict[str, Any]] = []
    game_audits = []
    started = time.monotonic()
    for uid, seed in sorted(seeds.items(), key=lambda item: item[1]):
        board, scores, zeros = Board(), [0, 0], 0
        candidates = []
        previous_actor = None
        rows = connection.execute("SELECT row_json FROM turns WHERE game_id=? ORDER BY ordinal", (uid,))
        for ply, (raw_row,) in enumerate(rows):
            row = json.loads(raw_row)
            actor = _actor(row["playerID"])
            if previous_actor is not None and actor == previous_actor:
                raise ValueError(f"turn order mismatch {uid}:{ply}")
            previous_actor = actor
            rack = _rack_tokens(row["rack"])
            bag_count = int(row["tilesremaining"])
            if bag_count < 0:
                raise ValueError(f"negative bag at {uid}:{ply}")
            unseen = Counter(DISTRIBUTION)
            for line in board.grid:
                for tile in line:
                    if tile is not None:
                        unseen["?" if tile.is_blank else tile.letter] -= 1
            for tile in rack:
                unseen["?" if tile.is_blank else tile.letter] -= 1
            if any(n < 0 for n in unseen.values()):
                raise ValueError(f"tile inventory underflow at {uid}:{ply}")
            unseen += Counter()
            opponent_size = sum(unseen.values()) - bag_count
            if not 0 <= opponent_size <= 7:
                raise ValueError(f"invalid inferred opponent rack at {uid}:{ply}")

            # Capture the pre-action public state; no current or future action/result is used.
            combined = len(rack) + opponent_size
            if bag_count == 0 and combined in (7, 8):
                if opponent_size != sum(unseen.values()):
                    raise ValueError("bag-empty unseen multiset differs from opponent rack")
                game = _make_public_root(board, rack, unseen, scores, actor, zeros, lexicon)
                legal = action_list(game)
                candidates.append({
                    "seed": seed, "game_id": uid, "ply": ply,
                    "target_rack_total": 7 if seed % 2 == 0 else 8,
                    "state": game.to_dict(),
                    "descriptors": {
                        "combined_rack_tiles": combined,
                        "root_rack_tiles": len(rack), "opponent_rack_tiles": opponent_size,
                        "root_legal_actions": len(legal), "board_tiles": board.tile_count(),
                        "score_margin": scores[actor] - scores[1 - actor],
                        "scoreless_turns": zeros,
                    },
                })

            move = parse_macondo_play_line(board, row["play"], lexicon)
            if move.score != int(row["score"]):
                raise ValueError(f"replayed move score mismatch at {uid}:{ply}")
            if move.kind == "exchange":
                available = Counter("?" if tile.is_blank else tile.letter for tile in rack)
                exchanged = Counter(move.exchange)
                if bag_count < 7 or not move.exchange or any(n > available[k] for k, n in exchanged.items()):
                    raise ValueError(f"logged exchange is illegal at {uid}:{ply}")
            available = Counter("?" if tile.is_blank else tile.letter for tile in rack)
            needed = Counter(p.letter for p in move.placements if not p.is_blank)
            blanks = sum(p.is_blank for p in move.placements)
            missing_from_face = sum(max(0, n - available[k]) for k, n in needed.items())
            if move.kind == "play" and (blanks > available["?"] or missing_from_face > available["?"] - blanks):
                raise ValueError(f"logged play cannot be formed from rack at {uid}:{ply}")
            _write_board(board, move)
            post = [int(row["totalscore"]), int(row["oppscore"])] if actor == 0 else [int(row["oppscore"]), int(row["totalscore"])]
            if ply + 1 < ordinals[uid]:
                if post[actor] != scores[actor] + move.score or post[1 - actor] != scores[1 - actor]:
                    raise ValueError(f"score transition mismatch at {uid}:{ply}")
            scores = post
            zeros = zeros + 1 if move.score == 0 else 0
        if candidates:
            target_bin = 7 if seed % 2 == 0 else 8
            selected = next((x for x in candidates if x["descriptors"]["combined_rack_tiles"] == target_bin), candidates[0])
            selected["selection"] = "target_stratum" if selected["descriptors"]["combined_rack_tiles"] == target_bin else "fallback_other_stratum"
            roots.extend(candidates)
            game_audits.append({"seed": seed, "eligible_roots": len(candidates), "primary_ply": selected["ply"], "primary_rack_total": selected["descriptors"]["combined_rack_tiles"]})
        else:
            game_audits.append({"seed": seed, "eligible_roots": 0, "primary_ply": None})
        if time.monotonic() - started > 3600:
            raise TimeoutError("M665 root replay exceeded 3600s; preserve inputs and partial diagnostic externally")

    primary = {(x["seed"], x["ply"]) for x in roots if "selection" in x}
    data = {
        "experiment_id": "M-665", "split": split, "status": "ROOTS_FROZEN_NO_VALUES",
        "source_freeze_sha256": sha256(active_freeze_path(out_dir)),
        "raw_input_freeze_sha256": sha256(out_dir / "raw_input_freeze.json"),
        "turn_log_sha256": sha256(turn_path), "source_games": count,
        "all_eligible_roots": roots, "primary_root_keys": [list(key) for key in sorted(primary)],
        "game_selection_audit": game_audits,
        "primary_games": len(primary), "eligible_root_count": len(roots),
        "values_read": False, "elapsed_seconds": time.monotonic() - started,
    }
    write_json(target, data)
    return {k: v for k, v in data.items() if k not in ("all_eligible_roots", "game_selection_audit")}


def _agent(threshold: int, seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=1200.0, total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True, search_decision_deadline_reserve_ms=50.0,
        exact_endgame=True, exact_endgame_tile_threshold=threshold,
        opponent_rack_model="uniform", reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True, candidate_pool="equity4_score8_budget96",
        depth2_objective="spread", depth2_transition="legacy",
        depth2_rack_sampling="uniform", search_clock_policy="flat",
        search_depth2_allocator="uniform",
    )


def _game_from_root(record: dict, lexicon) -> Game:
    game = Game.from_dict(record["state"], lexicon)
    game.assert_tile_invariant()
    if game.bag or sum(map(len, game.racks)) not in (7, 8):
        raise ValueError("invalid M665 root tile eligibility")
    return game


def evaluate_root(record: dict, lexicon, deadline: float, crosscheck: bool = False) -> dict[str, Any]:
    game = _game_from_root(record, lexicon)
    game.assert_tile_invariant()
    legal = action_list(game)
    legal_ids = {json.dumps(move_identity(m), sort_keys=True) for m in legal}
    seed_material = f"M665:{record['game_id']}:{record['ply']}".encode()
    agent_seed = int.from_bytes(hashlib.sha256(seed_material).digest()[:8], "big")
    result: dict[str, Any] = {"seed": record["seed"], "game_id": record["game_id"], "ply": record["ply"],
                              "descriptors": record["descriptors"]}
    legal_actions = []
    for threshold in (6, 8):
        reserve = 2.05 if threshold == 6 else 4.05
        if deadline - time.perf_counter() < reserve:
            raise OracleCapped("aggregate_wall_cap_before_decision")
        started = time.perf_counter()
        agent = _agent(threshold, agent_seed)
        move = agent.choose(game.public_view(game.turn))
        elapsed_ms = (time.perf_counter() - started) * 1000
        chosen = json.dumps(move_identity(move), sort_keys=True)
        if chosen not in legal_ids:
            raise ValueError(f"threshold {threshold} returned an illegal root action")
        stats = agent.last_stats.to_dict() if agent.last_stats is not None else {}
        legal_actions.append(chosen)
        result["control" if threshold == 6 else "treatment"] = {
            "threshold": threshold, "action": move_identity(move),
            "elapsed_ms": elapsed_ms, "stats": stats,
            "legal": True,
        }
    result["action_changed"] = legal_actions[0] != legal_actions[1]
    if deadline - time.perf_counter() < 0.01:
        raise OracleCapped("aggregate_wall_cap_before_oracle")
    oracle = ExactOracle(game.turn, deadline)
    oracle_position = SearchPosition(game)
    best_value = oracle.value(oracle_position)
    chosen_values = {}
    for label in ("control", "treatment"):
        action_key = json.dumps(result[label]["action"], sort_keys=True)
        if action_key not in chosen_values:
            action = next(m for m in legal if json.dumps(move_identity(m), sort_keys=True) == action_key)
            chosen_values[action_key] = oracle.action_value(game, action)
        result[label]["regret"] = best_value - chosen_values[action_key]
        result[label]["chosen_exact_value"] = chosen_values[action_key]
    result["oracle_best_value"] = best_value
    result["oracle_selected_action_values"] = chosen_values
    result["oracle_nodes"] = oracle.nodes
    result["oracle_unique_states"] = len(oracle.memo)
    result["status"] = "COMPLETE"
    if crosscheck:
        production, complete, elapsed = native_solve_exact_bounded(
            game, root_player=game.turn, max_rack_tiles=8,
            time_budget_ms=650, preserve_completed_root_action=False, root_order=0,
        )
        selected_id = json.dumps(move_identity(production.move), sort_keys=True)
        selected_exact_value = chosen_values.get(selected_id)
        if selected_exact_value is None:
            selected_move = next(m for m in legal if json.dumps(move_identity(m), sort_keys=True) == selected_id)
            selected_exact_value = oracle.action_value(game, selected_move)
            result["oracle_nodes"] = oracle.nodes
            result["oracle_unique_states"] = len(oracle.memo)
        result["production_oracle_crosscheck"] = {
            "nodes": production.nodes, "score_diff": production.score_diff,
            "elapsed_ms": elapsed, "complete": complete,
            "selected_action": move_identity(production.move),
            "selected_action_is_independent_best": complete and production.score_diff == best_value
                and selected_exact_value == best_value,
        }
    return result


def analyze_split(split: str, out_dir: Path = OUT) -> dict[str, Any]:
    if split not in SPLITS:
        raise ValueError(split)
    verify(out_dir)
    folder = out_dir / split
    freeze_path = folder / "analysis_freeze_retry3.json"
    results_path = folder / "paired_results_retry2.json"
    if results_path.exists():
        raise FileExistsError("M665 analysis is one-shot; existing results are preserved")
    roots_path = folder / "roots.json"
    roots_doc = json.loads(roots_path.read_text(encoding="utf-8"))
    if roots_doc.get("status") != "ROOTS_FROZEN_NO_VALUES":
        raise ValueError("M665 roots are not frozen")
    raw_freeze = json.loads((out_dir / "raw_input_freeze.json").read_text(encoding="utf-8"))
    if raw_freeze.get("status") != "FROZEN_BEFORE_ROOT_VALUE_ACCESS":
        raise ValueError("M665 data inputs lack raw freeze")
    if split == "heldout":
        dev_result = OUT / "development" / "development_disposition_retry2.json"
        if not dev_result.is_file():
            raise ValueError("held-out analysis requires frozen development disposition")
        dev = json.loads(dev_result.read_text(encoding="utf-8"))
        if dev.get("source_hashes_frozen") is not True or dev.get("heldout_access_authorized") is not True:
            raise ValueError("development source/treatment freeze is missing")
        if len(roots_doc["primary_root_keys"]) < 24:
            raise ValueError("held-out cohort has fewer than 24 primary game groups; values remain sealed")
    if freeze_path.exists():
        raise FileExistsError("M665 retry analysis freeze already exists")
    if split == "heldout":
        evidence = {
            "roots_sha256": sha256(roots_path), "development_disposition_sha256": sha256(OUT / "development" / "development_disposition_retry2.json"),
            "implementation_freeze_sha256": sha256(active_freeze_path(out_dir)),
            "raw_input_freeze_sha256": sha256(out_dir / "raw_input_freeze.json"),
        }
        write_json(freeze_path, {"status": "FROZEN_BEFORE_HELDOUT_VALUE_ACCESS", **evidence})
    elif split == "development":
        write_json(freeze_path, {
            "status": "FROZEN_BEFORE_DEVELOPMENT_RETRY3_VALUE_ACCESS",
            "supersedes_analysis_freeze_sha256": sha256(folder / "analysis_freeze_retry2.json"),
            "roots_sha256": sha256(roots_path),
            "implementation_freeze_sha256": sha256(active_freeze_path(out_dir)),
            "raw_input_freeze_sha256": sha256(out_dir / "raw_input_freeze.json"),
        })
    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    primary_keys = {tuple(key) for key in roots_doc["primary_root_keys"]}
    primary = [r for r in roots_doc["all_eligible_roots"] if (r["seed"], r["ply"]) in primary_keys]
    max_time = DEV_CAP_S if split == "development" else HELDOUT_CAP_S
    deadline = time.perf_counter() + max_time
    rows = []
    crosscheck_keys = set(sorted(primary_keys)[:5])
    for record in sorted(primary, key=lambda x: x["seed"]):
        if deadline - time.perf_counter() < 5.5:
            rows.append({"seed": record["seed"], "game_id": record["game_id"], "status": "COHORT_WALL_CAP"})
            continue
        try:
            rows.append(evaluate_root(record, lexicon, deadline, (record["seed"], record["ply"]) in crosscheck_keys))
        except OracleCapped as exc:
            rows.append({"seed": record["seed"], "game_id": record["game_id"], "ply": record["ply"], "status": "ORACLE_CAPPED", "reason": str(exc)})
        except Exception as exc:
            rows.append({"seed": record["seed"], "game_id": record["game_id"], "ply": record["ply"], "status": "INVALID", "reason": f"{type(exc).__name__}: {exc}"})
    results = {
        "experiment_id": "M-665", "split": split,
        "status": "ANALYZED_DIAGNOSTIC", "root_rows": rows,
        "complete_groups": sum(r.get("status") == "COMPLETE" for r in rows),
        "capped_or_invalid_groups": sum(r.get("status") != "COMPLETE" for r in rows),
        "elapsed_budget_seconds": max_time - max(0, deadline - time.perf_counter()),
        "analysis_freeze_sha256": sha256(freeze_path),
        "roots_sha256": sha256(roots_path),
    }
    write_json(results_path, results)
    if split == "development":
        disposition = development_disposition(results, out_dir, results_path)
        write_json(folder / "development_disposition_retry2.json", disposition)
    return {k: v for k, v in results.items() if k != "root_rows"}


def _nearest_rank(values: list[float], quantile: float) -> float:
    if not values:
        return math.nan
    ordered = sorted(values)
    return ordered[max(0, math.ceil(quantile * len(ordered)) - 1)]


def summarize(results: dict[str, Any]) -> dict[str, Any]:
    rows = [r for r in results["root_rows"] if r.get("status") == "COMPLETE"]
    if not rows:
        return {"complete_games": 0, "status": "NO_COMPLETE_GROUPS"}
    improvements = np.array([r["control"]["regret"] - r["treatment"]["regret"] for r in rows], dtype=np.float64)
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    samples = rng.integers(0, len(improvements), size=(BOOTSTRAP_REPS, len(improvements)))
    means = improvements[samples].mean(axis=1)
    ctrl_tail = np.mean([r["control"]["regret"] >= 10 for r in rows])
    treat_tail = np.mean([r["treatment"]["regret"] >= 10 for r in rows])
    treatment_latency = [r["treatment"]["elapsed_ms"] for r in rows]
    return {
        "complete_games": len(rows), "mean_regret_improvement": float(improvements.mean()),
        "bootstrap_ci95_percentile": [float(np.quantile(means, .025)), float(np.quantile(means, .975))],
        "bootstrap_seed": BOOTSTRAP_SEED, "bootstrap_replicates": BOOTSTRAP_REPS,
        "control_mean_regret": float(np.mean([r["control"]["regret"] for r in rows])),
        "treatment_mean_regret": float(np.mean([r["treatment"]["regret"] for r in rows])),
        "control_tail_regret_ge_10": float(ctrl_tail), "treatment_tail_regret_ge_10": float(treat_tail),
        "treatment_p95_latency_ms_nearest_rank": _nearest_rank(treatment_latency, .95),
        "action_change_rate": float(np.mean([r["action_changed"] for r in rows])),
        "treatment_exact_completion_rate": float(np.mean([r["treatment"]["stats"].get("exact_solves", 0) > 0 for r in rows])),
        "rack7_groups": sum(r["descriptors"]["combined_rack_tiles"] == 7 for r in rows),
        "rack8_groups": sum(r["descriptors"]["combined_rack_tiles"] == 8 for r in rows),
        "gate_pass": len(rows) >= 24 and improvements.mean() >= 2.0
          and np.quantile(means, .025) > 0 and treat_tail <= ctrl_tail
          and _nearest_rank(treatment_latency, .95) <= 2000.0
          and all(r["control"]["legal"] and r["treatment"]["legal"] for r in rows)
          and all(r.get("production_oracle_crosscheck", {}).get("selected_action_is_independent_best", True) for r in rows),
    }


def development_disposition(results: dict[str, Any], out_dir: Path, results_path: Path) -> dict[str, Any]:
    stats = summarize(results)
    return {
        "experiment_id": "M-665", "status": "DEVELOPMENT_DISPOSITION_FROZEN",
        "results_sha256": sha256(results_path),
        "source_hashes_frozen": True, "development_summary": stats,
        "heldout_access_authorized": stats.get("complete_games", 0) >= 24,
        "interpretation": "Development only; no algorithm or parameter adjustment is authorized after viewing held-out results.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build-roots-development", "build-roots-heldout", "analyze-development", "analyze-heldout", "summarize-development", "summarize-heldout"))
    args = parser.parse_args()
    if not rust_engine_enabled():
        raise SystemExit("M665 frozen searches require SCRABBLE_ENGINE=rust")
    if args.command.startswith("build-roots-"):
        result = build_roots(args.command.removeprefix("build-roots-"))
    elif args.command.startswith("analyze-"):
        result = analyze_split(args.command.removeprefix("analyze-"))
    else:
        split = args.command.removeprefix("summarize-")
        result = summarize(json.loads((OUT / split / "paired_results.json").read_text(encoding="utf-8")))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
