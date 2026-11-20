"""Leak-checked extraction of M743 public state features and game outcomes."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path


FORBIDDEN_FIELDS = {
    "acting_rack_before", "macondo_rack", "opponent_rack", "bag_order",
    "hidden_rack", "public_view_before", "private_view", "rack_contents",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if line.strip():
                try:
                    yield line_number, json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSONL at line {line_number}") from exc


def _forbidden_present(value) -> bool:
    if isinstance(value, dict):
        return bool(FORBIDDEN_FIELDS.intersection(value)) or any(
            _forbidden_present(child) for child in value.values())
    if isinstance(value, list):
        return any(_forbidden_present(child) for child in value)
    return False


def prepare_dataset(panel_path: str | Path, turn_path: str | Path,
                    split_path: str | Path, output_dir: str | Path) -> dict:
    panel_path, turn_path = Path(panel_path), Path(turn_path)
    split_path, output_dir = Path(split_path), Path(output_dir)
    if output_dir.exists():
        raise FileExistsError(f"refusing to overwrite M743 dataset directory: {output_dir}")
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    split = json.loads(split_path.read_text(encoding="utf-8"))
    expected_panel = {
        "experiment_id": "M743-WINPROB-CALIBRATION",
        "opponent_bot": "macondo-simming",
        "opponent_version": "v0.13.8+NWL23.kwg+cgp-bot",
        "lexicon": "nwl23",
        "candidates": 12,
        "trials": 8,
        "search_rollout_depth": 2,
        "search_rollout_depth_ms_cap": 1200.0,
        "search_candidate_pool": "equity_score_union",
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_depth2_allocator": "uniform",
        "search_depth2_rack_sampling": "uniform",
        "search_opponent_rack_model": "uniform",
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_exact_endgame_tile_threshold": 6,
        "search_reject_score_sacrifice_override": True,
    }
    mismatches = {key: (panel.get(key), expected)
                  for key, expected in expected_panel.items()
                  if panel.get(key) != expected}
    if mismatches:
        raise ValueError(f"M743 panel differs from the frozen EX-182 court: {mismatches}")
    split_sets = {
        name: set(map(int, split[f"{name}_seeds"]))
        for name in ("train", "validation", "sealed_test")
    }
    if any(split_sets[a] & split_sets[b] for a, b in (("train", "validation"),
                                                        ("train", "sealed_test"),
                                                        ("validation", "sealed_test"))):
        raise ValueError("M743 seed splits overlap")
    all_seeds = set.union(*split_sets.values())
    game_rows: dict[tuple[int, int], dict] = {}
    games_by_seed: dict[int, list[dict]] = defaultdict(list)
    if (int(panel.get("games", -1)) != 200
            or int(panel.get("scheduled_games", -1)) != 200
            or int(panel.get("truncated_games", -1)) != 0):
        raise ValueError("M743 panel must contain 200 complete seat-swap games")
    for row in panel.get("games_detail", []):
        seed, game_index = int(row["seed"]), int(row["index"])
        key = (seed, game_index)
        if key in game_rows:
            raise ValueError(f"duplicate panel game {key}")
        if (seed not in all_seeds or row.get("truncated")
                or not 0 <= game_index < 200
                or seed != 20297080 + game_index // 2
                or game_index % 2 not in (0, 1)):
            raise ValueError("panel contains an unregistered seed or incomplete game")
        spread = float(row["spread_search"])
        score_search, score_opponent = int(row["score_a"]), int(row["score_b"])
        if spread != score_search - score_opponent:
            raise ValueError(f"panel spread disagrees with final scores for game {key}")
        label = 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0
        if float(row["outcome_a"]) != label:
            raise ValueError(f"panel outcome disagrees with final spread for game {key}")
        local_game_index = game_index % 2
        search_seat = 0 if local_game_index == 0 else 1
        game_rows[key] = {"label": label, "search_seat": search_seat,
                          "local_game_index": local_game_index,
                          "agent_a_starts": bool(row["agent_a_starts"]),
                          "score_search": score_search,
                          "score_opponent": score_opponent,
                          "end_reason": row["end_reason"]}
        games_by_seed[seed].append(row)
    if len(game_rows) != 200 or set(games_by_seed) != all_seeds:
        raise ValueError("panel game rows do not cover the frozen 100 seed clusters")
    for seed, rows in games_by_seed.items():
        if len(rows) != 2 or {int(row["index"]) % 2 for row in rows} != {0, 1}:
            raise ValueError(f"seed {seed} does not have both adjacent games")
        if (rows[0]["agent_a_starts"] == rows[1]["agent_a_starts"]
                or any(bool(row["agent_a_starts"]) != (int(row["index"]) % 2 == 0)
                       for row in rows)):
            raise ValueError(f"seed {seed} is missing its seat swap")

    paths = {name: output_dir / f"M743_{name}.jsonl" for name in split_sets}
    state_counts = {name: 0 for name in split_sets}
    games_with_states: dict[str, set[tuple[int, int]]] = {name: set() for name in split_sets}
    turn_events: dict[tuple[int, int], list[dict]] = defaultdict(list)
    features: dict[str, list[dict]] = {name: [] for name in split_sets}
    seed_split = {seed: name for name, seeds in split_sets.items() for seed in seeds}
    for line_number, event in _read_jsonl(turn_path):
        if _forbidden_present(event):
            raise ValueError(f"hidden/private field present in turn event line {line_number}")
        if (event.get("experiment_id") != "M743-WINPROB-CALIBRATION"
                or event.get("schema_version") != 1):
            raise ValueError(f"unexpected telemetry provenance at line {line_number}")
        seed = int(event["seed"])
        game_index = int(event["game_index"])
        key = (seed, game_index)
        if key not in game_rows:
            raise ValueError(f"turn event has no registered panel game at line {line_number}")
        turn_events[key].append({
            "turn_index": event["turn_index"],
            "search_seat": event["search_seat"],
            "game_over": event["game_over"],
            "end_reason": event["end_reason"],
            "scores_after": event["scores_after"],
        })
        if event.get("agent_id") != "search":
            continue
        detail = game_rows[key]
        search_seat = int(event["search_seat"])
        if search_seat != detail["search_seat"]:
            raise ValueError(f"search seat mismatch at turn line {line_number}")
        scores = event["scores_before"]
        rack_sizes = event["rack_sizes_before"]
        if len(scores) != 2 or len(rack_sizes) != 2:
            raise ValueError(f"invalid public score/rack-size tuple at line {line_number}")
        bag_count = int(event["bag_count_before"])
        opponent_rack_size = int(rack_sizes[1 - search_seat])
        tiles_unseen = bag_count + opponent_rack_size
        if tiles_unseen <= 0:
            continue
        features[seed_split[seed]].append({
            "seed": seed,
            "game_index": detail["local_game_index"],
            "margin": int(scores[search_seat]) - int(scores[1 - search_seat]),
            "tiles_unseen": tiles_unseen,
            "label": detail["label"],
        })
        state_counts[seed_split[seed]] += 1
        games_with_states[seed_split[seed]].add(key)

    # The last observed transition includes Scrabble's terminal rack settlement.
    # Reconcile it against the benchmark's final search/opponent scores before
    # accepting outcomes as labels.
    for key, detail in game_rows.items():
        events = turn_events.get(key, [])
        if not events:
            raise ValueError(f"panel game {key} has no turn telemetry")
        events.sort(key=lambda event: int(event["turn_index"]))
        indices = [int(event["turn_index"]) for event in events]
        if indices != list(range(len(events))):
            raise ValueError(f"turn telemetry is incomplete or duplicated for game {key}")
        if any(int(event["search_seat"]) != detail["search_seat"] for event in events):
            raise ValueError(f"turn telemetry seat assignment changed within game {key}")
        last = events[-1]
        if not last.get("game_over") or last.get("end_reason") in (None, "turn_limit"):
            raise ValueError(f"turn telemetry does not show a complete terminal game {key}")
        score_search = int(last["scores_after"][detail["search_seat"]])
        score_opponent = int(last["scores_after"][1 - detail["search_seat"]])
        if (score_search != detail["score_search"]
                or score_opponent != detail["score_opponent"]
                or last["end_reason"] != detail["end_reason"]):
            raise ValueError(f"terminal scores disagree between turn log and panel for game {key}")

    for name, seeds in split_sets.items():
        if {seed for seed, _ in games_with_states[name]} != seeds:
            raise ValueError(f"some {name} seed clusters have no eligible search states")
    output_dir.mkdir(parents=True)
    for name, path in paths.items():
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            for record in features[name]:
                stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
    manifest = {
        "experiment_id": "M-743",
        "status": "PUBLIC_FEATURE_DATASET_PREPARED",
        "panel_sha256": _sha256(panel_path),
        "turn_jsonl_sha256": _sha256(turn_path),
        "split_manifest_sha256": _sha256(split_path),
        "seed_cluster_counts": {name: len(seeds) for name, seeds in split_sets.items()},
        "state_counts": state_counts,
        "game_cluster_counts_with_states": {name: len(games)
                                             for name, games in games_with_states.items()},
        "dataset_sha256": {name: _sha256(path) for name, path in paths.items()},
        "hidden_fields_present": False,
        "no_metrics_or_model_fit_computed": True,
        "test_labels_written_to_separate_file_and_not_scored": True,
    }
    (output_dir / "M743_dataset_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest
