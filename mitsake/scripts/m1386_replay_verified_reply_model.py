"""M1386: reconstruct opponent-owned racks from deterministic public history."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1385_macondo_reply_choice_prediction as model  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import generate_exchanges, generate_plays, notation, pass_move  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRAIN_SOURCE = EXP / "M1350_main_control_turns.jsonl"
VALID_SOURCE = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1386_replay_verified_macondo_reply_model_preregistration.md"
FREEZE = EXP / "M1386_source_freeze.json"
TRAIN_LOCK = EXP / "M1386_train_lock.json"
RESULT = EXP / "M1386_validation.json"
PER_CLUSTER = 16
VALID_CLUSTERS = 48
BOOTSTRAP_SEED = 138650001
LEXICON = None


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def stable(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def collect(path: Path, dataset: str) -> tuple[dict[int, dict[tuple[int, int], list[dict]]], str]:
    clusters: dict[int, dict[tuple[int, int], list[dict]]] = defaultdict(lambda: defaultdict(list))
    allowed = ("event_type", "agent_id", "seed", "game_index", "turn_index", "player",
               "search_seat", "move_kind", "move_notation", "public_view_before")
    with path.open(encoding="utf-8") as source:
        for line in source:
            raw = json.loads(line)
            if raw.get("event_type") != "completed_decision":
                continue
            row = {key: raw[key] for key in allowed if key in raw}
            if "seed" not in row or "game_index" not in row or "turn_index" not in row:
                raise RuntimeError("turn row lacks deterministic replay identifiers")
            seed, game_index = int(row["seed"]), int(row["game_index"])
            row["dataset"] = dataset
            clusters[seed][(seed, game_index)].append(row)
    return clusters, sha_file(path)


def choose_clusters(clusters: dict, dataset: str, count: int | None) -> tuple[int, list[int]]:
    seeds = sorted(clusters, key=lambda seed: hashlib.sha256(
        f"M1386|cluster|{dataset}|{seed}".encode()).hexdigest())
    smoke = seeds[0]
    remaining = [seed for seed in seeds if seed != smoke]
    if count is not None:
        remaining = remaining[:count]
    return smoke, remaining


def selected_targets(cluster_games: dict, seed: int, dataset: str) -> set[tuple[int, int]]:
    possible = []
    for (s, game_index), turns in cluster_games.items():
        if s != seed:
            continue
        for row in turns:
            if row.get("agent_id") == "macondo-zig-auto" and row.get("move_kind") == "play":
                possible.append((game_index, int(row["turn_index"])))
    possible.sort(key=lambda x: hashlib.sha256(
        f"M1386|choice|{dataset}|{seed}|{x[0]}|{x[1]}".encode()).hexdigest())
    return set(possible[:PER_CLUSTER])


def replay_seed(cluster_games: dict, seed: int, dataset: str,
                target_turns: set[tuple[int, int]]) -> tuple[list[dict], dict[str, int]]:
    global LEXICON
    labels: list[dict] = []
    integrity = {"games_replayed": 0, "search_views_matched": 0,
                 "logged_moves_resolved": 0, "macondo_choices_reconstructed": 0}
    for (game_seed, game_index), turns in sorted(cluster_games.items()):
        if game_seed != seed:
            continue
        turns.sort(key=lambda r: int(r["turn_index"]))
        game = Game.new(LEXICON, seed=game_seed)
        if game_index % 2 == 1:
            game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
            game.assert_tile_invariant()
        search_seat = int(turns[0].get("search_seat", 0 if game_index % 2 == 0 else 1))
        if search_seat != (0 if game_index % 2 == 0 else 1):
            raise RuntimeError("seat-swap mapping differs from replay protocol")
        for row in turns:
            player = int(row["player"])
            if game.turn != player:
                raise RuntimeError(f"turn mismatch {dataset}/{seed}/{game_index}/{row['turn_index']}")
            view = game.public_view(player)
            if player == search_seat and isinstance(row.get("public_view_before"), dict):
                if serialize_view(view) != row["public_view_before"]:
                    raise RuntimeError(f"SearchAgent public snapshot mismatch {dataset}/{seed}/{game_index}/{row['turn_index']}")
                integrity["search_views_matched"] += 1
            kind = str(row.get("move_kind", ""))
            if kind == "play":
                legal = generate_plays(game.board, game.racks[player], LEXICON)
            elif kind == "exchange":
                legal = generate_exchanges(game.racks[player], len(game.bag))
            elif kind == "pass":
                legal = [pass_move()]
            else:
                raise RuntimeError(f"unknown move kind {kind}")
            target_notation = row.get("move_notation")
            matches = [move for move in legal if notation(game.board, move) == target_notation]
            if len(matches) != 1:
                raise RuntimeError(f"move notation resolve count {len(matches)} at {dataset}/{seed}/{game_index}/{row['turn_index']}")
            move = matches[0]
            integrity["logged_moves_resolved"] += 1
            if (player != search_seat and kind == "play"
                    and (game_index, int(row["turn_index"])) in target_turns):
                model_row = {"dataset": dataset, "seed": seed,
                    "turn": int(row["turn_index"]), "public_view": serialize_view(view),
                    "action_id": model.move_id(move)}
                labels.append(model_row)
                integrity["macondo_choices_reconstructed"] += 1
            game.apply(move)
        integrity["games_replayed"] += 1
    return labels, integrity


def replay_cohort(clusters: dict, seeds: list[int], dataset: str) -> tuple[list[dict], dict[str, int]]:
    all_labels, totals = [], defaultdict(int)
    for seed in seeds:
        targets = selected_targets(clusters[seed], seed, dataset)
        labels, audit = replay_seed(clusters[seed], seed, dataset, targets)
        if len(labels) != len(targets):
            raise RuntimeError(f"selected Macondo targets missing {dataset}/{seed}: {len(labels)}/{len(targets)}")
        all_labels.extend(labels)
        for key, value in audit.items():
            totals[key] += value
    return all_labels, dict(totals)


def initialize() -> None:
    global LEXICON
    model.initialize()
    LEXICON = model.LEXICON


def smoke() -> None:
    # Hash-first game cluster per dataset, excluded from all model scoring.
    tr, _ = collect(TRAIN_SOURCE, "M1350")
    va, _ = collect(VALID_SOURCE, "M1372")
    checks = {}
    for label, clusters in (("M1350", tr), ("M1372", va)):
        first, _ = choose_clusters(clusters, label, 0)
        labels, audit = replay_seed(clusters[first], first, label, set())
        if audit["logged_moves_resolved"] == 0 or audit["search_views_matched"] == 0:
            raise RuntimeError(f"replay smoke had no integrity witnesses for {label}")
        checks[label] = {"reserved_excluded_cluster": first, **audit, "choice_labels_saved": len(labels)}
    out = {"experiment": "M1386", "stage": "replay_smoke_passed",
           "preregistration_sha256": sha_file(PREREG), "checks": checks}
    p = EXP / "M1386_replay_smoke.json"
    if p.exists():
        raise FileExistsError(p)
    p.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


def train() -> None:
    if TRAIN_LOCK.exists() or RESULT.exists():
        raise FileExistsError("M1386 outputs already exist")
    smoke_path = EXP / "M1386_replay_smoke.json"
    smoke_record = json.loads(smoke_path.read_text(encoding="utf-8-sig"))
    if smoke_record.get("stage") != "replay_smoke_passed":
        raise RuntimeError("M1386 replay smoke did not pass")
    clusters, source_hash = collect(TRAIN_SOURCE, "M1350")
    smoke_seed, seeds = choose_clusters(clusters, "M1350", None)
    labels, audit = replay_cohort(clusters, seeds, "M1350")
    if len(seeds) != 31 or len(labels) < 31 * 8:
        raise RuntimeError("M1386 training quota failed")
    metrics = model.score_rows(labels)
    candidates = ("max_equity", "level5_mix")
    chosen = min(candidates, key=lambda x: (metrics["log_loss_nats_per_action"][x], candidates.index(x)))
    lock = {"experiment": "M1386", "stage": "training_model_locked",
        "preregistration_sha256": sha_file(PREREG), "source_sha256": source_hash,
        "reserved_smoke_cluster": smoke_seed, "training_clusters": len(seeds),
        "training_metrics": {k:v for k,v in metrics.items() if k != "per_cluster_log_loss"},
        "replay_integrity": audit, "selected_model": chosen,
        "uniform_epsilon": model.EPSILON}
    TRAIN_LOCK.write_text(json.dumps(lock, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in lock.items() if k != "training_metrics"} | {
        "training_log_loss": metrics["log_loss_nats_per_action"]}, indent=2))


def validate() -> None:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for relative, expected in freeze["files"].items():
        if sha_file(ROOT / relative) != expected:
            raise RuntimeError(f"M1386 frozen input changed: {relative}")
    lock = json.loads(TRAIN_LOCK.read_text(encoding="utf-8-sig"))
    if lock["preregistration_sha256"] != sha_file(PREREG):
        raise RuntimeError("M1386 preregistration changed after training lock")
    if RESULT.exists():
        raise FileExistsError(RESULT)
    clusters, source_hash = collect(VALID_SOURCE, "M1372")
    smoke_seed, seeds = choose_clusters(clusters, "M1372", VALID_CLUSTERS)
    labels, audit = replay_cohort(clusters, seeds, "M1372")
    if len(seeds) != VALID_CLUSTERS:
        raise RuntimeError("M1386 validation cluster quota failed")
    metrics = model.score_rows(labels)
    chosen = lock["selected_model"]
    deltas = [metrics["per_cluster_log_loss"]["max_score"][seed]
              - metrics["per_cluster_log_loss"][chosen][seed]
              for seed in metrics["per_cluster_log_loss"]["max_score"]]
    values = np.asarray(deltas, dtype=np.float64)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = rng.choice(values, size=(20000, len(values)), replace=True).mean(axis=1)
    ci = [float(x) for x in np.percentile(boot, [2.5, 97.5])]
    mean = float(values.mean())
    result = {"experiment": "M1386", "stage": "heldout_validation_complete",
        "selected_training_model": chosen,
        "validation_clusters": len(seeds), "validation_actions": len(labels),
        "validation_metrics": {k:v for k,v in metrics.items() if k != "per_cluster_log_loss"},
        "replay_integrity": audit,
        "log_loss_reduction_candidate_minus_maxscore_nats_per_action": mean,
        "cluster_bootstrap_ci95": ci, "bootstrap_seed": BOOTSTRAP_SEED,
        "validation_source_sha256": source_hash,
        "train_source_sha256": lock["source_sha256"],
        "preregistration_sha256": lock["preregistration_sha256"],
        "advance": bool(mean >= .02 and ci[0] > 0)}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("smoke", "train", "validate"))
    stage = parser.parse_args().stage
    initialize()
    if stage == "smoke":
        smoke()
    elif stage == "train":
        train()
    else:
        validate()
