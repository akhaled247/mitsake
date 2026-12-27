"""M1486: zero-shot M1373 WDL model validation on M1476 Macondo control states."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "training"),
                str(ROOT / "docs" / "research" / "discovery" / "tools")]
import m1243_spatial_value as base  # noqa: E402
import m1373_spatial_outcome as outcome  # noqa: E402
from plateau_references import control_data, digest, load  # noqa: E402

MODEL = VAULT / "M1373_models" / "candidate.pt"
FIT = VAULT / "M1373_models" / "fit.json"
OUT = VAULT / "M1486_zero_shot_validation.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    fit = load(FIT)
    expected_model = fit["models"]["candidate"]["sha256"]
    actual_model = sha256(MODEL)
    if actual_model != expected_model:
        raise RuntimeError("frozen M1373 model hash mismatch")
    path, panel = control_data("M1476")
    outcomes = {(int(g["seed"]), int(g["index"])): float(g["outcome_a"])
                for g in panel["games_detail"]}
    rows_by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") != "completed_decision":
                continue
            rows_by_game[(int(r["seed"]), int(r["game_index"]))].append(r)

    feature_rows = []
    skipped_no_next = 0
    skipped_game_missing = 0
    owner_update_errors = 0
    total_search = 0
    for (seed, gi), game_rows in rows_by_game.items():
        key = (seed, gi)
        if key not in outcomes:
            skipped_game_missing += 1
            continue
        # owner map relative to absolute player (1 for player0, 2 for player1)
        owner_abs = np.zeros(225, dtype=np.int16)
        prev_board = "." * 225
        game_rows = sorted(game_rows, key=lambda r: int(r["turn_index"]))
        for idx, r in enumerate(game_rows):
            board_before = "".join(str(x) for x in r["board_before"])
            board_after = "".join(str(x) for x in r["board_after"])
            if len(board_before) != 225 or len(board_after) != 225:
                owner_update_errors += 1
                continue
            if board_before != prev_board:
                owner_update_errors += 1
            for pos, (old, new) in enumerate(zip(board_before, board_after)):
                if old == "." and new != ".":
                    owner_abs[pos] = int(r["player"]) + 1
                elif old != "." and new != old:
                    owner_update_errors += 1
            prev_board = board_after
            if r.get("agent_id") != "search":
                continue
            total_search += 1
            next_row = next((game_rows[j] for j in range(idx + 1, len(game_rows))
                             if game_rows[j].get("agent_id") == "search"), None)
            if next_row is None:
                skipped_no_next += 1
                continue
            pv = next_row.get("public_view_before")
            if not isinstance(pv, dict) or "rack" not in pv:
                skipped_no_next += 1
                continue
            rack = [str(t).upper() for t in pv["rack"]]
            actor = int(r["player"])
            scores = [int(x) for x in r["scores_after"]]
            try:
                rack_counts, unseen_counts = base._rack_and_unseen(board_after, rack)
            except Exception:
                owner_update_errors += 1
                continue
            owner_rel = np.where(owner_abs == actor + 1, 1,
                                 np.where(owner_abs == (1 - actor) + 1, 2, 0)).astype(np.int64)
            score_me, score_opp = scores[actor], scores[1 - actor]
            kind = str(r.get("move_kind", "play"))
            globe = np.asarray([
                (score_me - score_opp) / 500.0,
                score_me / 500.0,
                score_opp / 500.0,
                int(r["bag_count_after"]) / 100.0,
                board_after.count(".") / 225.0,
                int(r["turn_index"]) / 180.0,
                len(rack) / 7.0,
                sum(t in "AEIOU" for t in rack) / 7.0,
                rack.count("S") / 2.0,
                rack.count("?") / 2.0,
                float(kind == "play"), float(kind == "exchange"), float(kind == "pass"),
            ], dtype=np.float32)
            out_a = outcomes[key]
            wdl = 2 if out_a == 1.0 else 1 if out_a == 0.5 else 0
            feature_rows.append({
                "seed": seed, "game_index": gi, "turn_index": int(r["turn_index"]),
                "tile": base._board_ids(board_after),
                "owner": owner_rel,
                "premium": base.PREMIUMS_FLAT.copy(),
                "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
                "globals": globe,
                "wdl": wdl,
                "next_opp": np.zeros(225, dtype=np.float32),
                "next_self": np.zeros(225, dtype=np.float32),
                "opp_mask": 0.0, "self_mask": 0.0,
            })

    if owner_update_errors or skipped_game_missing:
        raise RuntimeError(f"state reconstruction errors: owner={owner_update_errors}, missing_game={skipped_game_missing}")
    if not feature_rows:
        raise RuntimeError("no feature rows")
    model = outcome.OutcomeSpatialValueNet().cpu()
    state = torch.load(MODEL, map_location="cpu", weights_only=True)
    if state.get("supervision") not in ("candidate", "outcome"):
        raise RuntimeError("unexpected M1373 model supervision")
    model.load_state_dict(state["state_dict"])
    model.eval()
    probs, labels = outcome.predict(model, feature_rows)
    idx = np.arange(len(labels))
    losses = -np.log(np.clip(probs[idx, labels], 1e-8, 1.0))
    onehot = np.eye(3, dtype=np.float64)[labels]
    brier = np.sum((probs - onehot) ** 2, axis=1)
    class_counts = np.bincount(labels, minlength=3)
    prior = class_counts / len(labels)
    prior_probs = np.tile(prior, (len(labels), 1))
    prior_losses = -np.log(np.clip(prior_probs[idx, labels], 1e-8, 1.0))
    prior_brier = np.sum((prior_probs - onehot) ** 2, axis=1)
    by_game = defaultdict(list)
    for i, row in enumerate(feature_rows):
        by_game[(row["seed"], row["game_index"])].append(i)
    game_loss = [statistics_mean(losses[inds]) for inds in by_game.values()]
    game_brier = [statistics_mean(brier[inds]) for inds in by_game.values()]

    def mean(xs):
        return float(np.mean(xs)) if len(xs) else 0.0

    result = {
        "experiment": "M1486",
        "stage": "retrospective_zero_shot_validation",
        "model": "M1373_models/candidate.pt",
        "model_sha256": actual_model,
        "input_turns_sha256": digest(path),
        "panel_games": len(outcomes),
        "total_search_decisions": total_search,
        "eligible_rows": len(feature_rows),
        "skipped_no_next_search": skipped_no_next,
        "skipped_missing_game": skipped_game_missing,
        "owner_update_errors": owner_update_errors,
        "metrics": {
            "mean_wdl_logloss": mean(losses),
            "wdl_accuracy": float(np.mean(np.argmax(probs, axis=1) == labels)),
            "mean_brier": mean(brier),
            "class_counts_loss_draw_win": class_counts.tolist(),
            "constant_prior_logloss": mean(prior_losses),
            "constant_prior_brier": mean(prior_brier),
            "mean_prob_loss_draw_win": [float(x) for x in probs.mean(axis=0)],
            "per_game_mean_logloss": mean(game_loss),
            "per_game_mean_brier": mean(game_brier),
            "games_with_rows": len(by_game),
        },
        "gate": {
            "logloss_below_0_60": mean(losses) < 0.60,
            "accuracy_above_0_65": float(np.mean(np.argmax(probs, axis=1) == labels)) > 0.65,
            "brier_below_0_22": mean(brier) < 0.22,
        },
        "official_seeds_used": False,
        "strength_inference_permitted": False,
    }
    result["advance_to_evaluator_component_consideration"] = all(result["gate"].values())
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["advance_to_evaluator_component_consideration"] else 1


def statistics_mean(values):
    return float(np.mean(values)) if len(values) else 0.0


if __name__ == "__main__":
    raise SystemExit(main())
