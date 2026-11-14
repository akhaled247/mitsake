"""Audit M608 retry1 integrity and rack provenance without strength metrics."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BENCH = EXP / "bench-external"
FREEZE = EXP / "M-608_retry1_collection_freeze.json"
PANEL = BENCH / "M-608_retry1_macondo_simming_20270433_20games.json"
TURNS = BENCH / "M-608_retry1_macondo_simming_20270433_20games_turns.jsonl"
OUTPUT = EXP / "M-608_retry1_integrity_audit.json"
sys.path.insert(0, str(ROOT / "scripts"))
from m531_macondo_bot_inventory_audit import board_rows, move_from_row  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.tiles import rack_token  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_frozen_inputs(freeze: dict) -> list[dict]:
    checks = []
    for relative, expected in freeze["sha256"].items():
        actual = sha256(REPO / relative)
        checks.append({"path": relative, "expected": expected, "actual": actual, "match": actual == expected})
    return checks


def board_tile_count(game: Game) -> int:
    return sum(ch != "." for row in board_rows(game) for ch in row)


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    frozen_checks = check_frozen_inputs(freeze)
    if not all(row["match"] for row in frozen_checks):
        raise RuntimeError("M608 retry1 frozen source/runtime hash mismatch")
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    rows_by_game: dict[int, list[dict]] = defaultdict(list)
    for line in TURNS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            rows_by_game[int(row["game_index"])].append(row)
    expected_indices = list(range(20))
    if sorted(rows_by_game) != expected_indices:
        raise RuntimeError(f"game-index integrity failure: {sorted(rows_by_game)}")
    expected_seeds = list(range(20270433, 20270453))
    panel_settings = {
        "experiment_id": panel.get("experiment_id"), "seed": panel.get("seed"), "games": panel.get("games"),
        "macondo_bot_code": panel.get("macondo_bot_code"), "opponent_bot": panel.get("opponent_bot"),
        "search_candidate_pool": panel.get("search_candidate_pool"), "search_candidates": panel.get("candidates"),
        "search_trials": panel.get("trials"), "search_rollout_depth": panel.get("search_rollout_depth"),
        "search_rollout_depth_ms_cap": panel.get("search_rollout_depth_ms_cap"),
        "turn_telemetry_includes_search_rack": panel.get("turn_telemetry_includes_search_rack"),
        "turn_telemetry_includes_macondo_rack": panel.get("turn_telemetry_includes_macondo_rack"),
        "truncated_games": panel.get("truncated_games"),
    }
    if (panel_settings["experiment_id"] != "M-608-retry1" or panel_settings["seed"] != 20270433
            or panel_settings["games"] != 20 or panel_settings["macondo_bot_code"] != "SIMMING_BOT"
            or panel_settings["search_candidate_pool"] != "equity_score_union"
            or panel_settings["search_candidates"] != 12 or panel_settings["search_trials"] != 8
            or panel_settings["search_rollout_depth"] != 2
            or panel_settings["search_rollout_depth_ms_cap"] != 1200
            or panel_settings["turn_telemetry_includes_search_rack"] is not True
            or panel_settings["turn_telemetry_includes_macondo_rack"] is not False
            or panel_settings["truncated_games"] != 0):
        raise RuntimeError(f"panel settings/terminal gate failed: {panel_settings}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game_audits = []
    for game_index in expected_indices:
        turns = sorted(rows_by_game[game_index], key=lambda row: int(row["turn_index"]))
        seed = expected_seeds[game_index]
        if any(int(row["seed"]) != seed or int(row["search_seat"]) != int(turns[0]["search_seat"])
               for row in turns):
            raise RuntimeError(f"seed/seat mismatch for game {game_index}")
        game = Game.new(lexicon, seed=seed)
        for row in turns:
            if (int(row["player"]) != game.turn or board_rows(game) != row["board_before"]
                    or game.scores != row["scores_before"] or len(game.bag) != int(row["bag_count_before"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_before"]):
                raise RuntimeError(f"pre-state replay mismatch game={game_index} turn={row['turn_index']}")
            if int(row["player"]) == int(row["search_seat"]):
                if row.get("acting_rack_before") != rack_token(game.racks[game.turn]):
                    raise RuntimeError(f"acting rack mismatch game={game_index} turn={row['turn_index']}")
            game.apply(move_from_row(row))
            total = len(game.bag) + sum(map(len, game.racks)) + board_tile_count(game)
            if (board_rows(game) != row["board_after"] or game.scores != row["scores_after"]
                    or len(game.bag) != int(row["bag_count_after"])
                    or [len(rack) for rack in game.racks] != row["rack_sizes_after"] or total != 100):
                raise RuntimeError(f"post-state replay/tile invariant failed game={game_index} turn={row['turn_index']}")
        if not game.over or not turns[-1]["game_over"]:
            raise RuntimeError(f"nonterminal game {game_index}")
        game_audits.append({"game_index": game_index, "seed": seed, "turns": len(turns), "terminal": True,
                            "all_turns_replayed": True, "acting_search_rack_verified": True,
                            "all_states_conserve_100_tiles": True})
    audit = {
        "experiment_id": "M-608", "attempt": "retry1", "status": "PASS_INTEGRITY",
        "metrics_computed": False, "frozen_input_checks": frozen_checks,
        "frozen_inputs_all_match": all(row["match"] for row in frozen_checks),
        "panel_sha256": sha256(PANEL), "turns_sha256": sha256(TURNS),
        "panel_settings_integrity_only": panel_settings,
        "games": 20, "turn_rows": sum(len(rows_by_game[index]) for index in expected_indices),
        "eligible_game_screen_not_yet_applied": True, "rack_telemetry_provenance": "SearchAgent acting rack only",
        "per_game": game_audits,
    }
    OUTPUT.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": audit["status"], "games": audit["games"], "turn_rows": audit["turn_rows"],
                      "frozen_inputs_all_match": audit["frozen_inputs_all_match"], "metrics_computed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
