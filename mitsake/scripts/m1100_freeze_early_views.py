"""Freeze early M1099 public views for the M1100 paired decision reference."""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SUMMARY = EXP / "M1099_panel_summary.json"
TRACE = EXP / "M1099_turn_progress.jsonl"
PREREG = EXP / "M1100_early_depth4_decision_reference_preregistration.md"
OUTPUT = EXP / "M1100_positions_frozen.json"
WORLD_SEED_BASE = 110100001

LOSS = [20301827, 20301829, 20301830, 20301831, 20301836,
        20301839, 20301841, 20301842, 20301844]
CONTROL = [20301828, 20301832, 20301833, 20301834, 20301835,
           20301837, 20301838, 20301840, 20301845]
DEV_LOSS = {20301827, 20301829, 20301831, 20301836}
DEV_CONTROL = {20301828, 20301832, 20301833, 20301837}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if summary.get("status") != "INTEGRITY_PASS_EXPLORATORY" or not all(summary["checks"].values()):
        raise RuntimeError("M1099 did not pass its complete integrity gate")
    games = {(int(row["seed"]), int(row["game_index"])): row for row in summary["game_records"]}
    turns = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for event in turns:
        by_game[(int(event["seed"]), int(event["game_index"]))].append(event)

    strata = [("loss", LOSS, DEV_LOSS), ("control", CONTROL, DEV_CONTROL)]
    positions = []
    for label, seeds, dev_seeds in strata:
        seat_counts: Counter[tuple[str, str, int]] = Counter()
        for seed in seeds:
            split = "development" if seed in dev_seeds else "heldout"
            outcome = "L" if label == "loss" else "W"
            eligible_games = [
                (key, row) for key, row in games.items()
                if key[0] == seed and row.get("result") == outcome
                and all(all(v for v in row["integrity_audit"]["checks"].values()) for _ in (0,))
            ]
            if not eligible_games:
                raise RuntimeError(f"no integrity-passing {label} game for M1099 cluster {seed}")
            eligible_games.sort(key=lambda item: (
                seat_counts[(split, label, int(item[1]["search_seat"]))], item[0][1]
            ))
            key, row = eligible_games[0]
            seat_counts[(split, label, int(row["search_seat"]))] += 1
            search_events = [
                event for event in by_game[key]
                if event.get("agent_id") == "search"
                and event.get("event_type") == "completed_decision"
                and int(event.get("bag_count_before", -1)) > 45
                and event.get("action_applied") is True
            ]
            search_events.sort(key=lambda event: int(event["turn_index"]))
            if not search_events:
                raise RuntimeError(f"no eligible early search action in game {key}")
            event = search_events[min(1, len(search_events) - 1)]
            view = event.get("public_view_before")
            if not isinstance(view, dict):
                raise RuntimeError(f"missing actor public view at {key}/{event['turn_index']}")
            forbidden = {"opponent_rack", "opponent_rack_tiles", "bag_tiles", "bag_order",
                         "hidden_rack", "future_state", "actual_rack", "ordered_bag"}
            if forbidden.intersection(view):
                raise RuntimeError(f"hidden field in M1100 public view: {sorted(forbidden.intersection(view))}")
            expected_view_keys = {"bag_count", "board", "consecutive_zeros", "endgame_mode",
                                  "opponent_rack_size", "player", "rack", "scores", "unseen"}
            if set(view) != expected_view_keys:
                raise RuntimeError(f"unexpected public view schema at {key}/{event['turn_index']}")
            if view["player"] != row["search_seat"] or view["bag_count"] != event["bag_count_before"]:
                raise RuntimeError(f"actor/view alignment failed at {key}/{event['turn_index']}")
            if sum(int(n) for n in view["unseen"].values()) != int(view["bag_count"]) + int(view["opponent_rack_size"]):
                raise RuntimeError(f"public unseen conservation failed at {key}/{event['turn_index']}")
            positions.append({
                "position_id": f"M1100-{label[0].upper()}{len([p for p in positions if p['stratum'] == label]) + 1:02d}",
                "split": split,
                "stratum": label,
                "cluster_seed": seed,
                "source_game_index": key[1],
                "source_search_seat": int(row["search_seat"]),
                "source_turn_index": int(event["turn_index"]),
                "source_bag_count": int(view["bag_count"]),
                "source_recorded_result": row["result"],
                "recorded_action": event["move_notation"],
                "recorded_move_score": int(event["move_score"]),
                "source_event_sha256": hashlib.sha256(
                    json.dumps(event, sort_keys=True, separators=(",", ":")).encode("utf-8")
                ).hexdigest(),
                "public_view": view,
                "hypothetical_world_seed_base": WORLD_SEED_BASE + 1000 * len(positions),
            })

    if len(positions) != 18 or len({p["cluster_seed"] for p in positions}) != 18:
        raise RuntimeError("M1100 cohort must contain exactly 18 distinct source clusters")
    expected = Counter({("development", "loss"): 4, ("development", "control"): 4,
                        ("heldout", "loss"): 5, ("heldout", "control"): 5})
    actual = Counter((p["split"], p["stratum"]) for p in positions)
    if actual != expected:
        raise RuntimeError(f"M1100 split shape mismatch: {actual}")

    late_key = (20301846, 1)
    late_events = [event for event in by_game.get(late_key, [])
                   if event.get("agent_id") == "search"
                   and event.get("event_type") == "completed_decision"
                   and 16 <= int(event.get("bag_count_before", -1)) <= 45
                   and event.get("action_applied") is True]
    if not late_events:
        raise RuntimeError("registered disjoint late-parity view is unavailable")
    late_event = min(late_events, key=lambda event: int(event["turn_index"]))
    late_view = late_event.get("public_view_before")
    if not isinstance(late_view, dict) or late_view.get("player") != games[late_key]["search_seat"]:
        raise RuntimeError("disjoint late-parity view is not actor aligned")
    if set(late_view) != {"bag_count", "board", "consecutive_zeros", "endgame_mode",
                          "opponent_rack_size", "player", "rack", "scores", "unseen"}:
        raise RuntimeError("disjoint late-parity view has an invalid actor-only schema")
    if sum(int(n) for n in late_view["unseen"].values()) != int(late_view["bag_count"]) + int(late_view["opponent_rack_size"]):
        raise RuntimeError("disjoint late-parity view violates public unseen conservation")
    late_fixture = {
        "source_cluster_seed": 20301846, "source_game_index": 1,
        "source_search_seat": int(games[late_key]["search_seat"]),
        "source_turn_index": int(late_event["turn_index"]),
        "source_bag_count": int(late_view["bag_count"]),
        "recorded_action": late_event["move_notation"],
        "source_event_sha256": hashlib.sha256(
            json.dumps(late_event, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "public_view": late_view,
    }

    artifact = {
        "experiment_id": "M1100",
        "status": "PUBLIC_VIEWS_FROZEN_BEFORE_WORLD_SAMPLING",
        "source_experiment": "M1099",
        "source_summary_sha256": sha(SUMMARY),
        "source_turn_trace_sha256": sha(TRACE),
        "preregistration_sha256": sha(PREREG),
        "selector_sha256": sha(Path(__file__)),
        "world_seed_base": WORLD_SEED_BASE,
        "positions": positions,
        "late_parity_fixture": late_fixture,
        "late_parity_fixture": late_fixture,
        "checks": {
            "M1099_integrity_pass": True,
            "18_distinct_clusters": len({p["cluster_seed"] for p in positions}) == 18,
            "loss_control_split_frozen": actual == expected,
            "all_public_view_keys_actor_only": True,
            "public_unseen_conservation": True,
            "historical_actions_applied_in_integrity_passed_games": True,
            "no_hypothetical_worlds_sampled_yet": True,
        },
    }
    OUTPUT.write_text(json.dumps(artifact, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": artifact["status"], "positions": len(positions),
                      "development": sum(p["split"] == "development" for p in positions),
                      "heldout": sum(p["split"] == "heldout" for p in positions),
                      "sha256": sha(OUTPUT)}, sort_keys=True))


if __name__ == "__main__":
    main()
