"""Freeze disjoint early views from integrity-passing M1094 clusters for M1101."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SUMMARY = EXP / "M1094_panel_panel_summary.json"
AUDIT = EXP / "M1094_independent_audit.json"
PREREG = EXP / "M1101_selective_early_depth4_preregistration.md"
OUTPUT = EXP / "M1101_positions_frozen.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
LOSS = [20301805, 20301810, 20301812, 20301814, 20301817, 20301820]
CONTROL = [20301806, 20301808, 20301815, 20301816, 20301823, 20301807]
DEV_LOSS = set(LOSS[:3])
DEV_CONTROL = set(CONTROL[:3])


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_view(raw: dict) -> dict:
    return {
        "board": [[None if char == "." else char for char in row] for row in raw["board"]],
        "rack": sorted(raw["rack"]),
        "unseen": {str(k): int(v) for k, v in sorted(raw["unseen"].items()) if int(v)},
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": [int(v) for v in raw["scores"]],
        "player": int(raw["actor_seat"]),
        "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    from scrabble_engine.agents import SearchAgent, _rank_search_candidates
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.macondo_move import parse_macondo_play_line
    from scrabble_engine.moves import generate_plays, notation
    from scrabble_engine.native_bridge import _ensure_trie

    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    if audit.get("status") != "AUDIT_PASS" or audit.get("clusters") != 20:
        raise RuntimeError("M1094 independent integrity audit did not pass")
    panel = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if not panel.get("all_clusters_complete") or panel.get("clusters") != 20:
        raise RuntimeError("M1094 panel summary is incomplete")
    lexicon = get_cached_lexicon(default_lexicon_path())
    _ensure_trie(lexicon)
    output_positions = []
    for stratum, seeds, development in (
        ("loss", LOSS, DEV_LOSS), ("control", CONTROL, DEV_CONTROL)
    ):
        for seed in seeds:
            cluster_index = seed - 20301804
            cluster_path = EXP / f"M1094_panel_cluster{cluster_index:02d}.summary.json"
            cluster = json.loads(cluster_path.read_text(encoding="utf-8"))
            games = cluster.get("games", [])
            if len(games) != 2 or any(g.get("audit_status") != "PASS" or not g.get("terminal")
                                      or g.get("returncode") != 0 for g in games):
                raise RuntimeError(f"M1094 cluster is not complete and audited: {seed}")
            eligible_games = [
                game for game in games
                if (int(game["game_summary"]["mitsake_spread"]) < 0 if stratum == "loss"
                    else int(game["game_summary"]["mitsake_spread"]) > 0)
            ]
            if not eligible_games:
                raise RuntimeError(f"cluster {seed} has no game in stratum {stratum}")
            game = sorted(eligible_games, key=lambda g: int(g["seat"]))[0]
            trace_path = EXP / game["trace"]
            rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()
                    if line.strip()]
            pairs = []
            for index, row in enumerate(rows):
                if row.get("event") != "decision_start" or row.get("engine") != "Mitsake":
                    continue
                if int(row["view"].get("bag_count", -1)) <= 45:
                    continue
                if index + 1 >= len(rows):
                    raise RuntimeError(f"unclosed M1094 decision at {trace_path}:{index}")
                completed = rows[index + 1]
                if completed.get("event") != "decision_complete" or not completed.get("valid"):
                    raise RuntimeError(f"invalid M1094 decision pair at {trace_path}:{index}")
                pairs.append((row, completed, index))
            if not pairs:
                raise RuntimeError(f"no M1094 early Mitsake decisions in cluster {seed}")
            start, finish, row_index = pairs[min(1, len(pairs) - 1)]
            view_data = public_view(start["view"])
            expected_keys = {"board", "rack", "unseen", "opponent_rack_size", "bag_count", "scores",
                             "player", "endgame_mode", "consecutive_zeros"}
            if set(view_data) != expected_keys:
                raise RuntimeError("M1101 public view schema mismatch")
            if sum(view_data["unseen"].values()) != view_data["bag_count"] + view_data["opponent_rack_size"]:
                raise RuntimeError(f"M1094 unseen inventory mismatch for {seed}")
            view = deserialize_view(view_data, lexicon)
            recorded = finish["action"]["notation"]
            parsed = parse_macondo_play_line(view.board, recorded, lexicon)
            legal = generate_plays(view.board, view.rack, lexicon)
            legal_keys = {move.placement_key() for move in legal}
            if parsed.placement_key() not in legal_keys:
                raise RuntimeError(f"recorded M1094 action illegal for {seed}: {recorded}")
            champion = SearchAgent(seed=1101 + len(output_positions), candidates=6, trials=4,
                                   rollout_depth=1, exact_endgame_tile_threshold=6)
            champion_move = champion.choose(view)
            roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
            ordered = list(roots)
            if parsed.placement_key() not in {m.placement_key() for m in ordered}:
                ordered.append(parsed)
            if champion_move.placement_key() not in {m.placement_key() for m in ordered}:
                ordered.append(champion_move)
            output_positions.append({
                "position_id": f"M1101-{stratum[0].upper()}{len([p for p in output_positions if p['stratum'] == stratum]) + 1:02d}",
                "split": "development" if seed in development else "heldout",
                "stratum": stratum,
                "cluster_seed": seed,
                "source_game_seat": int(game["seat"]),
                "source_trace": trace_path.name,
                "source_trace_sha256": sha(trace_path),
                "source_decision_line_index": row_index,
                "source_action": recorded,
                "source_event_sha256": hashlib.sha256(
                    json.dumps([start, finish], sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                "bag_count": int(view.bag_count),
                "public_view": view_data,
                "champion_action": notation(view.board, champion_move),
                "champion_action_key": [list(x) for x in champion_move.placement_key()],
                "roots": [{"notation": notation(view.board, move),
                           "key": [list(x) for x in move.placement_key()],
                           "score": int(move.score)} for move in ordered],
            })
    if len(output_positions) != 12 or len({p["cluster_seed"] for p in output_positions}) != 12:
        raise RuntimeError("M1101 requires 12 distinct frozen clusters")
    shape = {(p["split"], p["stratum"]): 0 for p in output_positions}
    for p in output_positions:
        shape[(p["split"], p["stratum"])] += 1
    expected_shape = {("development", "loss"): 3, ("development", "control"): 3,
                      ("heldout", "loss"): 3, ("heldout", "control"): 3}
    if shape != expected_shape:
        raise RuntimeError(f"M1101 split invalid: {shape}")
    frozen = {
        "experiment_id": "M1101", "status": "PUBLIC_VIEWS_AND_BASE_ACTIONS_FROZEN",
        "preregistration_sha256": sha(PREREG), "M1094_panel_summary_sha256": sha(SUMMARY),
        "M1094_integrity_audit_sha256": sha(AUDIT), "view_selector_sha256": sha(Path(__file__)),
        "world_seed_base": 110110001, "positions": output_positions,
        "checks": {"M1094_audit_pass": True, "complete_cluster_games": True,
                   "12_distinct_clusters": True, "public_unseen_conserves_tiles": True,
                   "recorded_actions_legal": True, "no_M1100_events_or_worlds_reused": True},
    }
    OUTPUT.write_text(json.dumps(frozen, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    split_summary = {f"{split}-{stratum}": count
                     for (split, stratum), count in shape.items()}
    print(json.dumps({"status": frozen["status"], "positions": len(output_positions),
                      "hash": sha(OUTPUT), "split": split_summary}, sort_keys=True))


if __name__ == "__main__":
    main()
