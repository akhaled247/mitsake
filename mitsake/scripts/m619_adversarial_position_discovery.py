"""M619: collect reachable endgames, then search a frozen cohort for exact regret."""
from __future__ import annotations

import hashlib
import json
import platform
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

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT_PATH = OUT / "M-619_position_cohort.json"
FREEZE_PATH = OUT / "M-619_implementation_freeze.json"
COHORT_FREEZE_PATH = OUT / "M-619_cohort_freeze.json"
RESULTS_PATH = OUT / "M-619_development_results.json"
HELDOUT_PATH = OUT / "M-619_heldout_results.json"
SEEDS = range(61910001, 61910049)
DEV_LAST = 61910024
CELL_CAP = 4
GENERATION_CAP_S = 600.0
ORACLE_CALL_CAP = 150_000
ANALYSIS_CAP_S = 600.0
REGRET_GATE = 20
DEV_MIN_COMPLETED = 4


class Captured(Exception):
    pass


class OracleCapped(Exception):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def atomic_json(path: Path, data: object) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    write_json(temp, data)
    temp.replace(path)


def cell_for(rack_total: int, play_count: int) -> str:
    rack_bin = "7-8" if rack_total <= 8 else "9-10"
    play_bin = "1-4" if play_count <= 4 else "5-12"
    return f"rack_{rack_bin}__plays_{play_bin}"


def identity(game: Game) -> dict:
    data = game.to_dict()
    return {
        "lexicon": game.lexicon.name,
        "board": data["board"],
        "racks": [sorted(r) for r in data["racks"]],
        "turn": game.turn,
        "scores": list(game.scores),
        "consecutive_zeros": game.consecutive_zeros,
    }


def move_identity(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [
            {"row": p.row, "col": p.col, "letter": p.letter, "is_blank": p.is_blank}
            for p in move.placements
        ],
        "score": move.score,
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
        "exchange": list(move.exchange),
    }


class CaptureGreedy:
    def __init__(self, game: Game, attempt: dict):
        self.game = game
        self.attempt = attempt
        self.greedy = GreedyAgent()

    def choose(self, view):
        game = self.game
        rack_total = sum(len(r) for r in game.racks)
        if not game.over and not game.bag and 7 <= rack_total <= 10:
            plays = generate_plays(view.board, view.rack, view.lexicon)
            if 1 <= len(plays) <= 12:
                key = cell_for(rack_total, len(plays))
                data = game.to_dict()
                ident = identity(game)
                self.attempt["candidate"] = {
                    "seed": game.seed,
                    "split": "development" if game.seed <= DEV_LAST else "heldout",
                    "cell": key,
                    "identity_sha256": sha(json.dumps(ident, sort_keys=True, separators=(",", ":")).encode()),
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
        return self.greedy.choose(view)


def freeze_implementation(lex) -> None:
    freeze = {
        "experiment_id": "M-619",
        "status": "FROZEN_BEFORE_COLLECTION",
        "script_sha256": sha(Path(__file__).read_bytes()),
        "agents_sha256": sha((ROOT / "mitsake/scrabble_engine/agents.py").read_bytes()),
        "endgame_sha256": sha((ROOT / "mitsake/scrabble_engine/endgame.py").read_bytes()),
        "game_sha256": sha((ROOT / "mitsake/scrabble_engine/game.py").read_bytes()),
        "moves_sha256": sha((ROOT / "mitsake/scrabble_engine/moves.py").read_bytes()),
        "native_search_sha256": sha((ROOT / "mitsake/scrabble_native/src/search.rs").read_bytes()),
        "lexicon": {"name": lex.name, "path": str(Path(lex.path).resolve()), "sha256": sha(Path(lex.path).read_bytes())},
        "python": platform.python_version(),
        "platform": platform.platform(),
        "rust_engine_enabled": rust_engine_enabled(),
        "seed_range": [min(SEEDS), max(SEEDS)],
        "development_last_seed": DEV_LAST,
        "baseline": {
            "class": "SearchAgent",
            "rollout_depth": 1,
            "rollout_utility": "legacy",
            "reply_eval": "max_score",
            "reject_score_sacrifice_override": True,
            "exact_endgame": True,
            "exact_endgame_tile_threshold": 6,
            "candidates": 6,
            "trials": 4,
        },
        "oracle": {"algorithm": "unpruned recursive minimax", "per_state_call_cap": ORACLE_CALL_CAP, "aggregate_wall_cap_seconds": ANALYSIS_CAP_S},
    }
    atomic_json(FREEZE_PATH, freeze)


def collect(lex) -> dict:
    started = time.perf_counter()
    cohort = {
        "experiment_id": "M-619",
        "status": "COLLECTING",
        "lexicon": {"name": lex.name, "path": str(Path(lex.path).resolve()), "sha256": sha(Path(lex.path).read_bytes())},
        "seed_range": [min(SEEDS), max(SEEDS)],
        "development_last_seed": DEV_LAST,
        "cell_cap": CELL_CAP,
        "attempts": [],
        "development": [],
        "heldout": [],
    }
    seen: set[str] = set()
    counts: Counter = Counter()
    for seed in SEEDS:
        if time.perf_counter() - started >= GENERATION_CAP_S:
            cohort["status"] = "GENERATION_WALL_CAP"
            break
        game = Game.new(lex, seed=seed)
        attempt = {"seed": seed, "candidate": None}
        agents = [CaptureGreedy(game, attempt), CaptureGreedy(game, attempt)]
        try:
            play_match(game, lambda player: agents[player], max_turns=120)
            attempt["status"] = "NO_ELIGIBLE_POSITION"
        except Captured:
            candidate = attempt.pop("candidate")
            digest = candidate["identity_sha256"]
            split = candidate["split"]
            if digest in seen:
                attempt["status"] = "DUPLICATE_POSITION"
            elif counts[(split, candidate["cell"])] >= CELL_CAP:
                attempt["status"] = "CELL_FULL"
            else:
                seen.add(digest)
                counts[(split, candidate["cell"])] += 1
                candidate["state_id"] = f"m619-{split[:3]}-{len(seen):03d}"
                cohort[split].append(candidate)
                attempt["status"] = "CAPTURED"
                attempt["state_id"] = candidate["state_id"]
        cohort["attempts"].append(attempt)
    if cohort["status"] == "COLLECTING":
        cohort["status"] = "SEED_RANGE_COMPLETE"
    cohort["elapsed_seconds"] = round(time.perf_counter() - started, 3)
    cohort["cell_counts"] = {f"{split}:{cell}": counts[(split, cell)] for split in ("development", "heldout") for cell in (
        "rack_7-8__plays_1-4", "rack_7-8__plays_5-12", "rack_9-10__plays_1-4", "rack_9-10__plays_5-12"
    )}
    cohort_bytes = (json.dumps(cohort, indent=2, sort_keys=True) + "\n").encode()
    cohort["cohort_sha256_before_outcomes"] = sha(cohort_bytes)
    atomic_json(COHORT_PATH, cohort)
    atomic_json(COHORT_FREEZE_PATH, {
        "experiment_id": "M-619",
        "status": "COHORT_FROZEN_BEFORE_OUTCOMES",
        "cohort_sha256": sha(COHORT_PATH.read_bytes()),
        "cohort_sha256_before_outcomes": cohort["cohort_sha256_before_outcomes"],
        "implementation_freeze_sha256": sha(FREEZE_PATH.read_bytes()),
        "development_state_count": len(cohort["development"]),
        "heldout_state_count": len(cohort["heldout"]),
    })
    return cohort


def action_list(game: Game):
    return generate_plays(game.board, tuple(game.racks[game.turn]), game.lexicon) + [pass_move()]


def clone(game: Game) -> Game:
    data = game.to_dict()
    data["history"] = []
    data["over"] = False
    data["end_reason"] = None
    data["adjustment"] = None
    return Game.from_dict(data, game.lexicon)


class ExactOracle:
    def __init__(self, root_player: int, global_deadline: float):
        self.root_player = root_player
        self.global_deadline = global_deadline
        self.calls = 0
        self.memo: dict[tuple, int] = {}

    def value(self, game: Game) -> int:
        self.calls += 1
        if self.calls > ORACLE_CALL_CAP:
            raise OracleCapped("per_state_call_cap")
        if self.calls % 256 == 0 and time.perf_counter() > self.global_deadline:
            raise OracleCapped("aggregate_wall_cap")
        key = (
            tuple(tuple(c.token() if c is not None else None for c in row) for row in game.board.grid),
            tuple(sorted(t.token() for t in game.racks[0])),
            tuple(sorted(t.token() for t in game.racks[1])),
            game.turn,
            tuple(game.scores),
            game.consecutive_zeros,
            game.over,
            game.end_reason,
        )
        if key in self.memo:
            return self.memo[key]
        if game.over:
            result = game.scores[self.root_player] - game.scores[1 - self.root_player]
            self.memo[key] = result
            return result
        values = []
        for action in action_list(game):
            child = clone(game)
            child.apply(action)
            values.append(self.value(child))
        result = max(values) if game.turn == self.root_player else min(values)
        self.memo[key] = result
        return result

    def root_values(self, game: Game) -> list[dict]:
        out = []
        for action in action_list(game):
            child = clone(game)
            child.apply(action)
            out.append({"action": move_identity(action), "value": self.value(child)})
        return out


def validate_state(record: dict, lex) -> tuple[Game, dict]:
    game = Game.from_dict(record["state"], lex)
    game.assert_tile_invariant()
    if game.bag or not 7 <= sum(map(len, game.racks)) <= 10:
        raise ValueError("state eligibility invariant failed")
    view = game.public_view(game.turn)
    reconstructed = game_from_public_view(view)
    if reconstructed.to_dict()["board"] != game.to_dict()["board"]:
        raise ValueError("public reconstruction board mismatch")
    if reconstructed.scores != game.scores or reconstructed.turn != game.turn:
        raise ValueError("public reconstruction turn/score mismatch")
    if [sorted(r) for r in reconstructed.to_dict()["racks"]] != [sorted(r) for r in game.to_dict()["racks"]]:
        raise ValueError("public reconstruction rack mismatch")
    actions = action_list(game)
    if not 2 <= len(actions) <= 13:
        raise ValueError("root action count outside frozen range")
    return game, {"public_reconstruction": "PASS", "legal_root_actions": len(actions), "tile_invariant": "PASS"}


def evaluate_records(records: list[dict], lex, deadline: float) -> list[dict]:
    rows = []
    for record in records:
        state_started = time.perf_counter()
        row = {"state_id": record["state_id"], "cell": record["cell"], "seed": record["seed"], "status": "STARTED"}
        try:
            game, checks = validate_state(record, lex)
            baseline = SearchAgent(seed=61919001, candidates=6, trials=4)
            selected = baseline.choose(game.public_view(game.turn))
            selected_id = move_identity(selected)
            legal_ids = [move_identity(m) for m in action_list(game)]
            if selected_id not in legal_ids:
                raise ValueError("baseline returned a non-legal root action")
            oracle = ExactOracle(game.turn, deadline)
            values = oracle.root_values(game)
            best_value = max(item["value"] for item in values)
            chosen_value = next(item["value"] for item in values if item["action"] == selected_id)
            row.update(checks)
            row.update({
                "status": "COMPLETE",
                "baseline_action": selected_id,
                "baseline_exact_value": chosen_value,
                "best_exact_value": best_value,
                "regret": best_value - chosen_value,
                "root_action_values": values,
                "oracle_calls": oracle.calls,
                "oracle_memo_states": len(oracle.memo),
            })
        except OracleCapped as exc:
            row.update({"status": "ORACLE_CAPPED", "reason": str(exc)})
        except Exception as exc:
            row.update({"status": "INVALID", "reason": f"{type(exc).__name__}: {exc}"})
        row["elapsed_seconds"] = round(time.perf_counter() - state_started, 6)
        rows.append(row)
        if time.perf_counter() > deadline:
            break
    return rows


def main() -> None:
    lex_path = ROOT / "mitsake" / "lexicons" / "nwl23.txt"
    if not lex_path.is_file():
        raise FileNotFoundError(lex_path)
    lex = get_cached_lexicon(str(lex_path.resolve()))
    freeze_implementation(lex)
    cohort = collect(lex)
    dev = cohort["development"]
    heldout = cohort["heldout"]
    started = time.perf_counter()
    deadline = started + ANALYSIS_CAP_S
    dev_rows = evaluate_records(dev, lex, deadline)
    completed = [r for r in dev_rows if r["status"] == "COMPLETE"]
    gate = len(completed) >= DEV_MIN_COMPLETED and any(r["regret"] >= REGRET_GATE for r in completed)
    dev_results = {
        "experiment_id": "M-619", "phase": "development", "cohort_sha256": sha(COHORT_PATH.read_bytes()),
        "status": "DISCOVERY_GATE_PASS" if gate else "DISCOVERY_GATE_FAIL",
        "rows": dev_rows, "completed": len(completed), "oracle_capped": sum(r["status"] == "ORACLE_CAPPED" for r in dev_rows),
        "invalid": sum(r["status"] == "INVALID" for r in dev_rows), "gate_threshold": REGRET_GATE,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }
    atomic_json(RESULTS_PATH, dev_results)
    if gate and time.perf_counter() <= deadline:
        development_cells = {r["cell"] for r in completed}
        heldout_selected = [r for r in heldout if r["cell"] in development_cells]
        heldout_rows = evaluate_records(heldout_selected, lex, deadline)
        heldout_completed = [r for r in heldout_rows if r["status"] == "COMPLETE"]
        heldout_result = {
            "experiment_id": "M-619", "phase": "heldout", "cohort_sha256": sha(COHORT_PATH.read_bytes()),
            "development_result_sha256": sha(RESULTS_PATH.read_bytes()),
            "status": "HELDOUT_EVALUATED", "rows": heldout_rows, "completed": len(heldout_completed),
            "material_witnesses": sum(r["regret"] >= REGRET_GATE for r in heldout_completed),
            "elapsed_seconds": round(time.perf_counter() - started, 3),
        }
        atomic_json(HELDOUT_PATH, heldout_result)
    else:
        atomic_json(HELDOUT_PATH, {"experiment_id": "M-619", "phase": "heldout", "status": "SEALED_DISCOVERY_GATE_FAILED_OR_BUDGET_EXHAUSTED", "cohort_sha256": sha(COHORT_PATH.read_bytes())})
    print(json.dumps({
        "cohort_status": cohort["status"], "development_states": len(dev), "heldout_states": len(heldout),
        "development_status": dev_results["status"], "development_completed": len(completed),
        "heldout_status": json.loads(HELDOUT_PATH.read_text(encoding="utf-8"))["status"],
        "cohort": str(COHORT_PATH), "freeze": str(FREEZE_PATH), "results": str(RESULTS_PATH),
    }, indent=2))


if __name__ == "__main__":
    main()
