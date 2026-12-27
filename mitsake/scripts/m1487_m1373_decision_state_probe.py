"""EXPL-1487: frozen M1373 WDL model zero-shot probe on pre-move Macondo decision states."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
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
OUT = VAULT / "EXPL1487_decision_state_probe.json"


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
    expected = fit["models"]["candidate"]["sha256"]
    if sha256(MODEL) != expected:
        raise RuntimeError("model hash mismatch")
    path, panel = control_data("M1476")
    outcomes = {(int(g["seed"]), int(g["index"])): float(g["outcome_a"])
                for g in panel["games_detail"]}
    games = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") == "completed_decision":
                games[(int(r["seed"]), int(r["game_index"]))].append(r)

    rows = []
    errors = 0
    for (seed, gi), game_rows in games.items():
        outcome_a = outcomes.get((seed, gi))
        if outcome_a is None:
            errors += 1
            continue
        game_rows = sorted(game_rows, key=lambda r: int(r["turn_index"]))
        owner_abs = np.zeros(225, dtype=np.int16)
        prev_board = "." * 225
        for r in game_rows:
            board_before = "".join(str(x) for x in r["board_before"])
            board_after = "".join(str(x) for x in r["board_after"])
            if len(board_before) != 225 or len(board_after) != 225:
                errors += 1
                break
            if board_before != prev_board:
                errors += 1
            for pos, (old, new) in enumerate(zip(board_before, board_after)):
                if old == "." and new != ".":
                    owner_abs[pos] = int(r["player"]) + 1
                elif old != "." and old != new:
                    errors += 1
            prev_board = board_after
            if r.get("agent_id") != "search":
                continue
            pv = r.get("public_view_before")
            if not isinstance(pv, dict) or "rack" not in pv:
                errors += 1
                continue
            actor = int(r["player"])
            rack = [str(t).upper() for t in pv["rack"]]
            scores = [int(x) for x in r["scores_before"]]
            try:
                rack_counts, unseen_counts = base._rack_and_unseen(board_before, rack)
            except Exception:
                errors += 1
                continue
            owner_rel = np.where(owner_abs == actor + 1, 1,
                                 np.where(owner_abs == (1 - actor) + 1, 2, 0)).astype(np.int64)
            score_me, score_opp = scores[actor], scores[1 - actor]
            globe = np.asarray([
                (score_me - score_opp) / 500.0,
                score_me / 500.0,
                score_opp / 500.0,
                int(r["bag_count_before"]) / 100.0,
                board_before.count(".") / 225.0,
                int(r["turn_index"]) / 180.0,
                len(rack) / 7.0,
                sum(t in "AEIOU" for t in rack) / 7.0,
                rack.count("S") / 2.0,
                rack.count("?") / 2.0,
                1.0, 0.0, 0.0,
            ], dtype=np.float32)
            wdl = 2 if outcome_a == 1.0 else 1 if outcome_a == 0.5 else 0
            phase = ("0" if int(r["bag_count_before"]) == 0 else
                     "1-6" if int(r["bag_count_before"]) <= 6 else
                     "7-14" if int(r["bag_count_before"]) <= 14 else
                     "15-30" if int(r["bag_count_before"]) <= 30 else "31+")
            rows.append({
                "seed": seed, "game_index": gi,
                "turn_index": int(r["turn_index"]), "bag": int(r["bag_count_before"]),
                "phase": phase,
                "tile": base._board_ids(board_before),
                "owner": owner_rel,
                "premium": base.PREMIUMS_FLAT.copy(),
                "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
                "globals": globe,
                "wdl": wdl,
                "next_opp": np.zeros(225, dtype=np.float32),
                "next_self": np.zeros(225, dtype=np.float32),
                "opp_mask": 0.0, "self_mask": 0.0,
            })
    if errors:
        raise RuntimeError(f"state reconstruction errors: {errors}")
    model = outcome.OutcomeSpatialValueNet().cpu()
    state = torch.load(MODEL, map_location="cpu", weights_only=True)
    if state.get("supervision") not in ("candidate", "outcome"):
        raise RuntimeError("unexpected supervision")
    model.load_state_dict(state["state_dict"])
    model.eval()
    probs, labels = outcome.predict(model, rows)
    idx = np.arange(len(labels))
    losses = -np.log(np.clip(probs[idx, labels], 1e-8, 1.0))
    onehot = np.eye(3, dtype=np.float64)[labels]
    brier = np.sum((probs - onehot) ** 2, axis=1)
    counts = np.bincount(labels, minlength=3)
    prior = counts / len(labels)
    prior_probs = np.tile(prior, (len(labels), 1))
    prior_losses = -np.log(np.clip(prior_probs[idx, labels], 1e-8, 1.0))
    prior_brier = np.sum((prior_probs - onehot) ** 2, axis=1)

    def summarize(sel):
        if len(sel) == 0:
            return None
        ll = losses[sel]
        br = brier[sel]
        acc = np.mean(np.argmax(probs[sel], axis=1) == labels[sel])
        return {"rows": int(len(sel)), "logloss": float(np.mean(ll)),
                "accuracy": float(acc), "brier": float(np.mean(br))}

    all_idx = np.arange(len(labels))
    by_phase = {}
    for phase in ("0", "1-6", "7-14", "15-30", "31+"):
        sel = np.array([i for i, r in enumerate(rows) if r["phase"] == phase])
        by_phase[phase] = summarize(sel)
    result = {
        "exploration_id": "EXPL-1487",
        "research_stage": "exploration",
        "claim_scope": "exploratory_only",
        "privileged_information": False,
        "question": "Does the frozen M1373 candidate WDL model have zero-shot outcome signal on pre-move Macondo decision states (not only post-Search-action states)?",
        "diagnostic": "Retrospective zero-shot evaluation on M1476 control Search decisions using pre-move public board, current rack, public owner map, scores and bag; no retraining.",
        "model_sha256": sha256(MODEL),
        "input_turns_sha256": digest(path),
        "experiment": "EXPL-1487",
        "rows": len(rows),
        "games": len({(r["seed"], r["game_index"]) for r in rows}),
        "reconstruction_errors": errors,
        "metrics": {
            "mean_wdl_logloss": float(np.mean(losses)),
            "wdl_accuracy": float(np.mean(np.argmax(probs, axis=1) == labels)),
            "mean_brier": float(np.mean(brier)),
            "constant_prior_logloss": float(np.mean(prior_losses)),
            "constant_prior_brier": float(np.mean(prior_brier)),
            "class_counts_loss_draw_win": counts.tolist(),
            "mean_prob_loss_draw_win": [float(x) for x in probs.mean(axis=0)],
            "by_phase": by_phase,
        },
        "official_seeds_used": False,
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
