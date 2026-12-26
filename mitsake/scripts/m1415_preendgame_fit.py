"""Richer ridge fit for a bag-1-12 pre-endgame adjustment from M1373 logs."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(r"C:\GitHub\scrabble")
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts"), str(ROOT / "training")]
from scrabble_engine.tiles import LETTER_VALUES
from scrabble_engine.klv2_reader import klv2_leave
from m1122_leaf_model import features as leaf_features


def rows_from(path: Path):
    out = []
    with path.open(encoding="utf-8") as f:
        json.loads(next(f))
        for line in f:
            if not line.strip():
                continue
            g = json.loads(line)
            prev_rack = 7
            for row in g["rows"]:
                leave = [str(x).upper() for x in row.get("leave", [])]
                rack_after = [str(x).upper() for x in row.get("rack", [])]
                tiles_played = prev_rack - len(leave)
                bag_after = int(row.get("bag", 0))
                bag_before = bag_after + tiles_played if bag_after > 0 else len(rack_after) - len(leave)
                idx = bag_before - tiles_played + 7
                prev_rack = len(rack_after)
                if not (row.get("kind") == "play" and bag_before > 0 and 0 <= idx <= 12):
                    continue
                scores = row["scores"]; actor = int(row["actor"])
                leave_face = sum(LETTER_VALUES.get(ch, 0) for ch in leave if ch in LETTER_VALUES)
                klv = klv2_leave(leave, lexicon_name="NWL23")
                if klv is None: klv = 0.0
                x = leaf_features(row)
                scal = np.asarray([
                    (scores[actor] - scores[1-actor]) / 100.0,
                    float(row.get("move_score", 0)) / 50.0,
                    len(leave) / 7.0, leave_face / 50.0, float(klv) / 20.0,
                    float(row.get("move_score", 0) >= 50),
                    bag_after / 12.0, tiles_played / 7.0,
                    float(row.get("ply", 0)) / 40.0,
                ], dtype=np.float32)
                out.append({"seed": int(g["seed"]), "idx": int(idx), "residual": float(row["residual"]),
                            "base": np.concatenate([x, scal]).astype(np.float32)})
    return out


def design(rows, with_idx=False):
    Xs = [np.stack([r["base"] for r in rows])]
    if with_idx:
        one = np.zeros((len(rows), 13), dtype=np.float32)
        for i, r in enumerate(rows): one[i, r["idx"]] = 1.0
        Xs.append(one)
    return np.concatenate(Xs, axis=1).astype(np.float64)


def fit_predict(Xtr, ytr, Xva, lam):
    mean = Xtr.mean(0); scale = Xtr.std(0); scale[scale < 1e-8] = 1.0
    Ztr = (Xtr - mean) / scale; Zva = (Xva - mean) / scale
    # bias unpenalized
    Ztr1 = np.column_stack([np.ones(len(Ztr)), Ztr])
    Zva1 = np.column_stack([np.ones(len(Zva)), Zva])
    A = Ztr1.T @ Ztr1
    A[1:, 1:] += lam * np.eye(Ztr1.shape[1] - 1)
    w = np.linalg.solve(A, Ztr1.T @ ytr)
    pred = Zva1 @ w
    return pred, w, mean, scale


def main():
    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    tr = rows_from(exp / "M1373_train.jsonl"); va = rows_from(exp / "M1373_validation.jsonl")
    print("rows", len(tr), len(va), "dim", len(tr[0]["base"]))
    ytr = np.asarray([r["residual"] for r in tr], dtype=np.float64)
    yva = np.asarray([r["residual"] for r in va], dtype=np.float64)
    base_tr = design(tr, False); base_va = design(va, False)
    full_tr = design(tr, True); full_va = design(va, True)
    for lam in (50.0, 500.0):
        pb, _, _, _ = fit_predict(base_tr, ytr, base_va, lam)
        pf, w, mean, scale = fit_predict(full_tr, ytr, full_va, lam)
        print("lam", lam, "base mae", round(float(np.mean(np.abs(pb - yva))), 4),
              "rmse", round(float(np.sqrt(np.mean((pb - yva) ** 2))), 4),
              "| full mae", round(float(np.mean(np.abs(pf - yva))), 4),
              "rmse", round(float(np.sqrt(np.mean((pf - yva) ** 2))), 4))
        # raw idx effects = w / scale (standardized feature is (x-mean)/scale)
        raw = w[1:] / scale
        d = len(base_tr[0])
        print("  idx raw effects", [round(float(raw[d + k]), 3) for k in range(13)])


if __name__ == "__main__":
    main()
