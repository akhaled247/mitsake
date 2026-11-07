"""Read completed EX-224 replay parts; no engine execution or strength seeds."""
import argparse
import json
import random
import sys
import time
from pathlib import Path

root = Path(__file__).parent
parser = argparse.ArgumentParser()
parser.add_argument("--require-complete", action="store_true")
parser.add_argument("--validate-games", action="store_true")
parser.add_argument("--counterfactuals", action="store_true")
args = parser.parse_args()
if args.counterfactuals and not args.validate_games:
    parser.error("--counterfactuals requires --validate-games")
if args.validate_games:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mitsake"))
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
    from scrabble_engine.macondo_move import parse_macondo_play_line
    from scrabble_engine.moves import Move, generate_plays, tie_key, notation
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
if args.counterfactuals:
    from scrabble_engine.agents import SearchStats, _depth2_trial_value
    from scrabble_engine.evaluate import leave_value

def raw_trial_counterfactual(before, root_move):
    """Same raw-score policy in a fixed world with zero/one residual bag tile."""
    assert len(before.bag) <= 1
    actor = before.turn
    initial = before.scores[actor] - before.scores[1-actor]
    trial = Game.from_dict(before.to_dict(), lexicon=lexicon)
    trial.apply(root_move)
    after_root = trial.board.copy()
    ended = "root" if trial.over else None
    selected = []
    for stage in ("reply", "counter"):
        if trial.over:
            break
        plays = generate_plays(trial.board, trial.racks[trial.turn], lexicon)
        chosen = max(plays, key=lambda move: (move.score, tie_key(move)), default=Move(kind="pass"))
        selected.append(notation(trial.board, chosen))
        trial.apply(chosen)
        if trial.over:
            ended = stage
    value = trial.scores[actor] - trial.scores[1-actor] - initial
    if not trial.over:
        value += leave_value(["?" if tile.is_blank else tile.letter for tile in trial.racks[actor]], lexicon_name=lexicon.name)
    old, completed = _depth2_trial_value(
        before.public_view(actor), root_move, after_root, list(before.racks[1-actor]),
        random.Random(0), SearchStats(candidates=1, trials=1),
        started=time.perf_counter(), cap_ms=1e9,
    )
    assert completed
    return dict(kind="world_conditioned_same_raw_policy_counterfactual_not_strength",
                bag_before=len(before.bag),
                terminal_stage=ended, legacy_python_value=old, game_rules_value=value,
                legacy_minus_rules=old-value, raw_policy_reply=selected[0] if selected else None,
                raw_policy_counter=selected[1] if len(selected)>1 else None,
                nonterminal_control_agrees=abs(old-value)<.005 if ended is None and not before.bag else None)
games = []
swings = []
counts = {}
errors = []
counterfactuals = []
for court, expected in (("confirm", 20), ("guardrail", 5)):
    panel = json.loads((root / f"bench-external/EX-224_{court}_20263981_20games.json" if court == "confirm" else root / "bench-external/EX-224_guardrail_20264001_5games.json").read_text())
    reference = {int(row["seed"]): row for row in panel["games_detail"]}
    counts[court] = 0
    for path in sorted((root / f"traces/EX-224-{court}-parts").glob("game-*.jsonl")):
        raw = path.read_text()
        if not raw.strip():
            continue
        try:
            rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
        except json.JSONDecodeError as error:
            errors.append(dict(path=str(path), reason=str(error)))
            continue
        if not rows[-1]["game_over"]:
            continue
        seed = int(rows[0]["seed"])
        assert seed in reference
        assert len({row["seed"] for row in rows}) == 1
        for row in rows:
            settings = row["court"]["overrides"]
            assert settings["inner_eval"] == "counter_search"
            assert settings["rollout_depth"] == 2 and settings["trials"] == 8
            assert settings["candidates"] == 12 and settings["ms_cap"] == 1200
            assert settings["exact_endgame_tile_threshold"] == 6
            assert settings["depth2_objective"] == "spread"
            assert settings["opponent_rack_model"] == "uniform"
        counts[court] += 1
        placement_counts = {}
        move_contexts = {}
        terminal_adjustment = None
        if args.validate_games:
            replay = Game.new(lexicon, seed=seed)
            for row_index, row in enumerate(rows):
                assert replay.turn == row["player"]
                text = row["notation"]
                if text.startswith("EXCH "):
                    move = Move(kind="exchange", exchange=tuple(text.split(maxsplit=1)[1]))
                else:
                    move = parse_macondo_play_line(replay.board, text, lexicon)
                if (args.counterfactuals and row["player"] == row["search_seat"]
                    and move.kind == "play" and len(replay.bag) <= 1
                    and (replay.bag or sum(len(rack) for rack in replay.racks) > 6)):
                    case = raw_trial_counterfactual(replay, move)
                    case.update(court=court, seed=seed, turn=row["turn_index"],
                                root_move=text, rack_tiles=sum(len(rack) for rack in replay.racks),
                                actual_next_move=rows[row_index+1]["notation"] if row_index+1<len(rows) else None)
                    counterfactuals.append(case)
                placement_counts[row["turn_index"]] = len(move.placements)
                move_contexts[row["turn_index"]] = dict(
                    bag_before=len(replay.bag),
                    rack_tiles_before=sum(len(rack) for rack in replay.racks),
                    mover_rack_before=len(replay.racks[replay.turn]),
                )
                replay.apply(move)
                assert replay.scores == row["scores"]
                assert replay.history[-1]["score"] == row["move_score"]
                assert len(replay.bag) == row["bag_count"]
                assert replay.over == row["game_over"]
            terminal_adjustment = replay.adjustment
        previous_spread = 0
        previous_search = None
        search_rows = []
        for row in rows:
            if row["player"] == row["search_seat"]:
                previous_search = row
                search_rows.append(row)
            else:
                swing = previous_spread - row["spread_search"]
                swings.append(dict(court=court, seed=seed, turn=row["turn_index"],
                                   phase=row["phase"], bag_count=row["bag_count"],
                                   notation=row["notation"], raw_score=row["move_score"],
                                   tiles_placed=placement_counts.get(row["turn_index"]),
                                   is_bingo=placement_counts.get(row["turn_index"]) == 7 if args.validate_games else None,
                                   spread_drop=swing, before=previous_spread,
                                   after=row["spread_search"], game_over=row["game_over"],
                                   settlement_extra=swing-row["move_score"],
                                   preceding_search_cap_hit=(previous_search.get("search_diagnostics") or {}).get("depth2_cap_hit") if previous_search else None))
            previous_spread = row["spread_search"]
        bag_empty = next((row for row in rows if row["bag_count"] == 0), None)
        final = rows[-1]["spread_search"]
        last_search_context = move_contexts.get(search_rows[-1]["turn_index"]) if search_rows else None
        terminal_context = None
        if args.validate_games:
            terminal_context = dict(
                mover="search" if rows[-1]["player"] == rows[-1]["search_seat"] else "macondo",
                move=rows[-1]["notation"], before_move=move_contexts[rows[-1]["turn_index"]],
                adjustment=terminal_adjustment,
                last_search_before_move=last_search_context,
                last_search_exact_solves=(search_rows[-1].get("search_diagnostics") or {}).get("exact_endgame_solves", 0) if search_rows else None,
                coverage_only_not_prediction_error=True,
            )
        games.append(dict(court=court, seed=seed, panel_spread=reference[seed]["spread_search"],
                          replay_spread=final, replay_minus_panel=final-reference[seed]["spread_search"],
                          turns=len(rows), end_reason=rows[-1]["end_reason"],
                          rules_reconstruction_verified=args.validate_games,
                          terminal_context=terminal_context,
                          search_decisions=len(search_rows),
                          cap_hits=sum(bool((row.get("search_diagnostics") or {}).get("depth2_cap_hit")) for row in search_rows),
                          bag_empty_entry_spread=bag_empty["spread_search"] if bag_empty else None,
                          final_minus_bag_empty_entry=final-bag_empty["spread_search"] if bag_empty else None))
failed_controls = [case for case in counterfactuals if case["nonterminal_control_agrees"] is False]
complete = counts == {"confirm": 20, "guardrail": 5} and not errors and not failed_controls
result = dict(kind="replay_diagnostics_not_strength_panel", complete=complete,
              rules_reconstruction_enabled=args.validate_games,
              counterfactuals_enabled=args.counterfactuals,
              nonterminal_counterfactual_control_failures=failed_controls,
              completed=counts, parse_errors=errors, games=games,
              opponent_swings=sorted(swings, key=lambda row: row["spread_drop"], reverse=True),
              transition_counterfactuals=counterfactuals)
root.joinpath("EX-224_timeline_audit.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps(dict(complete=complete, completed=counts, parse_errors=errors,
                      largest_main_swings=[row for row in result["opponent_swings"] if row["court"] == "confirm"][:5])))
if args.require_complete and not complete:
    raise SystemExit("All 25 validated replay parts are required")
