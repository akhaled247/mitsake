"""Integrity-only audit for the M1247 public-view generation panel."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

EXPERIMENT_ID = "M1247"
BASE_SEED = 20302611
CLUSTERS = 24
GAMES = 2 * CLUSTERS
DECISION_LIMIT_MS = 2200.0
OPPONENT_VERSION = "macondo-zig-v1.0.8+NWL23"
EXPECTED_WORKERS = 1
EXPECTED_SIU_MODEL: str | None = None


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_no}: expected object")
            rows.append(value)
    return rows


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _replay_game(seed: int, events: list[dict[str, Any]]) -> str | None:
    """Reconstruct seeded hidden state and legally replay every recorded action."""
    import sys

    engine_root = Path(__file__).resolve().parents[1]
    if str(engine_root) not in sys.path:
        sys.path.insert(0, str(engine_root))
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.macondo_move import parse_macondo_play_line

    game = Game.new(get_cached_lexicon(str(default_lexicon_path())), seed=seed)
    if events and events[0].get("search_seat") == 1:
        # The panel preserves each agent's starting rack across its adjacent pair.
        game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game.assert_tile_invariant()
    try:
        for event in events:
            board = ["".join("." if tile is None else tile.token() for tile in row)
                     for row in game.board.grid]
            if (event.get("player") != game.turn or event.get("board_before") != board
                    or event.get("scores_before") != game.scores
                    or event.get("bag_count_before") != len(game.bag)):
                return f"replay pre-state mismatch at turn {event.get('turn_index')}"
            move = parse_macondo_play_line(game.board, event["move_notation"], game.lexicon)
            if move.kind != event.get("move_kind"):
                return f"replay move-kind mismatch at turn {event.get('turn_index')}"
            game.apply(move)
            after = ["".join("." if tile is None else tile.token() for tile in row)
                     for row in game.board.grid]
            if (event.get("board_after") != after or event.get("scores_after") != game.scores
                    or event.get("bag_count_after") != len(game.bag)
                    or event.get("move_score") != game.scores[event["player"]] - event["scores_before"][event["player"]]):
                return f"replay post-state mismatch at turn {event.get('turn_index')}"
            if event.get("game_over") != game.over or event.get("end_reason") != game.end_reason:
                return f"replay terminal-state mismatch at turn {event.get('turn_index')}"
    except Exception as exc:
        return f"replay exception {type(exc).__name__}: {exc}"
    if not game.over:
        return "replay did not reach a terminal game state"
    return None


def audit_records(panel: dict[str, Any], progress: list[dict[str, Any]],
                  turns: list[dict[str, Any]]) -> dict[str, Any]:
    errors: list[str] = []
    seeds = [BASE_SEED + i // 2 for i in range(GAMES)]
    headers = [r for r in progress if r.get("record_type") == "panel_start"]
    schedules = [r for r in progress if r.get("record_type") == "panel_seed_schedule"]
    starts = [r for r in progress if r.get("record_type") == "game_start"]
    completions = [r for r in progress if r.get("record_type") == "game_complete"]
    failures = [r for r in progress if r.get("record_type") == "game_error"]
    if len(headers) != 1 or headers[0].get("experiment_id") != EXPERIMENT_ID:
        errors.append("panel_start missing or mismatched")
    if len(schedules) != 1 or schedules[0].get("game_seeds") != seeds:
        errors.append("seed schedule mismatch")
    if failures:
        errors.append(f"panel errors recorded: {len(failures)}")
    if len(starts) != GAMES or len(completions) != GAMES:
        errors.append(f"expected {GAMES} game starts/completions; got {len(starts)}/{len(completions)}")
    start_indices = {r.get("game_index"): r for r in starts}
    if set(start_indices) != set(range(GAMES)) or any(
        start_indices.get(i, {}).get("seed") != seeds[i] for i in range(GAMES)
    ):
        errors.append("game start indices or seeds mismatch")
    if panel.get("experiment_id") != EXPERIMENT_ID or panel.get("scheduled_games") != GAMES:
        errors.append("panel summary identity/count mismatch")
    if (panel.get("opponent_bot") != "macondo-zig-auto"
            or panel.get("opponent_version") != OPPONENT_VERSION
            or panel.get("macondo_oracle") != "siu"):
        errors.append("opponent identity/pin mismatch")
    if (panel.get("siu_movetime_ms") != 2000
            or panel.get("search_total_decision_deadline_ms") != 2000.0
            or panel.get("search_decision_deadline_reserve_ms") != 20.0
            or panel.get("siu_external_stop_reserve_ms") != 20.0
            or panel.get("siu_external_stop_grace_ms") != 100.0):
        errors.append("decision clock metadata mismatch")
    if (panel.get("search_workers") != EXPECTED_WORKERS
            or panel.get("siu_threads") != EXPECTED_WORKERS):
        errors.append(f"worker count mismatch; expected {EXPECTED_WORKERS}")
    if (EXPECTED_SIU_MODEL is not None
            and panel.get("siu_model") != EXPECTED_SIU_MODEL):
        errors.append(f"SIU model mismatch; expected {EXPECTED_SIU_MODEL}")
    if (panel.get("seat_swap_pairs") is not True
            or panel.get("preserve_agent_racks") is not True
            or panel.get("turn_telemetry_includes_search_rack") is not False
            or panel.get("turn_telemetry_includes_macondo_rack") is not False):
        errors.append("seat/rack privacy metadata mismatch")

    rows: dict[int, dict[str, Any]] = {}
    for record in completions:
        i, row = record.get("game_index"), record.get("row")
        if not isinstance(i, int) or not 0 <= i < GAMES or i in rows or not isinstance(row, dict):
            errors.append("invalid or duplicate game completion")
            continue
        rows[i] = row
        if record.get("seed") != seeds[i] or row.get("seed") != seeds[i]:
            errors.append(f"seed mismatch at game index {i}")
        if row.get("search_seat") != i % 2:
            errors.append(f"seat swap mismatch at game index {i}")
        if row.get("truncated") is not False or row.get("end_reason") == "turn_limit":
            errors.append(f"incomplete game at index {i}")
        for key in ("mitsake_end_to_end_decision_wall_ms_by_decision",
                    "macondo_end_to_end_decision_wall_ms_by_decision"):
            values = row.get(key)
            if not isinstance(values, list) or not values:
                errors.append(f"missing decision clocks at game index {i}")
            elif any(not isinstance(x, (int, float)) or x < 0 or x > DECISION_LIMIT_MS for x in values):
                errors.append(f"decision clock limit/validity failure at game index {i}")

    detail = panel.get("games_detail")
    if not isinstance(detail, list) or len(detail) != GAMES:
        errors.append("panel summary does not contain all game rows")
    elif {(r.get("index"), r.get("seed")) for r in detail} != set(enumerate(seeds)):
        errors.append("panel summary game indices or seeds mismatch")
    turns_by_game: dict[int, list[dict[str, Any]]] = {}
    for event in turns:
        i = event.get("game_index")
        if not isinstance(i, int) or i not in rows:
            errors.append("turn references an unknown game")
            continue
        if event.get("event_type") != "completed_decision" or event.get("seed") != seeds[i]:
            errors.append(f"turn event type or seed mismatch at game index {i}")
            continue
        elapsed = event.get("decision_elapsed_ms")
        if not isinstance(elapsed, (int, float)) or elapsed < 0 or elapsed > DECISION_LIMIT_MS:
            errors.append(f"turn clock limit/validity failure at game index {i}")
        turns_by_game.setdefault(i, []).append(event)

    rack_keys = ("initial_search_rack_fingerprint", "initial_opponent_rack_fingerprint",
                 "initial_remaining_bag_fingerprint")
    pair_fingerprints: dict[int, tuple[str, ...]] = {}
    for i in range(GAMES):
        game_turns = turns_by_game.get(i, [])
        if not game_turns:
            errors.append(f"missing turn stream for game index {i}")
            continue
        for n, event in enumerate(game_turns):
            before, after = event.get("board_before"), event.get("board_after")
            if (not isinstance(before, list) or len(before) != 15
                    or any(not isinstance(line, str) or len(line) != 15 for line in before)
                    or not isinstance(after, list) or len(after) != 15
                    or any(not isinstance(line, str) or len(line) != 15 for line in after)):
                errors.append(f"invalid board snapshot at game {i}, turn {n}")
                continue
            if n and (before != game_turns[n - 1].get("board_after")
                      or event.get("scores_before") != game_turns[n - 1].get("scores_after")):
                errors.append(f"board/score discontinuity at game {i}, turn {n}")
            if event.get("game_over") != (n == len(game_turns) - 1):
                errors.append(f"terminal event mismatch at game {i}")
        fingerprints = tuple(str(game_turns[0].get(k, "")) for k in rack_keys)
        if any(not x for x in fingerprints) or any(
            tuple(str(e.get(k, "")) for k in rack_keys) != fingerprints for e in game_turns
        ):
            errors.append(f"rack/bag fingerprints changed or missing at game {i}")
        if i % 2 == 0:
            pair_fingerprints[i // 2] = fingerprints
        elif pair_fingerprints.get(i // 2) != fingerprints:
            errors.append(f"seat-swapped deal mismatch at cluster {i // 2}")
        row = rows.get(i)
        if row:
            for agent, key in (("search", "mitsake"), ("macondo-zig-auto", "macondo")):
                observed = [e.get("decision_elapsed_ms") for e in game_turns if e.get("agent_id") == agent]
                recorded = row.get(f"{key}_end_to_end_decision_wall_ms_by_decision")
                if not isinstance(recorded, list) or len(observed) != len(recorded) or any(
                    abs(float(a) - float(b)) > 0.5 for a, b in zip(observed, recorded)
                ):
                    errors.append(f"clock telemetry reconciliation failed for game {i}")
        replay_error = _replay_game(seeds[i], game_turns)
        if replay_error:
            errors.append(f"legal replay failed for game {i}: {replay_error}")

    return {
            "experiment": EXPERIMENT_ID,
        "stage": "integrity_failed" if errors else "integrity_pass",
        "games_expected": GAMES,
        "games_completed": len(rows),
        "clusters_expected": CLUSTERS,
        "turn_events": len(turns),
        "decision_limit_ms": DECISION_LIMIT_MS,
        "integrity_errors": errors,
        "outcome_fields_excluded": True,
        "strength_inference_permitted": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--progress", type=Path, required=True)
    parser.add_argument("--turns", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    panel = json.loads(args.panel.read_text(encoding="utf-8-sig"))
    audit = audit_records(panel, _read_jsonl(args.progress), _read_jsonl(args.turns))
    audit["input_sha256"] = {p.name: _sha(p) for p in (args.panel, args.progress, args.turns)}
    with args.out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: v for k, v in audit.items() if k not in ("integrity_errors",)}
                     | {"integrity_error_count": len(audit["integrity_errors"])}, indent=2))
    return 0 if audit["stage"] == "integrity_pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
