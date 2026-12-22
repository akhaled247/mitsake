"""Build outcome-blind first-disagreement suffixes from audited M1315 games."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ARMS = ("rollout", "static")
TURN_PATHS = {arm: EXP / f"M1315_panel_{arm}_turns.jsonl" for arm in ARMS}
PANEL_PATHS = {arm: EXP / f"M1315_panel_{arm}_panel.json" for arm in ARMS}
OUTPUT = EXP / "M1317_first_disagreement_suffix_summary.json"


def canonical_public_view(row: dict) -> str:
    return json.dumps(row["public_view_before"], sort_keys=True, separators=(",", ":"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def collect_search_turns(path: Path) -> dict[int, list[dict]]:
    games: dict[int, list[dict]] = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row.get("agent_id") == "search" and "public_view_before" in row:
                games[int(row["game_index"])].append(row)
    for rows in games.values():
        rows.sort(key=lambda row: int(row["turn_index"]))
    return games


def first_divergence(left: list[dict], right: list[dict]) -> dict | None:
    right_by_turn = {int(row["turn_index"]): row for row in right}
    for a in left:
        b = right_by_turn.get(int(a["turn_index"]))
        if b is None or canonical_public_view(a) != canonical_public_view(b):
            return None
        if a["move_notation"] != b["move_notation"]:
            return {
                "turn_index": int(a["turn_index"]),
                "bag_count": int(a["bag_count_before"]),
                "public_view_sha256": hashlib.sha256(
                    canonical_public_view(a).encode()
                ).hexdigest(),
                "rollout_action": str(a["move_notation"]),
                "static_action": str(b["move_notation"]),
                "rollout_score": int(a["move_score"]),
                "static_score": int(b["move_score"]),
            }
    return None


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    # Select first divergences from public turn traces before opening final outcomes.
    arm_turns = {arm: collect_search_turns(path) for arm, path in TURN_PATHS.items()}
    common_games = sorted(set(arm_turns["rollout"]) & set(arm_turns["static"]))
    divergences = {}
    for game_index in common_games:
        item = first_divergence(
            arm_turns["rollout"][game_index], arm_turns["static"][game_index]
        )
        if item is not None:
            divergences[game_index] = item

    # Only after the outcome-blind selection, attach terminal outcomes/spreads.
    arm_games = {}
    for arm, path in PANEL_PATHS.items():
        panel = json.loads(path.read_text(encoding="utf-8"))
        if panel.get("agent_a") != "search":
            raise RuntimeError(f"unexpected search seat in {path.name}")
        arm_games[arm] = {int(row["index"]): row for row in panel["games_detail"]}
    suffixes = []
    for game_index, divergence in divergences.items():
        rollout_game = arm_games["rollout"][game_index]
        static_game = arm_games["static"][game_index]
        suffixes.append({
            "game_index": game_index,
            "cluster_seed": int(rollout_game["pairing_key"]),
            **divergence,
            "rollout_terminal_mp": float(rollout_game["outcome_a"]),
            "static_terminal_mp": float(static_game["outcome_a"]),
            "rollout_minus_static_terminal_mp": float(
                rollout_game["outcome_a"] - static_game["outcome_a"]
            ),
            "rollout_minus_static_spread": int(
                rollout_game["spread_search"] - static_game["spread_search"]
            ),
        })
    clusters: dict[int, list[dict]] = defaultdict(list)
    for row in suffixes:
        clusters[row["cluster_seed"]].append(row)
    phase_counts = Counter(
        "early" if row["bag_count"] >= 45 else
        "middle" if row["bag_count"] >= 20 else "late"
        for row in suffixes
    )
    cluster_mp = [statistics.fmean(
        row["rollout_minus_static_terminal_mp"] for row in rows
    ) for rows in clusters.values()]
    rng = random.Random(13171001)
    bootstrap = sorted(
        statistics.fmean(cluster_mp[rng.randrange(len(cluster_mp))]
                         for _ in cluster_mp)
        for _ in range(20_000)
    ) if cluster_mp else []
    summary = {
        "experiment": "M1317",
        "status": "descriptive_first_disagreement_suffixes_no_new_strength_claim",
        "outcome_blind_selection": "first exact shared public state per game with different recorded rollout/static actions",
        "common_games": len(common_games),
        "games_with_first_disagreement": len(suffixes),
        "clusters_with_first_disagreement": len(clusters),
        "cluster_delta_counts": {
            "rollout_positive": sum(value > 0 for value in cluster_mp),
            "equal": sum(value == 0 for value in cluster_mp),
            "static_positive": sum(value < 0 for value in cluster_mp),
        },
        "cluster_bootstrap_seed": 13171001,
        "cluster_bootstrap_resamples": 20_000,
        "cluster_bootstrap_ci95_mp": [bootstrap[499], bootstrap[19499]]
        if bootstrap else None,
        "first_disagreement_phase_counts": dict(phase_counts),
        "suffix_rollout_wins": sum(row["rollout_terminal_mp"] == 1 for row in suffixes),
        "suffix_static_wins": sum(row["static_terminal_mp"] == 1 for row in suffixes),
        "suffix_draws_rollout": sum(row["rollout_terminal_mp"] == 0.5 for row in suffixes),
        "mean_terminal_mp_delta_per_selected_game": statistics.fmean(
            row["rollout_minus_static_terminal_mp"] for row in suffixes
        ) if suffixes else None,
        "mean_spread_delta_per_selected_game": statistics.fmean(
            row["rollout_minus_static_spread"] for row in suffixes
        ) if suffixes else None,
        "turn_hashes": {arm: sha256(path) for arm, path in TURN_PATHS.items()},
        "panel_hashes": {arm: sha256(path) for arm, path in PANEL_PATHS.items()},
        "suffixes": suffixes,
    }
    OUTPUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key != "suffixes"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
