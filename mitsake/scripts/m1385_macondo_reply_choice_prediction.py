"""M1385: cross-panel predictive test of simple Macondo reply models."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1381_empirical_wdl_objective as frozen  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.native_bridge import native_list_plays, native_topk_static_equity  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRAIN_SOURCE = EXP / "M1350_main_control_turns.jsonl"
VALID_SOURCE = EXP / "M1372_main.turns.jsonl"
PREREG = EXP / "M1385_macondo_reply_choice_prediction_preregistration.md"
FREEZE = EXP / "M1385_source_freeze.json"
TRAIN_LOCK = EXP / "M1385_train_lock.json"
RESULT = EXP / "M1385_validation.json"
BOOTSTRAP_SEED = 138550001
PER_CLUSTER = 16
VALID_CLUSTERS = 48
EPSILON = 0.02
MODELS = ("max_score", "max_equity", "level5_mix")
LEXICON: Lexicon | None = None


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def stable(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def move_id(move: dict | object) -> str:
    if isinstance(move, dict):
        kind = move.get("kind")
        raw = move.get("placements", [])
        placements = sorted((int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"]))
                            for p in raw)
        exchange = sorted(str(x) for x in move.get("exchange", []))
    else:
        kind = move.kind
        placements = sorted((int(p.row), int(p.col), str(p.letter), bool(p.is_blank))
                            for p in move.placements)
        exchange = sorted(str(x) for x in move.exchange)
    return stable({"kind": kind, "placements": placements, "exchange": exchange})


def parse_arm(path: Path, dataset: str) -> tuple[dict[int, list[dict]], str]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    with path.open(encoding="utf-8") as source:
        for line in source:
            raw = json.loads(line)
            if (raw.get("event_type") != "completed_decision"
                    or raw.get("agent_id") != "macondo-zig-auto"):
                continue
            public = raw.get("public_view_before")
            action = raw.get("move_before")
            if not isinstance(public, dict) or not isinstance(action, dict) or action.get("kind") != "play":
                continue
            if int(raw.get("player", -1)) != int(public.get("player", -2)):
                raise ValueError("Macondo actor/public rack mismatch")
            forbidden = {"opponent_rack", "opponent_tiles", "hidden_rack", "actual_rack",
                         "ordered_bag", "bag_order", "final_scores", "outcome", "winner"}
            if forbidden.intersection(public):
                raise ValueError("hidden/outcome field found in public view")
            seed, turn = int(raw["seed"]), int(raw["turn_index"])
            row = {"dataset": dataset, "seed": seed, "turn": turn,
                   "public_view": serialize_view(deserialize_view(public, LEXICON)),
                   "action_id": move_id(action)}
            grouped[seed].append(row)
    return grouped, file_sha(path)


def select_rows(grouped: dict[int, list[dict]], dataset: str,
                wanted_clusters: int | None = None) -> list[dict]:
    seeds = sorted(grouped, key=lambda s: hashlib.sha256(f"M1385|cluster|{dataset}|{s}".encode()).hexdigest())
    if wanted_clusters is not None:
        seeds = seeds[:wanted_clusters]
    selected = []
    for seed in seeds:
        rows = sorted(grouped[seed], key=lambda r: hashlib.sha256(
            f"M1385|decision|{dataset}|{seed}|{r['turn']}".encode()).hexdigest())[:PER_CLUSTER]
        selected.extend(rows)
    return selected


def policy_losses(row: dict) -> dict[str, tuple[float, bool, bool]]:
    if LEXICON is None:
        raise RuntimeError("lexicon not loaded")
    view = deserialize_view(row["public_view"], LEXICON)
    legal = native_list_plays(view.board, view.rack, view.lexicon)
    if not legal:
        raise ValueError("recorded Macondo play state has no legal native play")
    n = len(legal)
    actual = row["action_id"]
    max_score = max(int(move.score) for move in legal)
    max_score_ids = {move_id(move) for move in legal if int(move.score) == max_score}
    equity = native_topk_static_equity(view.board, view.rack, view.lexicon, k=7)
    eq_ids = [move_id(move) for _, move in equity]
    top_equity = float(equity[0][0])
    max_eq_ids = {move_id(move) for value, move in equity if abs(float(value) - top_equity) <= 1e-9}
    top3 = eq_ids[:3]
    weights = ([0.5, 0.3, 0.2][:len(top3)])
    total = sum(weights)
    weights = [x / total for x in weights] if total else []
    base_probs = {
        "max_score": (1.0 / len(max_score_ids) if actual in max_score_ids else 0.0),
        "max_equity": (1.0 / len(max_eq_ids) if actual in max_eq_ids else 0.0),
        "level5_mix": (weights[top3.index(actual)] if actual in top3 else 0.0),
    }
    epsilon_per = EPSILON / n
    out = {}
    for model in MODELS:
        prob = (1.0 - EPSILON) * base_probs[model] + epsilon_per
        out[model] = (-math.log(prob), actual in (max_score_ids if model == "max_score"
                  else max_eq_ids if model == "max_equity" else set(top3)), actual in top3)
    return out


def score_rows(rows: list[dict]) -> dict:
    loss_by_cluster: dict[int, dict[str, list[float]]] = defaultdict(lambda: {m: [] for m in MODELS})
    top1 = {m: 0 for m in MODELS}
    top3_hits = 0
    by_dataset: dict[str, int] = defaultdict(int)
    for row in rows:
        metrics = policy_losses(row)
        seed = int(row["seed"])
        by_dataset[row["dataset"]] += 1
        top3_hits += int(metrics["max_equity"][2])
        for model in MODELS:
            loss, hit, _ = metrics[model]
            loss_by_cluster[seed][model].append(loss)
            top1[model] += int(hit)
    cluster_means = {model: {seed: float(np.mean(vals[model]))
                      for seed, vals in loss_by_cluster.items()}
                     for model in MODELS}
    means = {model: float(np.mean(list(cluster_means[model].values()))) for model in MODELS}
    return {"actions": len(rows), "clusters": len(loss_by_cluster),
            "log_loss_nats_per_action": means,
            "top1_or_policy_support_rate": {m: top1[m] / len(rows) for m in MODELS},
            "equity_top3_coverage": top3_hits / len(rows),
            "per_cluster_log_loss": cluster_means,
            "actions_by_dataset": dict(by_dataset)}


def initialize() -> None:
    global LEXICON
    frozen.load_freeze(require_model=False)
    lex_path = default_lexicon_path()
    LEXICON = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)


def train() -> None:
    if TRAIN_LOCK.exists() or RESULT.exists():
        raise FileExistsError("M1385 outputs already exist")
    grouped, source_hash = parse_arm(TRAIN_SOURCE, "M1350")
    rows = select_rows(grouped, "M1350")
    if len(grouped) < 24 or len(rows) < 24 * 8:
        raise RuntimeError("M1385 training data infeasible")
    metrics = score_rows(rows)
    alternatives = ("max_equity", "level5_mix")
    chosen = min(alternatives, key=lambda model: (metrics["log_loss_nats_per_action"][model], alternatives.index(model)))
    result = {"experiment": "M1385", "stage": "training_model_locked",
        "preregistration_sha256": file_sha(PREREG), "m1350_source_sha256": source_hash,
        "selected_model": chosen, "epsilon_uniform": EPSILON,
        "training_cluster_count": len(grouped), "training_metrics": metrics}
    TRAIN_LOCK.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "training_metrics"} | {
        "training_log_loss": metrics["log_loss_nats_per_action"]}, indent=2))


def validate() -> None:
    lock = json.loads(TRAIN_LOCK.read_text(encoding="utf-8-sig"))
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    for rel, expected in freeze["files"].items():
        if file_sha(ROOT / rel) != expected:
            raise RuntimeError(f"M1385 frozen source changed: {rel}")
    if lock["preregistration_sha256"] != file_sha(PREREG):
        raise RuntimeError("M1385 preregistration changed after training lock")
    if RESULT.exists():
        raise FileExistsError(RESULT)
    grouped, source_hash = parse_arm(VALID_SOURCE, "M1372")
    rows = select_rows(grouped, "M1372", VALID_CLUSTERS)
    if len(grouped) < VALID_CLUSTERS or len({r["seed"] for r in rows}) != VALID_CLUSTERS:
        raise RuntimeError("M1385 validation cluster quota infeasible")
    metrics = score_rows(rows)
    chosen = lock["selected_model"]
    deltas = [metrics["per_cluster_log_loss"]["max_score"][seed]
              - metrics["per_cluster_log_loss"][chosen][seed]
              for seed in metrics["per_cluster_log_loss"]["max_score"]]
    arr = np.asarray(deltas, dtype=np.float64)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boots = rng.choice(arr, size=(20000, len(arr)), replace=True).mean(axis=1)
    ci = [float(x) for x in np.percentile(boots, [2.5, 97.5])]
    mean = float(arr.mean())
    result = {"experiment": "M1385", "stage": "heldout_validation_complete",
        "selected_training_model": chosen, "train_source_sha256": lock["m1350_source_sha256"],
        "validation_source_sha256": source_hash,
        "preregistration_sha256": lock["preregistration_sha256"],
        "validation_metrics": {k:v for k,v in metrics.items() if k != "per_cluster_log_loss"},
        "candidate_minus_maxscore_logloss_reduction_nats_per_action": mean,
        "cluster_bootstrap_ci95": ci, "bootstrap_seed": BOOTSTRAP_SEED,
        "advance": bool(mean >= 0.02 and ci[0] > 0)}
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", required=True, choices=("train", "validate"))
    args = parser.parse_args()
    initialize()
    train() if args.stage == "train" else validate()
