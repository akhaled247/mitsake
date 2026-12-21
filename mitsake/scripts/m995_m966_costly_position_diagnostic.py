"""Post-hoc M-966 costly-position diagnostic (local coordinator only).

Descriptive hypothesis generation: ranks worst game losses and largest per-turn
Mitsake-minus-Macondo margin swings when the panel schema exposes turn or GCG
transcript fields. Does not perform confirmatory inference (no p-values).

M-966 prereg omitted ``--turn-jsonl-out``; expect game-level ``spread_search`` only
unless optional artifacts are supplied at run time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Iterable, Mapping, NamedTuple, Sequence

ROOT = Path(r"C:\GitHub\scrabble")
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DEFAULT_RESULTS = EXP / "M-966_results.json"
DEFAULT_OUTPUT = EXP / "M-995_m966_costly_position_diagnostic.json"

EXPECTED_RESULTS_SHA256 = (
    "5678cda1b32ef72394a71ab7165d95404c2a2b0e588cd50a25a59fe638ccee85"
)
EXPERIMENT_ID = "M-966"
BASE_SEED = 20299575
N_GAMES = 200

STATUS = "post_hoc_hypothesis_generation_only"

# Keys that may carry per-turn or transcript payloads inside ``games_detail[]``.
_EMBEDDED_TURN_LIST_KEYS = (
    "turns",
    "turn_log",
    "turn_events",
    "turn_telemetry",
    "timeline",
    "per_turn",
)
_EMBEDDED_SPREAD_SERIES_KEYS = (
    "spread_search_by_turn",
    "spread_search_by_decision",
    "spread_by_turn",
    "margin_by_turn",
    "scores_by_turn",
)
_GAME_GCG_KEYS = (
    "gcg_path",
    "gcg",
    "game_gcg_path",
    "transcript_gcg",
    "gcg_file",
    "gcg_text",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def infer_search_seat(game: Mapping[str, Any]) -> int | None:
    if "search_seat" in game:
        try:
            seat = int(game["search_seat"])
        except (TypeError, ValueError):
            return None
        return seat if seat in (0, 1) else None
    index = game.get("index")
    if isinstance(index, int):
        return index % 2
    return None


def game_provenance(game: Mapping[str, Any]) -> dict[str, Any]:
    seat = infer_search_seat(game)
    spread = game.get("spread_search")
    out: dict[str, Any] = {
        "index": game.get("index"),
        "seed": game.get("seed"),
        "pairing_key": game.get("pairing_key"),
        "search_seat": seat,
        "agent_a_starts": game.get("agent_a_starts"),
        "final_spread_search": spread,
        "scores": game.get("scores"),
        "score_a": game.get("score_a"),
        "score_b": game.get("score_b"),
        "end_reason": game.get("end_reason"),
        "external_source": game.get("external_source"),
    }
    if seat is not None:
        out["mitsake_seat_label"] = f"player_{seat}"
        out["opponent_seat_label"] = f"player_{1 - seat}"
    return out


def _finite_number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def _spread_from_scores(
    scores: object, *, search_seat: int
) -> int | None:
    if not isinstance(scores, (list, tuple)) or len(scores) < 2:
        return None
    try:
        a = int(scores[search_seat])
        b = int(scores[1 - search_seat])
    except (TypeError, ValueError):
        return None
    return a - b


def _board_snapshot_valid(board: object) -> bool:
    if not isinstance(board, list) or len(board) != 15:
        return False
    for row in board:
        if not isinstance(row, str) or len(row) != 15:
            return False
    return True


def _rack_snapshot_valid(rack: object) -> bool:
    return isinstance(rack, str) and 0 <= len(rack) <= 7 and rack.isalpha()


def position_snapshot_from_turn(
    turn: Mapping[str, Any], *, search_seat: int
) -> dict[str, Any]:
    """Board and racks at side-to-move for this turn row (when schema provides them)."""
    snap: dict[str, Any] = {
        "turn_index": turn.get("turn_index"),
        "player": turn.get("player"),
        "limitations": [],
    }
    board = turn.get("board_before")
    if _board_snapshot_valid(board):
        snap["board"] = board
    else:
        snap["board"] = None
        snap["limitations"].append("board_before missing or not 15x15 row strings")

    player = turn.get("player")
    acting_rack = turn.get("acting_rack_before")
    if player == search_seat and _rack_snapshot_valid(acting_rack):
        snap["side_to_move_rack"] = acting_rack
        snap["opponent_rack"] = None
        snap["limitations"].append("opponent rack not recorded for search seat moves in this schema")
    elif player != search_seat and _rack_snapshot_valid(acting_rack):
        snap["side_to_move_rack"] = acting_rack
        snap["opponent_rack"] = None
        snap["limitations"].append("turn is opponent move; Mitsake rack not on this row")
    else:
        snap["side_to_move_rack"] = None
        snap["opponent_rack"] = None
        if acting_rack is None:
            snap["limitations"].append("acting_rack_before absent (panel did not request rack capture)")
        else:
            snap["limitations"].append("acting_rack_before present but failed rack format check")

    return snap


class MarginSwing(NamedTuple):
    turn_index: int
    swing: int
    spread_before: int
    spread_after: int
    player: int | None
    source: str

    def as_dict(self, *, snapshot: dict[str, Any] | None = None) -> dict[str, Any]:
        row: dict[str, Any] = {
            "turn_index": self.turn_index,
            "margin_swing_search_minus_macondo": self.swing,
            "spread_search_before": self.spread_before,
            "spread_search_after": self.spread_after,
            "player": self.player,
            "transcript_source": self.source,
        }
        if snapshot is not None:
            row["position"] = snapshot
        return row


def margin_swings_from_turn_rows(
    turns: Sequence[Mapping[str, Any]], *, search_seat: int
) -> list[MarginSwing]:
    swings: list[MarginSwing] = []
    for turn in turns:
        turn_index = turn.get("turn_index")
        if not isinstance(turn_index, int):
            continue
        before = turn.get("spread_search_before")
        after = turn.get("spread_search_after")
        if isinstance(before, int) and isinstance(after, int):
            swing = after - before
        else:
            spread_b = _spread_from_scores(turn.get("scores_before"), search_seat=search_seat)
            spread_a = _spread_from_scores(turn.get("scores_after"), search_seat=search_seat)
            if spread_b is None or spread_a is None:
                continue
            before, after, swing = spread_b, spread_a, spread_a - spread_b
        player = turn.get("player")
        player_int = int(player) if isinstance(player, int) else None
        swings.append(
            MarginSwing(
                turn_index=turn_index,
                swing=swing,
                spread_before=int(before),
                spread_after=int(after),
                player=player_int,
                source="turn_row",
            )
        )
    return swings


def margin_swings_from_spread_series(
    series: object, *, search_seat: int, source_key: str
) -> list[MarginSwing]:
    if not isinstance(series, list) or len(series) < 2:
        return []
    spreads: list[int] = []
    for item in series:
        if isinstance(item, int):
            spreads.append(item)
            continue
        if isinstance(item, dict):
            for key in ("spread_search", "spread", "margin"):
                if key in item and isinstance(item[key], int):
                    spreads.append(int(item[key]))
                    break
            else:
                sc = item.get("scores")
                computed = _spread_from_scores(sc, search_seat=search_seat)
                if computed is not None:
                    spreads.append(computed)
    swings: list[MarginSwing] = []
    for idx in range(1, len(spreads)):
        before, after = spreads[idx - 1], spreads[idx]
        swings.append(
            MarginSwing(
                turn_index=idx,
                swing=after - before,
                spread_before=before,
                spread_after=after,
                player=None,
                source=f"embedded_series:{source_key}",
            )
        )
    return swings


def _parse_gcg_move_line(line: str) -> tuple[str, int] | None:
    """Return (nick_lower, cumulative_score) from a GCG move line."""
    stripped = line.strip()
    if not stripped.startswith(">"):
        return None
    body = stripped[1:].strip()
    colon = body.find(":")
    if colon < 0:
        return None
    nick = body[:colon].strip().lower()
    tokens = body[colon + 1 :].strip().split()
    if len(tokens) < 2:
        return None
    try:
        cumulative = int(tokens[-1])
    except ValueError:
        return None
    return nick, cumulative


def _parse_gcg_players(lines: Iterable[str]) -> dict[str, int]:
    """Map lower-case GCG nick -> 0-based player index from #playerN lines."""
    import re

    mapping: dict[str, int] = {}
    for line in lines:
        if not line.startswith("#player"):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            player_no = int(parts[0].replace("#player", ""))
        except ValueError:
            continue
        nick = parts[1].lower()
        mapping[nick] = player_no - 1
    return mapping


def margin_swings_from_gcg_text(
    text: str, *, search_seat: int
) -> tuple[list[MarginSwing], list[str]]:
    """Parse Macondo-style GCG move lines for cumulative-score margin swings."""
    lines = text.splitlines()
    nick_to_player = _parse_gcg_players(lines)
    if not nick_to_player:
        return [], ["gcg: no #playerN nick lines; cannot map search seat to GCG nicks"]

    search_nicks = {
        nick for nick, seat in nick_to_player.items() if seat == search_seat
    }
    if not search_nicks:
        return [], [
            f"gcg: no nick mapped to search_seat={search_seat}; seats={nick_to_player}"
        ]

    scores = [0, 0]
    spreads_before: list[int] = []
    spreads_after: list[int] = []
    turn_indices: list[int] = []
    players: list[int | None] = []
    limitations: list[str] = ["gcg: board and opponent rack are not reconstructed without engine replay"]

    turn_index = 0
    for raw in lines:
        parsed = _parse_gcg_move_line(raw)
        if parsed is None:
            continue
        nick, cumulative = parsed
        if nick not in nick_to_player:
            limitations.append(f"gcg: unknown nick {nick!r} on move line")
            continue
        player = nick_to_player[nick]
        opp = 1 - player
        spreads_before.append(scores[search_seat] - scores[opp])
        scores[player] = cumulative
        spreads_after.append(scores[search_seat] - scores[opp])
        turn_indices.append(turn_index)
        players.append(player)
        turn_index += 1

    swings = [
        MarginSwing(
            turn_index=turn_indices[i],
            swing=spreads_after[i] - spreads_before[i],
            spread_before=spreads_before[i],
            spread_after=spreads_after[i],
            player=players[i],
            source="gcg_cumulative",
        )
        for i in range(len(turn_indices))
    ]
    return swings, limitations


def load_turn_jsonl_events(
    path: Path, *, seed: int, game_index: int
) -> tuple[list[dict[str, Any]], list[str]]:
    notes: list[str] = []
    if not path.is_file():
        return [], [f"turn jsonl not found: {path}"]
    events: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            notes.append(f"turn jsonl line {line_no}: invalid JSON")
            continue
        if not isinstance(row, dict):
            continue
        if int(row.get("seed", -1)) != seed:
            continue
        if int(row.get("game_index", row.get("index", -1))) != game_index:
            continue
        events.append(row)
    events.sort(key=lambda r: int(r.get("turn_index", 0)))
    if not events:
        notes.append(f"turn jsonl {path}: no rows for seed={seed} game_index={game_index}")
    return events, notes


def discover_transcript_for_game(
    game: Mapping[str, Any],
    panel: Mapping[str, Any],
    *,
    repo_root: Path,
    gcg_root: Path | None,
) -> tuple[list[Mapping[str, Any]], str | None, list[str]]:
    """Return (turn_rows, gcg_text_or_none, discovery_notes)."""
    notes: list[str] = []
    turn_rows: list[Mapping[str, Any]] = []

    for key in _EMBEDDED_TURN_LIST_KEYS:
        payload = game.get(key)
        if isinstance(payload, list) and payload:
            if all(isinstance(x, dict) for x in payload):
                turn_rows = list(payload)
                notes.append(f"embedded turn list key games_detail[].{key}")
                break

    panel_jsonl = panel.get("turn_telemetry_jsonl")
    if not turn_rows and isinstance(panel_jsonl, str) and panel_jsonl.strip():
        path = Path(panel_jsonl)
        if not path.is_absolute():
            path = repo_root / panel_jsonl
        seed = int(game["seed"])
        index = int(game["index"])
        loaded, load_notes = load_turn_jsonl_events(path, seed=seed, game_index=index)
        notes.extend(load_notes)
        turn_rows = loaded

    gcg_text: str | None = None
    for key in _GAME_GCG_KEYS:
        value = game.get(key)
        if isinstance(value, str) and value.strip():
            if key == "gcg_text":
                gcg_text = value
                notes.append("games_detail[].gcg_text inline")
            else:
                path = Path(value)
                if not path.is_absolute():
                    path = repo_root / value
                if path.is_file():
                    gcg_text = path.read_text(encoding="utf-8")
                    notes.append(f"games_detail[].{key} -> {path}")
                    break
                notes.append(f"games_detail[].{key} path missing: {path}")

    if gcg_text is None and gcg_root is not None:
        seed = game.get("seed")
        index = game.get("index")
        for pattern in (
            f"M-966_{seed}_{index}.gcg",
            f"{seed}_{index}.gcg",
            f"{seed}.gcg",
        ):
            candidate = gcg_root / pattern
            if candidate.is_file():
                gcg_text = candidate.read_text(encoding="utf-8")
                notes.append(f"gcg_root file {candidate}")
                break

    return turn_rows, gcg_text, notes


def collect_margin_swings_for_game(
    game: Mapping[str, Any],
    panel: Mapping[str, Any],
    *,
    repo_root: Path,
    gcg_root: Path | None,
) -> tuple[list[MarginSwing], list[str]]:
    search_seat = infer_search_seat(game)
    if search_seat is None:
        return [], ["cannot infer search_seat"]

    turn_rows, gcg_text, notes = discover_transcript_for_game(
        game, panel, repo_root=repo_root, gcg_root=gcg_root
    )
    swings: list[MarginSwing] = []
    if turn_rows:
        swings.extend(margin_swings_from_turn_rows(turn_rows, search_seat=search_seat))
    for key in _EMBEDDED_SPREAD_SERIES_KEYS:
        if key in game:
            swings.extend(
                margin_swings_from_spread_series(
                    game.get(key), search_seat=search_seat, source_key=key
                )
            )
    if gcg_text:
        gcg_swings, gcg_notes = margin_swings_from_gcg_text(gcg_text, search_seat=search_seat)
        swings.extend(gcg_swings)
        notes.extend(gcg_notes)

    if not swings:
        notes.append(
            "no per-turn margin series in games_detail and no turn_telemetry_jsonl/gcg transcript "
            "(expected for M-966 panel: prereg forbids turn JSONL; game-level spread_search only)"
        )
    return swings, notes


def rank_highest_loss_games(
    games: Sequence[Mapping[str, Any]], *, top_n: int
) -> list[dict[str, Any]]:
    ranked = sorted(
        games,
        key=lambda g: (
            _finite_number(g.get("spread_search")) if g.get("spread_search") is not None else math.inf
        ),
    )
    out: list[dict[str, Any]] = []
    for game in ranked[:top_n]:
        spread = game.get("spread_search")
        if not isinstance(spread, (int, float)) or spread >= 0:
            continue
        prov = game_provenance(game)
        out.append(prov)
    return out


def analyze_panel(
    panel: Mapping[str, Any],
    *,
    results_path: Path,
    results_sha256: str,
    repo_root: Path,
    top_games: int,
    top_swings: int,
    gcg_root: Path | None,
) -> dict[str, Any]:
    games = panel.get("games_detail")
    if not isinstance(games, list):
        raise ValueError("panel missing games_detail list")

    schema_notes = [
        "M-966 integrity panel did not register turn_telemetry_jsonl (prereg: no --turn-jsonl-out).",
        "Per-turn board/rack snapshots require turn rows with board_before and rack capture flags.",
        "This artifact is post-hoc hypothesis generation only; not a strength or confirmatory claim.",
    ]

    highest_losses = rank_highest_loss_games(games, top_n=top_games)

    swing_candidates: list[tuple[MarginSwing, Mapping[str, Any], list[Mapping[str, Any]]]] = []
    per_game_transcript_notes: list[dict[str, Any]] = []

    for game in games:
        if not isinstance(game, dict):
            continue
        turn_rows, _, _ = discover_transcript_for_game(
            game, panel, repo_root=repo_root, gcg_root=gcg_root
        )
        swings, notes = collect_margin_swings_for_game(
            game, panel, repo_root=repo_root, gcg_root=gcg_root
        )
        if notes:
            per_game_transcript_notes.append(
                {"index": game.get("index"), "seed": game.get("seed"), "notes": notes}
            )
        for swing in swings:
            swing_candidates.append((swing, game, turn_rows))

    # Largest negative swings hurt Mitsake the most.
    swing_candidates.sort(key=lambda item: item[0].swing)
    costly_positions: list[dict[str, Any]] = []
    for swing, game, turn_rows in swing_candidates[:top_swings]:
        if swing.swing >= 0:
            continue
        prov = game_provenance(game)
        search_seat = infer_search_seat(game)
        snapshot = None
        if search_seat is not None:
            turn_by_index = {
                int(t["turn_index"]): t
                for t in turn_rows
                if isinstance(t.get("turn_index"), int)
            }
            turn_row = turn_by_index.get(swing.turn_index)
            if turn_row is not None:
                snapshot = position_snapshot_from_turn(turn_row, search_seat=search_seat)
            elif swing.source == "gcg_cumulative":
                snapshot = {
                    "turn_index": swing.turn_index,
                    "board": None,
                    "side_to_move_rack": None,
                    "opponent_rack": None,
                    "limitations": [
                        "gcg cumulative scores only; board/racks require engine replay or turn JSONL"
                    ],
                }
        costly_positions.append(
            {
                **prov,
                **swing.as_dict(snapshot=snapshot),
            }
        )

    return {
        "experiment_id": EXPERIMENT_ID,
        "status": STATUS,
        "results_path": str(results_path),
        "results_sha256": results_sha256,
        "expected_results_sha256": EXPECTED_RESULTS_SHA256,
        "sha256_verified": results_sha256 == EXPECTED_RESULTS_SHA256,
        "spread_definition": "spread_search = Mitsake minus Macondo",
        "base_seed": BASE_SEED,
        "scheduled_games": len(games),
        "schema_notes": schema_notes,
        "highest_loss_games": highest_losses,
        "largest_negative_margin_swings": costly_positions,
        "transcript_discovery_notes_sample": per_game_transcript_notes[:20],
        "limitations": {
            "confirmatory_inference": "prohibited",
            "p_values": "not_computed",
            "typical_m966_turn_transcript": "absent unless coordinator supplies optional GCG or turn JSONL",
        },
    }


def build_synthetic_panel() -> dict[str, Any]:
    """Minimal panel for self-check: no NWL23 lexicon words in fixtures."""
    turns = [
        {
            "turn_index": 0,
            "player": 0,
            "spread_search_before": 0,
            "spread_search_after": -5,
            "scores_before": [0, 0],
            "scores_after": [10, 15],
            "board_before": ["." * 15 for _ in range(15)],
            "acting_rack_before": "ABCD",
        },
        {
            "turn_index": 1,
            "player": 1,
            "spread_search_before": -5,
            "spread_search_after": -20,
            "scores_before": [10, 15],
            "scores_after": [10, 35],
            "board_before": ["." * 15 for _ in range(15)],
            "acting_rack_before": "XYZ",
        },
        {
            "turn_index": 2,
            "player": 0,
            "spread_search_before": -20,
            "spread_search_after": -18,
            "scores_before": [10, 35],
            "scores_after": [27, 35],
            "board_before": ["." * 15 for _ in range(15)],
            "acting_rack_before": "QQ",
        },
    ]
    gcg = "\n".join(
        [
            "#player1 search Mitsake",
            "#player2 macondo Macondo",
            ">search: ABCD 8G AB +10 10",
            ">macondo: XYZ 9H XY +15 25",
            ">search: QQ 10G Q +17 27",
        ]
    )
    return {
        "experiment_id": "M-995-SYNTH",
        "games_detail": [
            {
                "index": 0,
                "seed": 900001,
                "pairing_key": 900001,
                "agent_a_starts": True,
                "spread_search": -8,
                "score_a": 27,
                "score_b": 35,
                "scores": [27, 35],
                "turn_log": turns,
                "gcg_text": gcg,
                "end_reason": "playout",
            },
            {
                "index": 1,
                "seed": 900001,
                "pairing_key": 900001,
                "agent_a_starts": False,
                "spread_search": -2,
                "score_a": 30,
                "score_b": 32,
                "scores": [32, 30],
                "end_reason": "playout",
            },
        ],
    }


def run_self_check() -> None:
    panel = build_synthetic_panel()
    fake_hash = "0" * 64
    report = analyze_panel(
        panel,
        results_path=Path("synthetic://M-995"),
        results_sha256=fake_hash,
        repo_root=ROOT,
        top_games=5,
        top_swings=5,
        gcg_root=None,
    )
    losses = report["highest_loss_games"]
    assert len(losses) >= 1 and losses[0]["final_spread_search"] == -8
    swings = report["largest_negative_margin_swings"]
    assert swings, "expected swings from synthetic turn_log"
    assert any(s["margin_swing_search_minus_macondo"] == -15 for s in swings)
    pos = swings[0].get("position") or {}
    assert pos.get("board") is not None or pos.get("limitations")
    gcg_only = margin_swings_from_gcg_text(
        panel["games_detail"][0]["gcg_text"], search_seat=0
    )[0]
    assert gcg_only, "gcg parser should yield swings"
    digest = sha256_bytes(json.dumps(report, sort_keys=True).encode("utf-8"))
    if len(digest) != 64:
        raise AssertionError("sha256 length")
    print("M-995 self-check OK")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--top-games", type=int, default=25)
    parser.add_argument("--top-swings", type=int, default=50)
    parser.add_argument("--gcg-root", type=Path, default=None, help="optional local GCG directory")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--self-check", action="store_true", help="run synthetic schema checks and exit")
    args = parser.parse_args(argv)

    if args.self_check:
        run_self_check()
        return 0

    if args.output.exists() and not args.overwrite:
        print(f"refusing to overwrite {args.output}", file=sys.stderr)
        return 2

    results_path = args.results
    if not results_path.is_file():
        print(f"missing results: {results_path}", file=sys.stderr)
        return 2

    results_hash = sha256_path(results_path)
    if results_hash != EXPECTED_RESULTS_SHA256:
        print(
            f"results SHA-256 mismatch: got {results_hash}, expected {EXPECTED_RESULTS_SHA256}",
            file=sys.stderr,
        )
        return 2

    panel = json.loads(results_path.read_text(encoding="utf-8"))
    if panel.get("experiment_id") not in (EXPERIMENT_ID, None):
        print(f"unexpected experiment_id: {panel.get('experiment_id')!r}", file=sys.stderr)
        return 2
    if isinstance(panel.get("games_detail"), list) and len(panel["games_detail"]) != N_GAMES:
        print(
            f"warning: expected {N_GAMES} games, got {len(panel['games_detail'])}",
            file=sys.stderr,
        )

    report = analyze_panel(
        panel,
        results_path=results_path,
        results_sha256=results_hash,
        repo_root=ROOT,
        top_games=args.top_games,
        top_swings=args.top_swings,
        gcg_root=args.gcg_root,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())