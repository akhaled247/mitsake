"""One-shot exact fixed-root values for M731 with append-only root rows."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ENGINE))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SPLITS = ("fixture", "development", "heldout")
CAPS = {"max_expansions": 250_000, "max_seconds": 60.0,
        "max_rss_bytes": 2 * 1024**3}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_freeze() -> dict:
    path = EXP / "M-731_implementation_freeze.json"
    if not path.is_file():
        raise RuntimeError("M731 implementation freeze is required")
    data = json.loads(path.read_text(encoding="utf-8"))
    body = dict(data)
    claimed = body.pop("freeze_sha256", None)
    actual = sha(json.dumps(body, sort_keys=True, separators=(",", ":")).encode())
    if data.get("status") != "FROZEN_PRE_FIXTURE" or claimed != actual:
        raise RuntimeError("M731 freeze status/checksum invalid")
    for item in data["frozen_files"]:
        file_path = REPO / item["path"]
        if file_path.stat().st_size != item["bytes"] or sha(file_path.read_bytes()) != item["sha256"]:
            raise RuntimeError(f"M731 frozen file changed: {item['path']}")
    native_path = REPO / data["native_binary"]["path"]
    if sha(native_path.read_bytes()) != data["native_binary"]["sha256"]:
        raise RuntimeError("M731 native binary changed")
    lexicon_path = REPO / data["lexicon"]["path"]
    if sha(lexicon_path.read_bytes()) != data["lexicon"]["sha256"]:
        raise RuntimeError("M731 lexicon changed")
    if data.get("effective_engine") != "rust":
        raise RuntimeError("M731 freeze does not specify Rust baseline")
    return data


def _template(root: dict, lexicon):
    from scrabble_engine.m675_exact_search import public_state_to_template

    view = root["public_view"]
    row = {**view, "source_seed": int(root["source_seed"]),
           "public_history": root["public_history"]}
    return public_state_to_template(row, lexicon)


def _fraction(value) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator,
            "float": float(value)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=SPLITS, required=True)
    args = parser.parse_args()
    frozen = verify_freeze()
    roots_path = EXP / f"M-731_{args.split}_roots.json"
    results_path = EXP / f"M-731_{args.split}_values.jsonl"
    if not roots_path.is_file() or results_path.exists():
        raise FileNotFoundError("M731 roots missing or values are already frozen")
    cohort = json.loads(roots_path.read_text(encoding="utf-8"))
    if (cohort.get("experiment") != "M731" or cohort.get("split") != args.split
            or cohort.get("implementation_freeze_sha256") != frozen["freeze_sha256"]):
        raise ValueError("M731 cohort identity mismatch")
    roots = cohort["roots"]
    cohort_body = dict(cohort)
    claimed_cohort = cohort_body.pop("cohort_sha256", None)
    if claimed_cohort != sha(json.dumps(cohort_body, sort_keys=True, separators=(",", ":")).encode()):
        raise ValueError("M731 cohort digest mismatch")
    low, high = {"fixture": (7310001, 7310020),
                 "development": (73101001, 73101200),
                 "heldout": (73102001, 73102200)}[args.split]
    for root in roots:
        root_body = dict(root)
        claimed_root = root_body.pop("root_sha256", None)
        if claimed_root != sha(json.dumps(root_body, sort_keys=True, separators=(",", ":")).encode()):
            raise ValueError("M731 root digest mismatch")
        if not low <= int(root["source_seed"]) <= high:
            raise ValueError("M731 source seed outside registered split")
        view_fields = {"board", "rack", "unseen", "opponent_rack_size", "bag_count",
                       "scores", "player", "endgame_mode", "consecutive_zeros"}
        if set(root["public_view"]) != view_fields:
            raise ValueError("M731 public view schema mismatch")
        if root["public_view"]["bag_count"] != 1 or len(root["public_view"]["rack"]) != 7:
            raise ValueError("M731 root eligibility mismatch")
    if len(roots) < (3 if args.split == "fixture" else 8):
        raise RuntimeError("M731 source-root quota failed; do not score a partial split")
    selected = sorted(roots, key=lambda root: (
        int(root["legal_count"]), int(root["source_seed"]), int(root["turn_index"])
    ))[:(3 if args.split == "fixture" else 8)]
    if len({int(root["source_seed"]) for root in selected}) != len(selected):
        raise ValueError("M731 selected roots are not from distinct games")

    from scrabble_engine.agents import HeuristicAgent, SearchAgent
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.m675_exact_search import SearchBudget, worlds_from_public_state
    from scrabble_engine.m699_belief_dag import ExactBeliefDAGSolver
    from scrabble_engine.m731_oracle import exact_root_action_values as oracle_values
    from scrabble_engine.moves import generate_plays, notation
    from scrabble_engine.native_bridge import native_list_plays

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    results_path.parent.mkdir(parents=True, exist_ok=True)
    root_rows = []
    total_started = time.monotonic()
    with results_path.open("x", encoding="utf-8", newline="\n") as stream:
        for ordinal, root in enumerate(selected):
            started = time.monotonic()
            view = deserialize_view(root["public_view"], lexicon)
            template = _template(root, lexicon)
            python_plays = generate_plays(view.board, view.rack, view.lexicon)
            native_plays = native_list_plays(view.board, view.rack, view.lexicon)
            identity = lambda move: (move.kind, move.placement_key(), tuple(move.exchange))
            if (len(python_plays) != int(root["legal_count"])
                    or {identity(move) for move in python_plays}
                    != {identity(move) for move in native_plays}):
                raise AssertionError("M731 Python/native legal-action set parity failed")
            hidden_world_count = len(worlds_from_public_state(template, root_player=view.player))
            champion_agent = SearchAgent(
                seed=int(root["source_seed"]), candidates=6, trials=4,
                exact_endgame=True, exact_endgame_tile_threshold=6,
                opponent_rack_model="uniform", reply_eval="max_score",
                rollout_utility="legacy", rollout_depth=1,
                reject_score_sacrifice_override=True,
            )
            champion_move = champion_agent.choose(view)
            equity_move = HeuristicAgent().choose(view)
            budget = SearchBudget(**CAPS)
            solver = ExactBeliefDAGSolver(budget)
            values = solver.action_values_from_public_root(template, root_player=view.player)
            primary_expansions = budget.expansions
            if not values:
                raise RuntimeError("M731 exact solver returned no legal action values")
            primary_moves = [action for action, _value in values]
            primary_values = [value for _action, value in values]
            if any(value.denominator <= 0 for value in primary_values):
                raise AssertionError("invalid exact rational value")

            oracle_rows = None
            is_oracle_root = (ordinal < (1 if args.split == "fixture" else 2))
            if is_oracle_root:
                independent = oracle_values(
                    template, root_player=view.player, budget=budget
                )
                oracle_by_move = {identity(move): value for move, value in independent}
                if len(oracle_by_move) != len(primary_moves):
                    raise AssertionError("M731 independent oracle action-count mismatch")
                for action, value in values:
                    if oracle_by_move.get(identity(action)) != value:
                        raise AssertionError("M731 independent oracle exact value mismatch")
                oracle_rows = {
                    "action_count": len(independent),
                    "cumulative_expansions": budget.expansions,
                    "parity": "PASS",
                }

            move_to_index = {identity(move): i for i, move in enumerate(primary_moves)}
            if identity(champion_move) not in move_to_index or identity(equity_move) not in move_to_index:
                raise AssertionError("M731 baseline action is outside the common legal support")
            best_value = max(primary_values)
            row = {
                "experiment": "M731", "split": args.split,
                "implementation_freeze_sha256": frozen["freeze_sha256"],
                "root_ordinal": ordinal,
                "source_seed": int(root["source_seed"]),
                "turn_index": int(root["turn_index"]),
                "root_sha256": root["root_sha256"],
                "bag_count": int(view.bag_count),
                "legal_placement_count": int(root["legal_count"]),
                "hidden_worlds": hidden_world_count,
                "action_count": len(values),
                "actions": [
                    {"notation": notation(view.board, action), "value": _fraction(value)}
                    for action, value in values
                ],
                "best_value": _fraction(best_value),
                "champion_action": notation(view.board, champion_move),
                "champion_value": _fraction(primary_values[move_to_index[identity(champion_move)]]),
                "champion_regret": _fraction(best_value - primary_values[move_to_index[identity(champion_move)]]),
                "equity_action": notation(view.board, equity_move),
                "equity_value": _fraction(primary_values[move_to_index[identity(equity_move)]]),
                "equity_regret": _fraction(best_value - primary_values[move_to_index[identity(equity_move)]]),
                "primary_expansions": primary_expansions,
                "cumulative_expansions": budget.expansions,
                "primary_wall_seconds": time.monotonic() - started,
                "independent_oracle": oracle_rows,
            }
            if time.monotonic() - started > CAPS["max_seconds"]:
                raise TimeoutError("M731 combined root work exceeded 60-second cap")
            encoded = json.dumps(row, sort_keys=True, separators=(",", ":"))
            row["row_sha256"] = sha(encoded.encode())
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            root_rows.append(row)
            print(f"M731 {args.split}: root={ordinal+1}/{len(selected)} actions={len(values)} "
                  f"expansions={budget.expansions} wall={row['primary_wall_seconds']:.2f}s", flush=True)

    print(json.dumps({"split": args.split, "scored_roots": len(root_rows),
                      "elapsed_seconds": time.monotonic() - total_started,
                      "roots_sha256": sha(roots_path.read_bytes()),
                      "values_sha256": sha(results_path.read_bytes())}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
