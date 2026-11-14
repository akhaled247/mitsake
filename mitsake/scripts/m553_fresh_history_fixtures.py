"""Select five public M547 states and build history-aware GCG fixtures/truth."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_cgp import game_to_cgp
from scripts.m531_macondo_bot_inventory_audit import board_rows, move_from_row
from scripts.m537_history_fixture import rack_text

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = EXP / "M-553_panel.jsonl"
OUTDIR = EXP / "M-553_fixtures_retry1"
GAME_INDICES = tuple(range(10))


def board_new_tiles(row: dict) -> int:
    return sum(1 for a, b in zip(row["board_before"], row["board_after"])
               for x, y in zip(a, b) if x == "." and y != ".")


def gcg_position_and_played(row: dict) -> tuple[str, str]:
    placements = [(r, c) for r, (before, after) in enumerate(zip(row["board_before"], row["board_after"]))
                  for c, (old, new) in enumerate(zip(before, after)) if old == "." and new != "."]
    if not placements:
        raise RuntimeError("play has no newly placed tiles")
    if len(placements) > 1:
        if len({r for r, _ in placements}) == 1:
            vertical = False
        elif len({c for _, c in placements}) == 1:
            vertical = True
        else:
            raise RuntimeError("new tiles do not lie on one row or column")
    else:
        r0, c0 = placements[0]

        def span(dr: int, dc: int) -> int:
            total = 1
            rr, cc = r0 - dr, c0 - dc
            while 0 <= rr < 15 and 0 <= cc < 15 and row["board_after"][rr][cc] != ".":
                total += 1
                rr, cc = rr - dr, cc - dc
            rr, cc = r0 + dr, c0 + dc
            while 0 <= rr < 15 and 0 <= cc < 15 and row["board_after"][rr][cc] != ".":
                total += 1
                rr, cc = rr + dr, cc + dc
            return total

        horizontal_span, vertical_span = span(0, 1), span(1, 0)
        if max(horizontal_span, vertical_span) < 2:
            raise RuntimeError("single-tile event has no contiguous word axis")
        vertical = vertical_span > horizontal_span

    if vertical:
        start = min(r for r, _ in placements), placements[0][1]
        dr, dc = 1, 0
    else:
        start = placements[0][0], min(c for _, c in placements)
        dr, dc = 0, 1
    sr, sc = start
    while sr - dr >= 0 and sc - dc >= 0 and row["board_after"][sr-dr][sc-dc] != ".":
        sr, sc = sr - dr, sc - dc
    token = []
    rr, cc = sr, sc
    placed_set = set(placements)
    while 0 <= rr < 15 and 0 <= cc < 15 and row["board_after"][rr][cc] != ".":
        token.append(row["board_after"][rr][cc] if (rr, cc) in placed_set else ".")
        rr, cc = rr + dr, cc + dc
    if sum(ch != "." for ch in token) != len(placements):
        raise RuntimeError("GCG tile count disagrees with public board delta")
    position = f"{chr(ord('A')+sc)}{sr+1}" if vertical else f"{sr+1}{chr(ord('A')+sc)}"
    return position, "".join(token)


def true_leave(rack: list, move) -> str:
    counts = Counter((tile.letter, tile.is_blank) for tile in rack)
    for placement in move.placements:
        key = (placement.letter, placement.is_blank)
        if counts[key] <= 0:
            raise RuntimeError("previous move placement absent from reconstructed rack")
        counts[key] -= 1
    remaining = []
    for (letter, blank), count in counts.items():
        remaining.extend(["?" if blank else letter] * count)
    return "".join(sorted(remaining))


def build_fixture(seed: int, game_index: int, rows: list[dict], lexicon) -> dict:
    rows = sorted(rows, key=lambda r: int(r["turn_index"]))
    game = Game.new(lexicon, seed=seed)
    seat = int(rows[0]["search_seat"])
    search_plays = 0
    prior_rack = None
    prior_move = None
    prior_row = None
    target_index = None
    for idx, row in enumerate(rows):
        if (row["player"] != game.turn or game.scores != row["scores_before"]
                or board_rows(game) != row["board_before"] or len(game.bag) != int(row["bag_count_before"])):
            raise RuntimeError(f"replay mismatch before game {game_index} turn {row['turn_index']}")
        if (row["player"] != seat and search_plays >= 5 and len(game.bag) >= 25
                and prior_row is not None and prior_row["player"] == seat
                and prior_row["move_kind"] == "play" and 1 <= board_new_tiles(prior_row) <= 6
                and row["move_kind"] == "play"):
            target_index = idx
            break
        move = move_from_row(row)
        if row["player"] == seat and move.kind == "play":
            search_plays += 1
        prior_rack = list(game.racks[int(row["player"])])
        prior_move = move
        prior_row = row
        game.apply(move)
        if (game.scores != row["scores_after"] or len(game.bag) != int(row["bag_count_after"])
                or board_rows(game) != row["board_after"]):
            raise RuntimeError(f"replay mismatch after game {game_index} turn {row['turn_index']}")
    if target_index is None or prior_rack is None or prior_move is None or prior_row is None:
        raise RuntimeError(f"no eligible public position in game {game_index}")
    target = rows[target_index]
    current_player = int(target["player"])
    current_rack = rack_text(game.racks[current_player])
    leave = true_leave(prior_rack, prior_move)
    if len(leave) != 7 - board_new_tiles(prior_row):
        raise RuntimeError("true leave length disagrees with public placed-tile count")

    lines = ["#character-encoding UTF-8", "#player1 macondo Macondo", "#player2 mitsake Mitsake", "#lexicon NWL23"]
    replay = Game.new(lexicon, seed=seed)
    for row in rows[:target_index]:
        move = move_from_row(row)
        source_player = int(row["player"])
        nick = "macondo" if source_player == current_player else "mitsake"
        rack = rack_text(replay.racks[source_player])
        if move.kind == "play":
            position, played = gcg_position_and_played(row)
            cumulative = int(row["scores_after"][source_player])
            lines.append(f">{nick}: {rack} {position} {played} +{int(row['move_score'])} {cumulative}")
        elif move.kind == "pass":
            lines.append(f">{nick}: {rack} - +0 {int(row['scores_after'][source_player])}")
        elif move.kind == "exchange":
            lines.append(f">{nick}: {rack} -{''.join(move.exchange)} +0 {int(row['scores_after'][source_player])}")
        else:
            raise RuntimeError(f"unsupported prior event {move.kind}")
        replay.apply(move)
    if (replay.scores != game.scores or replay.turn != game.turn or board_rows(replay) != board_rows(game)
            or rack_text(replay.racks[current_player]) != current_rack):
        raise RuntimeError("fixture history replay endpoint mismatch")
    lines.append(f"#rack1 {current_rack}")
    gcg = "\n".join(lines) + "\n"
    cgp = game_to_cgp(game, on_turn=current_player, lexicon="NWL23", hide_opponent_rack=True)
    stem = f"seed{seed}_game{game_index}"
    (OUTDIR / f"{stem}.gcg").write_text(gcg, encoding="utf-8")
    (OUTDIR / f"{stem}.cgp").write_text(cgp + "\n", encoding="utf-8")
    meta = {"seed": seed, "game_index": game_index, "turn_index": int(target["turn_index"]),
            "search_plays_before": search_plays, "prior_search_tiles": board_new_tiles(prior_row),
            "bag_count": len(game.bag), "current_player_source_index": current_player,
            "current_rack": current_rack, "true_leave": leave,
            "true_leave_sha256": hashlib.sha256(leave.encode()).hexdigest(),
            "cgp_sha256": hashlib.sha256(cgp.encode()).hexdigest(),
            "gcg_sha256": hashlib.sha256(gcg.encode()).hexdigest()}
    return meta


def main() -> int:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    if any(OUTDIR.iterdir()):
        raise FileExistsError(f"refusing to overwrite fixture directory {OUTDIR}")
    records = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line]
    grouped: dict[tuple[int, int], list[dict]] = {}
    for row in records:
        grouped.setdefault((int(row["seed"]), int(row["game_index"])), []).append(row)
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    fixtures = []
    skipped = []
    for idx in GAME_INDICES:
        key = next(key for key in sorted(grouped) if key[1] == idx)
        try:
            fixtures.append(build_fixture(key[0], idx, grouped[key], lexicon))
        except RuntimeError as exc:
            if str(exc) == f"no eligible public position in game {idx}":
                skipped.append({"game_index": idx, "seed": key[0], "reason": "no state met frozen selector"})
            else:
                raise
    truth = {f"seed{f['seed']}_game{f['game_index']}": f.pop("true_leave") for f in fixtures}
    (OUTDIR / "true_leaves.json").write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / "fixture_manifest.json").write_text(json.dumps(fixtures, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / "selection_report.json").write_text(json.dumps({"fixtures": fixtures, "skipped": skipped}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fixtures": fixtures, "skipped": skipped}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
