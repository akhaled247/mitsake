"""Select replayable Mitsake positions from complete EX043 games.

Output contains only pre-move public state and the observed action. Rankings are
descriptive diagnostics, not causal attribution or a strength result.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import FORBIDDEN_FIELDS, deserialize_view
from scrabble_engine.moves import generate_plays

PRIVATE_FIELDS = frozenset({"acting_rack_before", "macondo_rack", "private_view", "rack_contents", "bag_order"})


def _forbidden_paths(value: Any, path: str = "event") -> list[str]:
    if isinstance(value, dict):
        found = [f"{path}.{key}" for key in value if key in FORBIDDEN_FIELDS or key in PRIVATE_FIELDS]
        for key, child in value.items():
            found.extend(_forbidden_paths(child, f"{path}.{key}"))
        return found
    if isinstance(value, list):
        return [item for index, child in enumerate(value) for item in _forbidden_paths(child, f"{path}[{index}]")]
    return []


def _finite(value: object) -> bool:
    return (not isinstance(value, bool) and isinstance(value, (int, float))
            and math.isfinite(float(value)))


def _placement_key(action: dict[str, Any]) -> tuple:
    return tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"]))
                        for p in action["placements"]))


def _normalize_event_board(board: object) -> list[list[str | None]]:
    if not isinstance(board, list) or len(board) != 15:
        raise ValueError("event board_before must contain 15 rows")
    normalized = []
    for row in board:
        if isinstance(row, str):
            if len(row) != 15:
                raise ValueError("event board_before row must contain 15 cells")
            normalized.append([None if cell == "." else cell for cell in row])
        elif isinstance(row, list) and len(row) == 15:
            normalized.append(row)
        else:
            raise ValueError("event board_before row has invalid shape")
    return normalized


def _validate_public_replay(event: dict[str, Any], lexicon) -> None:
    view_data = event.get("public_view_before")
    action = event.get("move_before")
    if not isinstance(view_data, dict) or not isinstance(action, dict):
        raise ValueError("search event lacks replayable public view/action")
    if FORBIDDEN_FIELDS.intersection(view_data):
        raise ValueError("public view contains hidden-state field")
    if set(view_data) != {"board", "rack", "unseen", "opponent_rack_size", "bag_count",
                          "scores", "player", "endgame_mode", "consecutive_zeros"}:
        raise ValueError("public view schema mismatch")
    if view_data["player"] != event["player"]:
        raise ValueError("public view is not from the acting Mitsake seat")
    if view_data["board"] != _normalize_event_board(event.get("board_before")):
        raise ValueError("pre-move view board differs from event board_before")
    if view_data["scores"] != event.get("scores_before"):
        raise ValueError("pre-move view scores differ from event scores_before")
    if view_data["bag_count"] != event.get("bag_count_before"):
        raise ValueError("pre-move view bag count differs from event")
    view = deserialize_view(view_data, lexicon)
    legal_moves = generate_plays(view.board, view.rack, lexicon)
    if action.get("kind") == "play":
        legal = {_placement_key({"placements": [
            {"row": p.row, "col": p.col, "letter": p.letter, "is_blank": p.is_blank}
            for p in move.placements]}) for move in legal_moves}
        if _placement_key(action) not in legal:
            raise ValueError("observed Mitsake action is not legal from its pre-move view")
    elif action.get("kind") == "exchange":
        from collections import Counter
        if view.bag_count < 7 or not action.get("exchange"):
            raise ValueError("observed exchange is illegal from its pre-move view")
        if not Counter(action["exchange"]) <= Counter(tile.token() for tile in view.rack):
            raise ValueError("observed exchange uses tiles outside the acting rack")
    elif action.get("kind") == "pass":
        pass
    else:
        raise ValueError("unknown observed action kind")


def select_positions(panel: dict[str, Any], events: list[dict[str, Any]], lexicon,
                     *, costly_count: int = 5) -> dict[str, Any]:
    if panel.get("truncated_games", 0) != 0:
        raise ValueError("panel contains truncated games")
    games = panel.get("games_detail")
    if not isinstance(games, list) or not games:
        raise ValueError("panel lacks game summaries")
    by_index = {int(g["index"]): g for g in games}
    rows_by_game: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in events:
        if row.get("event_type", "completed_decision") != "completed_decision":
            raise ValueError("turn telemetry contains a failed decision")
        rows_by_game[int(row["game_index"])].append(row)
    if set(rows_by_game) != set(by_index):
        raise ValueError("turn telemetry does not cover exactly the reported games")
    if panel.get("seat_swap_pairs") is True:
        pair_seeds = set()
        pair_seats = set()
        for index, rows in rows_by_game.items():
            pair_seeds.update(int(row["seed"]) for row in rows)
            pair_seats.update(int(row["search_seat"]) for row in rows)
        if len(rows_by_game) != 2 or len(pair_seeds) != 1 or pair_seats != {0, 1}:
            raise ValueError("turn telemetry seat-swap pair lacks shared seed/opposite seats")

    candidates: list[dict[str, Any]] = []
    ordinary: list[dict[str, Any]] = []
    helper_metrics_present = True
    helper_internal_total_ms = 0.0
    charged_by_game: dict[str, dict[str, float]] = {}
    for index, game in by_index.items():
        if game.get("truncated") is not False or not game.get("end_reason"):
            raise ValueError(f"game {index} is incomplete")
        rows = sorted(rows_by_game[index], key=lambda r: int(r["turn_index"]))
        if [int(r["turn_index"]) for r in rows] != list(range(len(rows))):
            raise ValueError(f"game {index} has missing or duplicate turn events")
        if not rows[-1].get("game_over"):
            raise ValueError(f"game {index} has no terminal turn event")
        search_rows = [row for row in rows if row["agent_id"] == "search"]
        macondo_rows = [row for row in rows if row["agent_id"] != "search"]
        if any(int(row.get("seed", -1)) != int(game.get("seed", -2)) for row in rows):
            raise ValueError(f"game {index} turn seeds differ from panel summary")
        if len({int(row["search_seat"]) for row in rows}) != 1:
            raise ValueError(f"game {index} has inconsistent search-seat assignment")
        search_clocks = game.get("full_decision_wall_ms_by_decision")
        if (not isinstance(search_clocks, list) or len(search_clocks) != len(search_rows)
                or any(not _finite(value) or value < 0 for value in search_clocks)):
            raise ValueError(f"game {index} Mitsake internal clock series is missing or inconsistent")
        helper_clocks = game.get("macondo_bestplay_wall_ms_by_decision")
        helper_errors = game.get("macondo_bestplay_context_errors")
        event_helper_clocks = [
            (row.get("decision_provenance") or {}).get("helper_bestplay_elapsed_ms")
            for row in macondo_rows
        ]
        if not isinstance(helper_clocks, list) and not isinstance(helper_errors, list):
            helper_metrics_present = False
        else:
            if (not isinstance(helper_clocks, list) or len(helper_clocks) != len(macondo_rows)
                    or not isinstance(helper_errors, list) or len(helper_errors) != len(macondo_rows)):
                raise ValueError(f"game {index} Macondo helper clock series is missing or inconsistent")
            if any(not _finite(value) or value < 0 for value in helper_clocks):
                raise ValueError(f"game {index} Macondo helper clock series contains invalid values")
            if any(not _finite(value) or not math.isclose(float(value), float(summary), abs_tol=1e-6)
                   for value, summary in zip(event_helper_clocks, helper_clocks)):
                raise ValueError(f"game {index} event and report BestPlay clocks do not reconcile")
            if any(error for error in helper_errors):
                helper_metrics_present = False
            if any((row.get("decision_provenance") or {}).get("helper_context_error") != error
                   for row, error in zip(macondo_rows, helper_errors)):
                raise ValueError(f"game {index} event and report BestPlay context errors do not reconcile")
            if any(value <= 0 for value in helper_clocks):
                helper_metrics_present = False
            helper_internal_total_ms += sum(float(value) for value in helper_clocks)
        charged_by_game[str(index)] = {
            "search_wall_ms": sum(float(row["decision_elapsed_ms"]) for row in search_rows),
            "macondo_wall_ms": sum(float(row["decision_elapsed_ms"]) for row in macondo_rows),
        }
        for row in rows:
            leaked = _forbidden_paths(row)
            if leaked:
                raise ValueError(f"turn event contains hidden/private state: {leaked[0]}")
            if not _finite(row.get("decision_elapsed_ms")) or row["decision_elapsed_ms"] < 0:
                raise ValueError("charged actor decision wall missing or invalid")
            if row["agent_id"] == "search":
                if (not _finite(row.get("search_full_decision_wall_ms"))
                        or not _finite(row.get("search_native_call_ms"))
                        or not _finite(row.get("search_algorithm_elapsed_ms"))):
                    raise ValueError("search-internal timing missing or invalid")
                _validate_public_replay(row, lexicon)
            else:
                provenance = row.get("decision_provenance") or {}
                if provenance.get("decision_status") != "completed":
                    raise ValueError("Macondo decision lacks completed-decision provenance")
                if provenance.get("fallback_reason") is not None:
                    raise ValueError("Macondo used an unclassified fallback")
                if provenance.get("illegal_candidate_count") != 0:
                    raise ValueError("Macondo returned or skipped an illegal candidate")
                if provenance.get("helper_bestplay_metric_emitted"):
                    if (not _finite(provenance.get("helper_bestplay_elapsed_ms"))
                            or provenance["helper_bestplay_elapsed_ms"] <= 0):
                        helper_metrics_present = False
                    if provenance.get("helper_context_error"):
                        helper_metrics_present = False
                else:
                    helper_metrics_present = False
        if not search_rows:
            raise ValueError(f"game {index} has no Mitsake decisions")
        middle = sorted(search_rows, key=lambda r: float(r["decision_elapsed_ms"]))[len(search_rows) // 2]
        ordinary.append(_replay_record(middle, "ordinary_median_search_turn"))
        if int(game.get("spread_search", 0)) < 0:
            candidates.extend(_replay_record(row, "clock_heavy_decision_in_search_loss") for row in search_rows)

    clock_heavy = sorted(
        candidates,
        key=lambda r: float(r["clocks"]["search_full_decision_wall_ms"]),
        reverse=True,
    )[:costly_count]
    return {
        "schema_version": 1,
        "status": "descriptive_replay_diagnostics_only",
        "complete_games": len(games),
        "charged_actor_wall_valid": True,
        "search_internal_clock_valid": True,
        "charged_decision_wall_ms_by_actor": {
            "search": sum(float(row["decision_elapsed_ms"]) for rows in rows_by_game.values() for row in rows if row["agent_id"] == "search"),
            "macondo": sum(float(row["decision_elapsed_ms"]) for rows in rows_by_game.values() for row in rows if row["agent_id"] != "search"),
        },
        "charged_decision_wall_ms_by_game": charged_by_game,
        "macondo_bestplay_internal_ms_total": helper_internal_total_ms,
        "macondo_helper_search_clock_valid": helper_metrics_present,
        "macondo_helper_clock_note": "helper BestPlay time is emitted internal time; charged Macondo decision wall includes process and protocol overhead",
        "ordinary_positions": ordinary,
        "clock_heavy_positions_from_search_losses": clock_heavy,
        "move_error_analysis": "not_assessed; clock-heavy positions are not labeled as errors",
    }


def _replay_record(row: dict[str, Any], label: str) -> dict[str, Any]:
    provenance = row.get("decision_provenance") or {}
    return {
        "seed": row["seed"], "game_index": row["game_index"],
        "turn_index": row["turn_index"], "classification": label,
        "public_view_before": row["public_view_before"],
        "action": row["move_before"],
        "clocks": {
            "charged_actor_decision_wall_ms": row["decision_elapsed_ms"],
            "search_full_decision_wall_ms": row.get("search_full_decision_wall_ms"),
            "search_native_call_ms": row.get("search_native_call_ms"),
            "search_algorithm_elapsed_ms": row.get("search_algorithm_elapsed_ms"),
            "macondo_helper_bestplay_elapsed_ms": provenance.get("helper_bestplay_elapsed_ms"),
            "macondo_helper_bestplay_elapsed_ns": provenance.get("helper_bestplay_elapsed_ns"),
            "fallback_provenance": row.get("search_fallback_provenance") if row.get("agent_id") == "search" else provenance.get("fallback_reason"),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--turns", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--costly-count", type=int, default=5)
    args = parser.parse_args(argv)
    panel = json.loads(args.panel.read_text(encoding="utf-8"))
    events = [json.loads(line) for line in args.turns.read_text(encoding="utf-8").splitlines() if line.strip()]
    result = select_positions(panel, events, get_cached_lexicon(args.lexicon), costly_count=args.costly_count)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
