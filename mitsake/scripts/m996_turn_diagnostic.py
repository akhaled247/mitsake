"""Rank EX043 turn-telemetry intervals by largest negative two-ply spread deltas.

Descriptive engine-diagnosis aid only: attributes spread movement across a Mitsake
decision and the opponent reply until Mitsake's next decision. Not counterfactual
regret, not causal attribution, not a strength claim.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

from scrabble_engine.m692_public_data import FORBIDDEN_FIELDS

STATUS = "descriptive_two_ply_attribution_only"
ATTRIBUTION_LIMITATION = (
    "Each ranked interval measures spread_search_before at the next Mitsake/search "
    "decision minus spread_search_before at the root decision, spanning our selected "
    "move and the opponent reply. This is descriptive attribution across observed "
    "play; it is not counterfactual regret, not a causal estimate of move quality, "
    "and not evidence for promotion or rejection of engine defaults."
)
SPREAD_DEFINITION = "spread_search = Mitsake/search seat score minus opponent score"

TURN_KEY_FIELDS = ("seed", "game_index", "turn_index")
REQUIRED_EVENT_FIELDS = (
    *TURN_KEY_FIELDS,
    "player",
    "agent_id",
    "spread_search_before",
    "spread_search_after",
)

OPPONENT_REPLY_PUBLIC_FIELDS = (
    "turn_index",
    "player",
    "agent_id",
    "move_kind",
    "move_notation",
    "move_words",
    "move_score",
    "decision_elapsed_ms",
    "scores_before",
    "scores_after",
    "board_before",
    "board_after",
    "bag_count_before",
    "bag_count_after",
    "spread_search_before",
    "spread_search_after",
)

REQUIRED_TURN_TELEMETRY_FLAGS: dict[str, bool] = {
    "turn_telemetry_includes_search_rack": True,
    "turn_telemetry_includes_search_public_views": True,
    "turn_telemetry_includes_macondo_rack": False,
}
REQUIRED_M996_CAPTURE_FLAGS: dict[str, bool] = {
    "include_search_public_views_in_turns": True,
    "include_search_rack_in_turns": True,
    "include_macondo_rack_in_turns": False,
}

PRIVATE_RACK_FIELDS = frozenset(
    {
        "acting_rack_before",
        "macondo_rack",
        "opponent_rack",
        "hidden_rack",
        "rack_contents",
        "private_view",
        "bag_order",
    }
)


def _finite_number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def _require_int(value: object, *, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field} must be int, got {type(value).__name__}")
    return value


def expected_game_seed(base_seed: int, game_index: int) -> int:
    return int(base_seed) + int(game_index) // 2


def atomic_write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
        text=True,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _require_decision_public_view_board_and_rack(view: Mapping[str, Any]) -> None:
    board = view.get("board")
    if not isinstance(board, list) or len(board) != 15:
        raise ValueError("public_view_before.board must be a 15x15 grid")
    for row_index, row in enumerate(board):
        if not isinstance(row, list) or len(row) != 15:
            raise ValueError(f"public_view_before.board row {row_index} must have 15 cells")
    rack = view.get("rack")
    if not isinstance(rack, list) or not rack:
        raise ValueError("public_view_before.rack must be a non-empty acting rack list")
    for tile in rack:
        if not isinstance(tile, str) or not tile:
            raise ValueError("public_view_before.rack entries must be non-empty strings")


def sanitize_public_view(view: object) -> dict[str, Any]:
    if not isinstance(view, dict):
        raise ValueError("public_view_before must be an object")
    leaked = FORBIDDEN_FIELDS.intersection(view)
    if leaked:
        raise ValueError(f"public_view_before contains forbidden fields: {sorted(leaked)}")
    extra_private = PRIVATE_RACK_FIELDS.intersection(view)
    if extra_private:
        raise ValueError(f"public_view_before contains hidden-state fields: {sorted(extra_private)}")
    _require_decision_public_view_board_and_rack(view)
    return dict(view)


def sanitize_opponent_reply(event: Mapping[str, Any]) -> dict[str, Any]:
    for name in PRIVATE_RACK_FIELDS:
        if name in event:
            raise ValueError(f"opponent reply event leaks private field {name!r}")
    row = {key: event[key] for key in OPPONENT_REPLY_PUBLIC_FIELDS if key in event}
    for name in ("turn_index", "player"):
        if name in row:
            row[name] = int(row[name])
    return row


def validate_panel(
    panel: Mapping[str, Any],
    *,
    experiment_id: str,
    base_seed: int,
    games: int,
) -> list[str]:
    errors: list[str] = []
    if panel.get("experiment_id") not in (experiment_id, None):
        errors.append(f"panel experiment_id {panel.get('experiment_id')!r} != {experiment_id!r}")

    scheduled = panel.get("scheduled_games")
    if scheduled != games:
        errors.append(f"scheduled_games={scheduled!r} expected {games}")

    if panel.get("games") not in (games, None):
        errors.append(f"games={panel.get('games')!r} expected {games}")

    truncated_games = panel.get("truncated_games", 0)
    if truncated_games not in (0, None):
        errors.append(f"truncated_games={truncated_games!r} expected 0")

    games_detail = panel.get("games_detail")
    if not isinstance(games_detail, list):
        errors.append("games_detail missing or not a list")
        return errors

    if len(games_detail) != games:
        errors.append(f"games_detail length {len(games_detail)} != {games}")

    indices_seen: set[int] = set()
    for row in games_detail:
        if not isinstance(row, dict):
            errors.append("games_detail row is not an object")
            continue
        if "index" not in row:
            errors.append("games_detail row missing index")
            continue
        try:
            index = int(row["index"])
        except (TypeError, ValueError):
            errors.append(f"games_detail invalid index {row.get('index')!r}")
            continue
        indices_seen.add(index)
        if "seed" not in row:
            errors.append(f"game_index {index}: missing seed")
            continue
        try:
            seed = int(row["seed"])
        except (TypeError, ValueError):
            errors.append(f"game_index {index}: invalid seed")
            continue
        expected = expected_game_seed(base_seed, index)
        if seed != expected:
            errors.append(
                f"game_index {index}: seed {seed} != seat-swap expected {expected}"
            )
        truncated = row.get("truncated")
        if truncated is True:
            errors.append(f"game_index {index}: truncated=True")
        elif truncated not in (False, None):
            errors.append(f"game_index {index}: truncated field invalid {truncated!r}")
        end_reason = row.get("end_reason")
        if not isinstance(end_reason, str) or not end_reason.strip():
            errors.append(f"game_index {index}: missing end_reason")

    missing_indices = sorted(set(range(games)) - indices_seen)
    if missing_indices:
        errors.append(f"missing games_detail indices: {missing_indices}")

    for flag, expected in REQUIRED_TURN_TELEMETRY_FLAGS.items():
        if panel.get(flag) is not expected:
            errors.append(f"{flag}={panel.get(flag)!r} expected {expected}")

    m996_prov = panel.get("m996_provenance")
    if not isinstance(m996_prov, dict):
        errors.append("m996_provenance missing or not an object")
    else:
        for flag, expected in REQUIRED_M996_CAPTURE_FLAGS.items():
            if m996_prov.get(flag) is not expected:
                errors.append(f"m996_provenance.{flag}={m996_prov.get(flag)!r} expected {expected}")

    if panel.get("search_decision_diagnostics") is not False:
        errors.append(
            f"search_decision_diagnostics={panel.get('search_decision_diagnostics')!r} expected False"
        )

    return errors


def _resolved_paths_match(left: Path, right: Path) -> bool:
    try:
        return left.resolve() == right.resolve()
    except OSError:
        return left.name == right.name


def _require_turn_telemetry_path_alignment(
    panel: Mapping[str, Any],
    turns_path: Path,
) -> None:
    panel_registered = panel.get("turn_telemetry_jsonl")
    if not isinstance(panel_registered, str) or not panel_registered.strip():
        raise ValueError("panel turn_telemetry_jsonl missing or empty")
    panel_path = Path(panel_registered)

    m996_prov = panel.get("m996_provenance")
    if not isinstance(m996_prov, dict):
        raise ValueError("m996_provenance missing or not an object")
    provenance_registered = m996_prov.get("turn_telemetry_jsonl")
    if not isinstance(provenance_registered, str) or not provenance_registered.strip():
        raise ValueError("m996_provenance.turn_telemetry_jsonl missing or empty")
    provenance_path = Path(provenance_registered)

    if not _resolved_paths_match(provenance_path, panel_path):
        raise ValueError(
            "m996_provenance.turn_telemetry_jsonl "
            f"{provenance_path} does not match panel turn_telemetry_jsonl {panel_path}"
        )
    if not _resolved_paths_match(panel_path, turns_path):
        raise ValueError(
            f"--turns path {turns_path} does not match panel turn_telemetry_jsonl {panel_path}"
        )


def load_turn_jsonl(
    path: Path,
    *,
    base_seed: int,
    games: int,
) -> tuple[list[dict[str, Any]], list[str]]:
    if not path.is_file():
        return [], [f"turn telemetry file not found: {path}"]

    errors: list[str] = []
    events: list[dict[str, Any]] = []
    identities: set[tuple[int, int, int]] = set()

    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            errors.append(f"line {line_no}: invalid JSON")
            continue
        if not isinstance(row, dict):
            errors.append(f"line {line_no}: row is not an object")
            continue

        try:
            seed = _require_int(row["seed"], field="seed")
            game_index = _require_int(row["game_index"], field="game_index")
            turn_index = _require_int(row["turn_index"], field="turn_index")
        except (KeyError, ValueError) as exc:
            errors.append(f"line {line_no}: {exc}")
            continue

        identity = (seed, game_index, turn_index)
        if identity in identities:
            errors.append(f"duplicate turn identity seed={seed} game_index={game_index} turn_index={turn_index}")
        identities.add(identity)

        for field in REQUIRED_EVENT_FIELDS:
            if field not in row:
                errors.append(f"line {line_no}: missing {field}")
                break
        else:
            if _finite_number(row["spread_search_before"]) is None:
                errors.append(f"line {line_no}: non-finite spread_search_before")
            if _finite_number(row["spread_search_after"]) is None:
                errors.append(f"line {line_no}: non-finite spread_search_after")

        events.append(row)

    if errors:
        return events, errors

    by_game: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in events:
        by_game[int(row["game_index"])].append(row)

    if sorted(by_game) != list(range(games)):
        errors.append(
            f"turn telemetry game_index coverage expected 0..{games - 1}, got {sorted(by_game)}"
        )

    for game_index in range(games):
        rows = sorted(by_game.get(game_index, []), key=lambda r: int(r["turn_index"]))
        if not rows:
            errors.append(f"game_index {game_index}: no turn events")
            continue
        seeds = {int(r["seed"]) for r in rows}
        if len(seeds) != 1:
            errors.append(f"game_index {game_index}: mixed seeds {sorted(seeds)}")
            continue
        seed = seeds.pop()
        expected = expected_game_seed(base_seed, game_index)
        if seed != expected:
            errors.append(
                f"game_index {game_index}: telemetry seed {seed} != expected {expected}"
            )
        last = rows[-1]
        if last.get("game_over") is not True:
            errors.append(f"game_index {game_index}: last event not terminal (game_over)")
        if not isinstance(last.get("end_reason"), str):
            errors.append(f"game_index {game_index}: last event missing end_reason")

    return events, errors


def is_search_root_turn(row: Mapping[str, Any]) -> bool:
    if row.get("agent_id") != "search":
        return False
    if "public_view_before" not in row or "move_before" not in row:
        return False
    if _finite_number(row.get("spread_search_before")) is None:
        return False
    return True


def opponent_events_between(
    all_rows: Sequence[Mapping[str, Any]],
    *,
    root_turn_index: int,
    next_root_turn_index: int,
) -> list[dict[str, Any]]:
    replies: list[dict[str, Any]] = []
    for row in all_rows:
        turn_index = int(row["turn_index"])
        if root_turn_index < turn_index < next_root_turn_index:
            if row.get("agent_id") == "search":
                raise ValueError(
                    f"unexpected search turn {turn_index} between roots "
                    f"{root_turn_index} and {next_root_turn_index}"
                )
            replies.append(sanitize_opponent_reply(row))
    replies.sort(key=lambda r: int(r["turn_index"]))
    return replies


def build_intervals_for_game(
    rows: Sequence[Mapping[str, Any]],
    *,
    experiment_id: str,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    ordered = sorted(rows, key=lambda r: int(r["turn_index"]))
    search_roots = [row for row in ordered if is_search_root_turn(row)]
    counts = {
        "search_turn_rows": sum(1 for row in ordered if row.get("agent_id") == "search"),
        "eligible_search_roots": len(search_roots),
        "paired_intervals": 0,
        "skipped_missing_public_root": sum(
            1
            for row in ordered
            if row.get("agent_id") == "search" and not is_search_root_turn(row)
        ),
    }
    intervals: list[dict[str, Any]] = []
    for root, nxt in zip(search_roots, search_roots[1:]):
        before = _finite_number(root["spread_search_before"])
        after = _finite_number(nxt["spread_search_before"])
        assert before is not None and after is not None
        delta = after - before
        seed = int(root["seed"])
        game_index = int(root["game_index"])
        root_turn = int(root["turn_index"])
        next_turn = int(nxt["turn_index"])
        public_view = sanitize_public_view(root["public_view_before"])
        move_before = root["move_before"]
        if not isinstance(move_before, dict):
            raise ValueError(f"search turn {root_turn}: move_before must be object")
        replies = opponent_events_between(
            ordered,
            root_turn_index=root_turn,
            next_root_turn_index=next_turn,
        )
        intervals.append(
            {
                "provenance": {
                    "experiment_id": experiment_id,
                    "seed": seed,
                    "game_index": game_index,
                    "turn_index_root": root_turn,
                    "turn_index_next_search": next_turn,
                },
                "decision_elapsed_ms": root.get("decision_elapsed_ms"),
                "spread_search_before_root": before,
                "spread_search_before_next_search": after,
                "two_ply_spread_delta": delta,
                "selected_move": move_before,
                "public_view_before": public_view,
                "opponent_reply_between": replies,
                "move_notation": root.get("move_notation"),
            }
        )
        counts["paired_intervals"] += 1
    return intervals, counts


def analyze_turn_telemetry(
    events: Sequence[Mapping[str, Any]],
    *,
    experiment_id: str,
    top_k: int,
) -> dict[str, Any]:
    by_game: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)
    for row in events:
        by_game[(int(row["seed"]), int(row["game_index"]))].append(dict(row))

    all_intervals: list[dict[str, Any]] = []
    aggregate = {
        "games_with_intervals": 0,
        "total_eligible_search_roots": 0,
        "total_paired_intervals": 0,
        "total_skipped_search_rows_missing_public_root": 0,
    }

    for (_seed, _game_index), rows in sorted(by_game.items()):
        intervals, counts = build_intervals_for_game(rows, experiment_id=experiment_id)
        if intervals:
            aggregate["games_with_intervals"] += 1
        aggregate["total_eligible_search_roots"] += counts["eligible_search_roots"]
        aggregate["total_paired_intervals"] += counts["paired_intervals"]
        aggregate["total_skipped_search_rows_missing_public_root"] += counts[
            "skipped_missing_public_root"
        ]
        all_intervals.extend(intervals)

    ranked = sorted(all_intervals, key=lambda row: (row["two_ply_spread_delta"], row["provenance"]["turn_index_root"]))
    worst = [row for row in ranked if row["two_ply_spread_delta"] < 0][:top_k]

    return {
        "experiment_id": experiment_id,
        "status": STATUS,
        "spread_definition": SPREAD_DEFINITION,
        "attribution_limitation": ATTRIBUTION_LIMITATION,
        "ranking_metric": "two_ply_spread_delta = spread_search_before(next_search_turn) - spread_search_before(root_search_turn)",
        "aggregates": {
            **aggregate,
            "negative_intervals_total": sum(1 for row in all_intervals if row["two_ply_spread_delta"] < 0),
            "intervals_computed": len(all_intervals),
            "top_k": top_k,
        },
        "limitations": {
            "confirmatory_inference": "prohibited",
            "counterfactual_regret": "not_computed",
            "opponent_hidden_rack": "never_emitted",
        },
        "top_negative_two_ply_intervals": worst,
    }


def run_analysis(
    panel: Mapping[str, Any],
    turns_path: Path,
    *,
    experiment_id: str,
    base_seed: int,
    games: int,
    top_k: int,
) -> dict[str, Any]:
    panel_errors = validate_panel(
        panel, experiment_id=experiment_id, base_seed=base_seed, games=games
    )
    if panel_errors:
        raise ValueError("; ".join(panel_errors))

    _require_turn_telemetry_path_alignment(panel, turns_path)

    events, turn_errors = load_turn_jsonl(turns_path, base_seed=base_seed, games=games)
    if turn_errors:
        raise ValueError("; ".join(turn_errors))
    if not events:
        raise ValueError("turn telemetry contained no events")

    return analyze_turn_telemetry(events, experiment_id=experiment_id, top_k=top_k)


def build_synthetic_fixtures(
    *,
    turns_jsonl: str | Path | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Synthetic panel + telemetry (no lexicon words beyond single-letter tokens)."""
    base_seed = 500_000
    turn_path = Path(turns_jsonl) if turns_jsonl is not None else Path("synthetic/turns.jsonl")
    turn_path_str = str(turn_path)
    public_view = {
        "board": [[None for _ in range(15)] for _ in range(15)],
        "rack": ["A", "B", "C", "D"],
        "unseen": {},
        "opponent_rack_size": 7,
        "bag_count": 86,
        "scores": [0, 0],
        "player": 0,
        "endgame_mode": "none",
        "consecutive_zeros": 0,
    }
    move = {
        "kind": "play",
        "placements": [{"row": 7, "col": 7, "letter": "A", "is_blank": False}],
        "exchange": [],
        "score": 2,
        "words": ["A"],
    }

    def turn(
        *,
        game_index: int,
        turn_index: int,
        player: int,
        agent_id: str,
        spread_before: float,
        spread_after: float,
        with_root: bool = False,
        game_over: bool = False,
    ) -> dict[str, Any]:
        row: dict[str, Any] = {
            "schema_version": 1,
            "experiment_id": "M-996-SYNTH",
            "seed": expected_game_seed(base_seed, game_index),
            "game_index": game_index,
            "turn_index": turn_index,
            "player": player,
            "agent_id": agent_id,
            "move_kind": "play",
            "move_notation": f"t{turn_index}",
            "move_words": ["A"],
            "move_score": 2,
            "spread_search_before": spread_before,
            "spread_search_after": spread_after,
            "scores_before": [0, 0],
            "scores_after": [2, 0],
            "game_over": game_over,
            "end_reason": "playout" if game_over else None,
        }
        if with_root:
            row["public_view_before"] = json.loads(json.dumps(public_view))
            row["move_before"] = json.loads(json.dumps(move))
            row["decision_elapsed_ms"] = 12.5
        return row

    events = [
        turn(game_index=0, turn_index=0, player=0, agent_id="search", spread_before=0, spread_after=-3, with_root=True),
        turn(game_index=0, turn_index=1, player=1, agent_id="macondo", spread_before=-3, spread_after=-18),
        turn(game_index=0, turn_index=2, player=0, agent_id="search", spread_before=-18, spread_after=-16, with_root=True),
        turn(game_index=0, turn_index=3, player=1, agent_id="macondo", spread_before=-16, spread_after=-16),
        turn(game_index=0, turn_index=4, player=0, agent_id="search", spread_before=-16, spread_after=-16, with_root=True, game_over=True),
        turn(game_index=1, turn_index=0, player=1, agent_id="macondo", spread_before=1, spread_after=1),
        turn(game_index=1, turn_index=1, player=0, agent_id="search", spread_before=1, spread_after=0, with_root=True, game_over=True),
    ]

    panel = {
        "experiment_id": "M-996-SYNTH",
        "scheduled_games": 2,
        "games": 2,
        "truncated_games": 0,
        "search_decision_diagnostics": False,
        "turn_telemetry_jsonl": turn_path_str,
        "turn_telemetry_includes_search_rack": True,
        "turn_telemetry_includes_search_public_views": True,
        "turn_telemetry_includes_macondo_rack": False,
        "m996_provenance": {
            "include_search_public_views_in_turns": True,
            "include_search_rack_in_turns": True,
            "include_macondo_rack_in_turns": False,
            "turn_telemetry_jsonl": turn_path_str,
        },
        "games_detail": [
            {
                "index": 0,
                "seed": expected_game_seed(base_seed, 0),
                "end_reason": "playout",
                "truncated": False,
            },
            {
                "index": 1,
                "seed": expected_game_seed(base_seed, 1),
                "end_reason": "playout",
                "truncated": False,
            },
        ],
    }
    return panel, events


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True, help="EX043 panel JSON path")
    parser.add_argument("--turns", type=Path, required=True, help="turn telemetry JSONL path")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--base-seed", type=int, required=True)
    parser.add_argument("--games", type=int, required=True)
    parser.add_argument("--top-k", type=int, default=25)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    if args.games < 1:
        print("--games must be positive", file=sys.stderr)
        return 2
    if args.top_k < 1:
        print("--top-k must be positive", file=sys.stderr)
        return 2

    if args.output.exists() and not args.overwrite:
        print(f"refusing to overwrite {args.output}", file=sys.stderr)
        return 2

    if not args.panel.is_file():
        print(f"missing panel: {args.panel}", file=sys.stderr)
        return 2

    try:
        panel = json.loads(args.panel.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"invalid panel JSON: {args.panel}", file=sys.stderr)
        return 2
    if not isinstance(panel, dict):
        print("panel root must be an object", file=sys.stderr)
        return 2

    try:
        report = run_analysis(
            panel,
            args.turns,
            experiment_id=args.experiment_id,
            base_seed=args.base_seed,
            games=args.games,
            top_k=args.top_k,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    report["inputs"] = {
        "panel": str(args.panel),
        "turns": str(args.turns),
        "base_seed": args.base_seed,
        "games": args.games,
    }
    atomic_write_json(args.output, report)
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())