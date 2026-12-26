"""Descriptive post-hoc terminal-phase analysis of the completed M1350 panel."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1352_m1350_loss_archetype_diagnostic.json"
ARMS = ("control", "treatment")
sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view  # noqa: E402
from scrabble_engine.macondo_move import parse_macondo_play_line  # noqa: E402
from scrabble_engine.moves import tie_key  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays  # noqa: E402


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if OUT.exists():
        raise SystemExit("M1352 output already exists")
    lexicon = get_cached_lexicon(default_lexicon_path())
    import scrabble_native

    extension = sys.modules.get("scrabble_native.scrabble_native")
    extension_path = Path(getattr(extension, "__file__", ""))
    if not extension_path.is_file() or extension_path.suffix.lower() != ".pyd":
        raise RuntimeError("loaded native extension could not be frozen")

    input_paths = {}
    result_arms = {}
    for arm in ARMS:
        stem = EXP / f"M1350_main_{arm}"
        audit_path, panel_path, turns_path = (stem.with_name(stem.name + suffix) for suffix in
                                              ("_audit.json", "_panel.json", "_turns.jsonl"))
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        if audit.get("stage") != "integrity_pass" or audit.get("outcome_fields_excluded") is not True:
            raise RuntimeError(f"M1350 {arm} audit is not an integrity pass")
        if audit.get("input_sha256", {}).get(panel_path.name) != sha(panel_path):
            raise RuntimeError(f"M1350 {arm} panel changed after audit")
        if audit.get("input_sha256", {}).get(turns_path.name) != sha(turns_path):
            raise RuntimeError(f"M1350 {arm} turns changed after audit")
        panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
        turns = [json.loads(line) for line in turns_path.read_text(encoding="utf-8-sig").splitlines()]
        input_paths.update((str(x.relative_to(REPO)), sha(x)) for x in (audit_path, panel_path, turns_path))
        result_arms[arm] = (panel, turns)

    arms = {}
    for arm, (panel, turns) in result_arms.items():
        games = {int(row["index"]): row for row in panel["games_detail"]}
        events = defaultdict(list)
        for event in turns:
            events[int(event["game_index"])].append(event)
        terminal_actor = Counter()
        terminal_actor_wdl = Counter()
        wdl = Counter()
        bag_states = 0
        bag_empties = 0
        immediate_opponent_rackouts = []
        terminal_self_rackouts = 0
        for game_index, row in games.items():
            spread = float(row["spread_search"])
            outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
            wdl[outcome] += 1
            sequence = events[game_index]
            finals = [i for i, event in enumerate(sequence) if event.get("game_over")]
            if len(finals) != 1:
                raise RuntimeError(f"game {game_index} has {len(finals)} terminal events")
            final_i = finals[0]
            final = sequence[final_i]
            actor = str(final.get("agent_id"))
            terminal_actor[actor] += 1
            terminal_actor_wdl[(actor, outcome, str(final.get("end_reason")))] += 1
            if actor == "search" and final.get("end_reason") == "playout":
                terminal_self_rackouts += 1

            for i, event in enumerate(sequence):
                if (event.get("agent_id") != "search"
                        or int(event.get("bag_count_before", -1)) not in range(1, 7)):
                    continue
                bag_states += 1
                if int(event.get("bag_count_after", -1)) != 0:
                    continue
                bag_empties += 1
                view = deserialize_view(event["public_view_before"], lexicon)
                actual = parse_macondo_play_line(view.board, event["move_notation"], lexicon)
                safe = [move for move in native_list_plays(view.board, view.rack, lexicon)
                        if len(move.placements) < view.bag_count]
                safe_score = max((move.score for move in safe), default=None)
                following = sequence[i + 1] if i + 1 < len(sequence) else None
                if (following is not None and following.get("agent_id") == "macondo-zig-auto"
                        and following.get("game_over") and following.get("end_reason") == "playout"):
                    immediate_opponent_rackouts.append({
                        "game_index": game_index, "seed_cluster": int(row["seed"]),
                        "outcome": outcome, "final_spread": int(spread),
                        "bag_before": int(view.bag_count),
                        "safe_alternative_exists": bool(safe),
                        "actual_score": int(actual.score), "safe_best_score": safe_score,
                        "safe_score_sacrifice": (int(actual.score - safe_score) if safe_score is not None else None),
                    })

        arms[arm] = {
            "games": len(games), "wdl": dict(wdl),
            "terminal_actor_count": dict(terminal_actor),
            "terminal_actor_wdl_reason": {"|".join(key): count for key, count in terminal_actor_wdl.items()},
            "search_terminal_playouts": terminal_self_rackouts,
            "search_states_bag_1_to_6": bag_states,
            "search_moves_emptying_bag": bag_empties,
            "immediate_macondo_rackouts_after_search_emptying_move": immediate_opponent_rackouts,
        }

    paired = {}
    state_maps = {}
    for arm, (_, turns) in result_arms.items():
        state_maps[arm] = {}
        for event in turns:
            if event.get("agent_id") != "search" or event.get("public_view_before") is None:
                continue
            state = json.dumps(event["public_view_before"], sort_keys=True, separators=(",", ":"))
            key = (int(event["seed"]), int(event["game_index"]), int(event["turn_index"]), state)
            state_maps[arm][key] = event
    buckets = defaultdict(list)
    for key in state_maps["control"].keys() & state_maps["treatment"].keys():
        control, treatment = state_maps["control"][key], state_maps["treatment"][key]
        bag = int(control["bag_count_before"])
        bucket = "bag0" if bag == 0 else "bag1-6" if bag <= 6 else "bag7-19" if bag <= 19 else "bag20+"
        buckets[bucket].append((control, treatment))
    for bucket, rows in sorted(buckets.items()):
        changed = sum(a.get("move_notation") != b.get("move_notation") for a, b in rows)
        control_ms = [float(a.get("decision_elapsed_ms", a.get("search_full_decision_wall_ms", 0.0)))
                      for a, _ in rows]
        treatment_ms = [float(b.get("decision_elapsed_ms", b.get("search_full_decision_wall_ms", 0.0)))
                        for _, b in rows]
        paired[bucket] = {
            "identical_public_states": len(rows), "action_changes": changed,
            "control_mean_decision_ms": (sum(control_ms) / len(control_ms) if rows else 0.0),
            "treatment_mean_decision_ms": (sum(treatment_ms) / len(treatment_ms) if rows else 0.0),
        }

    result = {
        "experiment": "M1352", "stage": "POST_HOC_DESCRIPTIVE_DIAGNOSIS",
        "question": "Which terminal patterns accompanied the M1350 cap-fill panel outcomes?",
        "strength_inference": False,
        "methods_note": "Outcomes are used descriptively after M1350's registered analysis. This file does not alter M1350 gates or establish causality.",
        "arms": arms,
        "paired_public_state_action_divergence": paired,
        "input_freeze_sha256": input_paths,
        "loaded_extension_sha256": sha(extension_path),
        "lexicon_sha256": sha(default_lexicon_path()),
    }
    with OUT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({arm: {
        "wdl": data["wdl"],
        "terminal_actor_count": data["terminal_actor_count"],
        "terminal_actor_wdl_reason": data["terminal_actor_wdl_reason"],
        "search_states_bag_1_to_6": data["search_states_bag_1_to_6"],
        "search_moves_emptying_bag": data["search_moves_emptying_bag"],
        "immediate_opponent_rackouts": len(data["immediate_macondo_rackouts_after_search_emptying_move"]),
        "immediate_rackout_wdl": dict(Counter(x["outcome"] for x in data["immediate_macondo_rackouts_after_search_emptying_move"])),
    } for arm, data in arms.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
