"""M621: fixed policy portfolio for reachable endgame quality-diversity coverage."""
from __future__ import annotations

import hashlib
import json
import platform
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import GreedyAgent, SearchAgent, rust_engine_enabled
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = VAULT / "M-621_implementation_freeze.json"
COHORT_PATH = VAULT / "M-621_position_cohort.json"
COHORT_FREEZE = VAULT / "M-621_cohort_freeze.json"
DEV_RESULTS = VAULT / "M-621_development_results.json"
HELDOUT_RESULTS = VAULT / "M-621_heldout_results.json"
FIRST_SEED = 62110001
LAST_SEED = 62110064
DEV_LAST = 62110032
GENERATION_CAP = 600.0
ANALYSIS_CAP = 300.0
ORACLE_CALL_CAP = 30_000
CELL_CAP = 2
MATERIAL_REGRET = 20

POLICIES = ("greedy", "score_top4", "short_shed_to_10", "minimum_shed")
CELLS = tuple(
    f"rack_{rb}__plays_{pb}"
    for rb in ("7-8", "9-10")
    for pb in ("1-12", "13-32", "33-64")
)


class Captured(Exception):
    pass


class OracleCapped(Exception):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest(path: Path) -> str:
    return sha(path.read_bytes())


def write_json(path: Path, payload: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def descriptor_cell(rack_total: int, play_count: int) -> str:
    rack_bin = "7-8" if rack_total <= 8 else "9-10"
    play_bin = "1-12" if play_count <= 12 else "13-32" if play_count <= 32 else "33-64"
    return f"rack_{rack_bin}__plays_{play_bin}"


def move_id(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [
            [p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements
        ],
        "score": move.score,
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
        "exchange": list(move.exchange),
    }


def state_id(game: Game) -> str:
    data = game.to_dict()
    identity = {
        "board": data["board"],
        "racks": [sorted(rack) for rack in data["racks"]],
        "turn": game.turn,
        "scores": game.scores,
        "zeros": game.consecutive_zeros,
    }
    blob = json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


class Policy:
    def __init__(self, name: str, seed: int):
        self.name = name
        self.rng = random.Random(seed)
        self.greedy = GreedyAgent()

    def choose(self, view):
        if self.name == "greedy":
            return self.greedy.choose(view)
        plays = generate_plays(view.board, view.rack, view.lexicon)
        if not plays:
            return pass_move()
        nonempty = [m for m in plays if len(m.placements) < len(view.rack)]
        pool = nonempty or plays
        if self.name == "score_top4":
            return self.rng.choice(plays[: min(4, len(plays))])
        if view.bag_count == 0 and self.name == "short_shed_to_10":
            combined = len(view.rack) + view.opponent_rack_size
            if combined > 10:
                target = combined - 10
                exact = [m for m in nonempty if len(m.placements) == target]
                if exact:
                    return exact[0]
                if nonempty:
                    nearest = min(abs(len(m.placements) - target) for m in nonempty)
                    pool = [m for m in nonempty if abs(len(m.placements) - target) == nearest]
                    return pool[0]
        if view.bag_count == 0 and self.name == "minimum_shed":
            if nonempty:
                fewest = min(len(m.placements) for m in nonempty)
                pool = [m for m in nonempty if len(m.placements) == fewest]
                return self.rng.choice(pool)
        return self.rng.choice(plays[: min(4, len(plays))])


class CapturePolicy:
    def __init__(self, game: Game, policy: Policy, attempt: dict):
        self.game = game
        self.policy = policy
        self.attempt = attempt

    def choose(self, view):
        game = self.game
        rack_total = len(game.racks[0]) + len(game.racks[1])
        if not game.over and not game.bag and 7 <= rack_total <= 10:
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 1 <= len(plays) <= 64:
                policy_name = self.policy.name
                split = "development" if game.seed <= DEV_LAST else "heldout"
                data = game.to_dict()
                self.attempt["candidate"] = {
                    "seed": game.seed,
                    "policy": policy_name,
                    "split": split,
                    "cell": descriptor_cell(rack_total, len(plays)),
                    "identity_sha256": state_id(game),
                    "state": data,
                    "root_player": game.turn,
                    "descriptors": {
                        "combined_rack_tiles": rack_total,
                        "root_rack_tiles": len(game.racks[game.turn]),
                        "opponent_rack_tiles": len(game.racks[1 - game.turn]),
                        "root_legal_plays": len(plays),
                        "board_tiles": game.board.tile_count(),
                        "score_lead_for_root": game.scores[game.turn] - game.scores[1 - game.turn],
                    },
                }
                raise Captured
        return self.policy.choose(view)


def freeze_implementation(lex) -> None:
    policy_files = ["agents.py", "game.py", "endgame.py", "moves.py", "rules.py", "board.py"]
    freeze = {
        "experiment_id": "M-621",
        "status": "FROZEN_BEFORE_COLLECTION",
        "runner_sha256": digest(Path(__file__).resolve()),
        "source_sha256": {
            path: digest(ROOT / "mitsake" / "scrabble_engine" / path)
            for path in policy_files
        },
        "native_search_sha256": digest(ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs"),
        "preregistration_sha256": digest(VAULT / "M-621_policy_portfolio_state_discovery_preregistration.md"),
        "external_audit_sha256": digest(VAULT / "M-621_external_research_audit.md"),
        "lexicon": {"path": str(Path(lex.path).resolve()), "name": lex.name, "sha256": digest(Path(lex.path))},
        "python": platform.python_version(),
        "rust_engine_enabled": rust_engine_enabled(),
        "seed_range": [FIRST_SEED, LAST_SEED],
        "development_last_seed": DEV_LAST,
        "policies": list(POLICIES),
        "descriptors": list(CELLS),
        "cell_cap_per_split": CELL_CAP,
        "baseline": {"class": "SearchAgent", "depth": 1, "utility": "legacy", "reply": "max_score", "exact_threshold": 6},
        "oracle": {"algorithm": "separate unpruned recursive minimax", "per_state_call_cap": ORACLE_CALL_CAP, "aggregate_seconds": ANALYSIS_CAP},
    }
    write_json(FREEZE, freeze)


def collect(lex) -> dict:
    started = time.perf_counter()
    cohort = {
        "experiment_id": "M-621",
        "status": "COLLECTING",
        "lexicon": {"name": lex.name, "path": str(Path(lex.path).resolve()), "sha256": digest(Path(lex.path))},
        "seed_range": [FIRST_SEED, LAST_SEED],
        "policy_assignment": "policy_index=(seed-FIRST_SEED) mod 4; cycle repeated within each split",
        "attempts": [],
        "development": [],
        "heldout": [],
    }
    seen: set[str] = set()
    counts: Counter = Counter()
    for seed in range(FIRST_SEED, LAST_SEED + 1):
        if time.perf_counter() - started >= GENERATION_CAP:
            cohort["status"] = "GENERATION_WALL_CAP"
            break
        policy_name = POLICIES[(seed - FIRST_SEED) % len(POLICIES)]
        game = Game.new(lex, seed=seed)
        attempt = {"seed": seed, "policy": policy_name}
        agents = [
            CapturePolicy(game, Policy(policy_name, seed * 2 + player), attempt)
            for player in range(2)
        ]
        try:
            play_match(game, lambda player: agents[player], max_turns=120)
            attempt["status"] = "NO_ELIGIBLE_STATE"
        except Captured:
            candidate = attempt.pop("candidate")
            split = candidate["split"]
            cell = candidate["cell"]
            if candidate["identity_sha256"] in seen:
                attempt["status"] = "DUPLICATE_STATE"
            elif counts[(split, cell)] >= CELL_CAP:
                attempt["status"] = "CELL_FULL"
            else:
                seen.add(candidate["identity_sha256"])
                counts[(split, cell)] += 1
                candidate["state_id"] = f"m621-{split[:3]}-{len(seen):03d}"
                cohort[split].append(candidate)
                attempt.update({"status": "CAPTURED", "state_id": candidate["state_id"], "cell": cell})
        cohort["attempts"].append(attempt)
    if cohort["status"] == "COLLECTING":
        cohort["status"] = "SEED_RANGE_COMPLETE"
    cohort["elapsed_seconds"] = round(time.perf_counter() - started, 3)
    cohort["cell_counts"] = {
        f"{split}:{cell}": counts[(split, cell)]
        for split in ("development", "heldout") for cell in CELLS
    }
    cohort["policy_capture_counts"] = {
        f"{split}:{policy}": sum(r["policy"] == policy for r in cohort[split])
        for split in ("development", "heldout") for policy in POLICIES
    }
    payload_bytes = (json.dumps(cohort, sort_keys=True, indent=2) + "\n").encode()
    cohort["cohort_sha256_before_outcomes"] = sha(payload_bytes)
    write_json(COHORT_PATH, cohort)
    write_json(COHORT_FREEZE, {
        "experiment_id": "M-621",
        "status": "COHORT_FROZEN_BEFORE_OUTCOMES",
        "cohort_sha256": digest(COHORT_PATH),
        "implementation_freeze_sha256": digest(FREEZE),
        "development_states": len(cohort["development"]),
        "heldout_states": len(cohort["heldout"]),
        "development_cells": sorted({r["cell"] for r in cohort["development"]}),
    })
    return cohort


def actions(game: Game):
    return generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon) + [pass_move()]


def clone(game: Game) -> Game:
    data = game.to_dict()
    data["history"] = []
    data["over"] = False
    data["end_reason"] = None
    data["adjustment"] = None
    return Game.from_dict(data, game.lexicon)


class Oracle:
    def __init__(self, root: int, deadline: float):
        self.root = root
        self.deadline = deadline
        self.calls = 0
        self.memo: dict[tuple, int] = {}

    def value(self, game: Game) -> int:
        self.calls += 1
        if self.calls > ORACLE_CALL_CAP:
            raise OracleCapped("per_state_call_cap")
        if self.calls % 256 == 0 and time.perf_counter() >= self.deadline:
            raise OracleCapped("aggregate_wall_cap")
        key = (
            tuple(tuple(c.token() if c is not None else None for c in row) for row in game.board.grid),
            tuple(sorted(t.token() for t in game.racks[0])),
            tuple(sorted(t.token() for t in game.racks[1])),
            game.turn, tuple(game.scores), game.consecutive_zeros, game.over, game.end_reason,
        )
        if key in self.memo:
            return self.memo[key]
        if game.over:
            result = game.scores[self.root] - game.scores[1 - self.root]
        else:
            child_values = []
            for move in actions(game):
                child = clone(game)
                child.apply(move)
                child_values.append(self.value(child))
            result = max(child_values) if game.turn == self.root else min(child_values)
        self.memo[key] = result
        return result

    def root_values(self, game: Game) -> list[dict]:
        values = []
        for move in actions(game):
            child = clone(game)
            child.apply(move)
            values.append({"action": move_id(move), "value": self.value(child)})
        return values


def validate(record: dict, lex) -> tuple[Game, int]:
    game = Game.from_dict(record["state"], lex)
    game.assert_tile_invariant()
    if game.bag or not 7 <= sum(map(len, game.racks)) <= 10:
        raise ValueError("bag/rack eligibility mismatch")
    view = game.public_view(game.turn)
    rebuilt = game_from_public_view(view)
    if rebuilt.to_dict()["board"] != game.to_dict()["board"]:
        raise ValueError("public board reconstruction mismatch")
    if rebuilt.scores != game.scores or rebuilt.turn != game.turn or rebuilt.consecutive_zeros != game.consecutive_zeros:
        raise ValueError("public score/turn/zero reconstruction mismatch")
    if [sorted(r) for r in rebuilt.to_dict()["racks"]] != [sorted(r) for r in game.to_dict()["racks"]]:
        raise ValueError("public rack reconstruction mismatch")
    legal = generate_plays(game.board, tuple(game.racks[game.turn]), lex)
    if not 1 <= len(legal) <= 64:
        raise ValueError("legal play count outside cohort range")
    return game, len(legal)


def evaluate(records: list[dict], lex, deadline: float) -> list[dict]:
    output = []
    for record in records:
        started = time.perf_counter()
        row = {"state_id": record["state_id"], "seed": record["seed"], "policy": record["policy"], "cell": record["cell"]}
        try:
            game, nlegal = validate(record, lex)
            plays = actions(game)
            baseline = SearchAgent(seed=62119001, candidates=6, trials=4)
            selected = baseline.choose(game.public_view(game.turn))
            selected_id = move_id(selected)
            legal_ids = [move_id(move) for move in plays]
            if selected_id not in legal_ids:
                raise ValueError("baseline selected an illegal root action")
            oracle = Oracle(game.turn, deadline)
            values = oracle.root_values(game)
            best = max(item["value"] for item in values)
            selected_value = next(item["value"] for item in values if item["action"] == selected_id)
            row.update({
                "status": "COMPLETE", "legal_root_actions_including_pass": len(plays),
                "baseline_action": selected_id, "baseline_exact_value": selected_value,
                "best_exact_value": best, "regret": best - selected_value,
                "root_action_values": values, "oracle_calls": oracle.calls,
                "oracle_memo_states": len(oracle.memo),
            })
        except OracleCapped as exc:
            row.update({"status": "ORACLE_CAPPED", "reason": str(exc)})
        except Exception as exc:
            row.update({"status": "INVALID", "reason": f"{type(exc).__name__}: {exc}"})
        row["elapsed_seconds"] = round(time.perf_counter() - started, 6)
        output.append(row)
        if time.perf_counter() >= deadline:
            break
    return output


def main() -> None:
    lex_path = ROOT / "mitsake" / "lexicons" / "nwl23.txt"
    lex = get_cached_lexicon(str(lex_path.resolve()))
    freeze_implementation(lex)
    cohort = collect(lex)
    started = time.perf_counter()
    deadline = started + ANALYSIS_CAP
    dev_candidates = [r for r in cohort["development"] if r["descriptors"]["root_legal_plays"] <= 32]
    dev_rows = evaluate(dev_candidates, lex, deadline)
    completed = [r for r in dev_rows if r["status"] == "COMPLETE"]
    discovery_gate = len(completed) >= 4 and any(r["regret"] >= MATERIAL_REGRET for r in completed)
    dev_result = {
        "experiment_id": "M-621", "phase": "development", "cohort_sha256": digest(COHORT_PATH),
        "status": "DISCOVERY_GATE_PASS" if discovery_gate else "DISCOVERY_GATE_FAIL",
        "candidate_count": len(dev_candidates), "rows": dev_rows, "completed": len(completed),
        "oracle_capped": sum(r["status"] == "ORACLE_CAPPED" for r in dev_rows),
        "invalid": sum(r["status"] == "INVALID" for r in dev_rows),
        "eligible_total": len(cohort["development"]), "cell_counts": cohort["cell_counts"],
        "policy_capture_counts": cohort["policy_capture_counts"],
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }
    write_json(DEV_RESULTS, dev_result)
    if discovery_gate and time.perf_counter() < deadline:
        cells = {r["cell"] for r in completed}
        heldout = [r for r in cohort["heldout"] if r["cell"] in cells and r["descriptors"]["root_legal_plays"] <= 32]
        heldout_rows = evaluate(heldout, lex, deadline)
        heldout_complete = [r for r in heldout_rows if r["status"] == "COMPLETE"]
        heldout_result = {
            "experiment_id": "M-621", "phase": "heldout", "cohort_sha256": digest(COHORT_PATH),
            "development_results_sha256": digest(DEV_RESULTS), "status": "HELDOUT_EVALUATED",
            "candidate_count": len(heldout), "rows": heldout_rows,
            "completed": len(heldout_complete),
            "material_witnesses": sum(r["regret"] >= MATERIAL_REGRET for r in heldout_complete),
        }
    else:
        heldout_result = {
            "experiment_id": "M-621", "phase": "heldout",
            "cohort_sha256": digest(COHORT_PATH),
            "status": "SEALED_DISCOVERY_GATE_FAILED_OR_BUDGET_EXHAUSTED",
        }
    write_json(HELDOUT_RESULTS, heldout_result)
    print(json.dumps({
        "cohort_status": cohort["status"],
        "development_states": len(cohort["development"]),
        "heldout_states": len(cohort["heldout"]),
        "eligible_development_for_oracle": len(dev_candidates),
        "development_status": dev_result["status"],
        "development_oracle_completed": len(completed),
        "heldout_status": heldout_result["status"],
        "cohort": str(COHORT_PATH), "development_results": str(DEV_RESULTS),
    }, indent=2))


if __name__ == "__main__":
    main()
