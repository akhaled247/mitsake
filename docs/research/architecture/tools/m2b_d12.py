"""M2b Step 0 D1+D2 diagnostics (train/val only; test split untouched except
reading already-published M2 stored aggregates for D1 reporting).

D1: M2 forensic/baseline/schema audit + unused-game count + rollout cost.
D2: nonlinear residual probe + within-position pairwise objective diagnostic
    on val vs linear/tuned baselines.
Records process_time core-seconds and wall-seconds. Budget: D1+D2 <= 0.6 core-h.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "docs" / "research" / "architecture" / "tools"))
import m2_train as M  # noqa: E402

ARCH = ROOT / "docs" / "research" / "architecture"
OUT = ARCH / "M2B_D12.json"
IDX = M.IDX


def _metrics(pred, Y, mask):
    ndcg, top1, nexcl = M._ndcg_top1(pred, Y, mask)
    m = mask > 0.5
    err = pred[m] - Y[m]
    regret = []
    for i in range(Y.shape[0]):
        mm = mask[i] > 0.5
        if mm.sum() == 0:
            continue
        pick = int(np.argmax(np.where(mm, pred[i], -np.inf)))
        regret.append(float(Y[i][mm].max() - Y[i][pick]))
    return {"ndcg5": ndcg, "top1": top1, "ndcg_excluded_idcg0": int(nexcl),
            "mae": float(np.mean(np.abs(err))), "rmse": float(np.sqrt(np.mean(err ** 2))),
            "mean_regret": float(np.mean(regret))}


def main() -> None:
    cpu0 = time.process_time(); wall0 = time.perf_counter()
    z = np.load(ARCH / "m1_labels.npz", allow_pickle=False)
    Xroot, Xact, Ymean, Ywin, Cmask = z["Xroot"], z["Xact"], z["Ymean"], z["Ywin"], z["Cmask"]
    split, gseed = z["split_code"], z["game_seed"]
    tr, va = split == 0, split == 1
    res = json.loads((ARCH / "M2_RESULTS.json").read_text(encoding="utf-8"))

    r_mean = np.array(res["standardization"]["root_mean"]); r_std = np.array(res["standardization"]["root_std"])
    a_mean = np.array(res["standardization"]["act_mean"]); a_std = np.array(res["standardization"]["act_std"])
    Sr = (Xroot - r_mean) / r_std
    Sa = (Xact - a_mean) / a_std

    def rows(pos_mask):
        idx = np.where(pos_mask)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        m = Cmask[idx].reshape(-1) > 0.5
        return S[m], A[m], Ymean[idx].reshape(-1)[m], Ywin[idx].reshape(-1)[m]

    Str, Atr, ytr, ywtr = rows(tr)
    w_s1 = M._fit_linear(Str, Atr, ytr, 10.0)

    def pred_linear_full(pos_mask, w):
        idx = np.where(pos_mask)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        return (M._design(S, A) @ w).reshape(len(idx), -1)

    def spsa_pred(pos_mask):
        w = np.array(res["spsa_tuned_weights"])
        idx = np.where(pos_mask)[0]
        F = np.stack([Xact[idx][:, :, IDX["equity/50"]], Xact[idx][:, :, IDX["score/50"]],
                      Xact[idx][:, :, IDX["leave_after/20"]], np.ones_like(Xact[idx][:, :, 0])], axis=2)
        return F @ w

    # --- D1: val metrics recomputed (train/val only) + stored test aggregates ---
    val_metrics = {
        "S1_linear_refit": _metrics(pred_linear_full(va, w_s1), Ymean[va], Cmask[va]),
        "tuned_spsa": _metrics(spsa_pred(va), Ymean[va], Cmask[va]),
        "static_equity": _metrics(Xact[va][:, :, IDX["equity/50"]], Ymean[va], Cmask[va]),
    }
    # S1 action-only ranking agreement (root features cancel within position)
    idxv = np.where(va)[0]
    p_full = pred_linear_full(va, w_s1)
    p_actonly = (Sa[va] @ w_s1[1 + Sr.shape[1]:])
    agree = float(np.mean([int(np.argmax(np.where(Cmask[va][i] > 0.5, p_full[i], -np.inf)))
                           == int(np.argmax(np.where(Cmask[va][i] > 0.5, p_actonly[i], -np.inf)))
                           for i in range(len(idxv))]))
    # bilinear contribution on val (stored val scores from M2 run)
    bilinear_gain = {
        "S2_minus_S1_val_ndcg": float(res["val_scores"]["S2"]["ndcg5"] - res["val_scores"]["S1"]["ndcg5"]),
        "S3_minus_S1_val_ndcg": float(res["val_scores"]["S3"]["ndcg5"] - res["val_scores"]["S1"]["ndcg5"]),
    }
    used_seeds = sorted({int(s) for s in gseed})
    all_seeds = set(range(1878000001, 1878020001))
    unused = sorted(all_seeds - set(used_seeds))
    test_seeds = sorted({int(s) for s in gseed[split == 2]})
    probe = json.loads((ARCH / "M1_ROLLOUT_PROBE.json").read_text(encoding="utf-8"))
    d1 = {
        "stored_M2_val_scores": res["val_scores"],
        "stored_M2_test": {k: res["test"][k] for k in
                           ("mae_selected", "ndcg_selected", "top1_selected", "ndcg_tuned", "top1_tuned", "brier_wh", "brier_baseline", "calibration_slope")},
        "recomputed_val_metrics": val_metrics,
        "S1_action_only_argmax_agreement_val": agree,
        "bilinear_contribution_val_ndcg": bilinear_gain,
        "wh_baseline_identification": (
            "WH baseline_wh = Newton logistic (L2=1.0) on classical subset raw features "
            "[equity/50, score/50, leave_after/20] + intercept, trained on train Ywin soft labels, "
            "Platt-scaled on val (same procedure as WH). WH itself is pooled (not within-position) "
            "linear logistic on standardized [root,action] with NO interactions; pure state features "
            "cancel within-position for ranking but WH is a probability head, so pooling is correct for Brier."
        ),
        "frozen_classical_ridge_subset": "[equity/50, score/50, leave_after/20, bias], ridge alpha=10 unpenalized bias (M2 addendum definition)",
        "unused_games": {"pool_total": 20000, "unique_labeled_games": len(used_seeds),
                         "unused_count": len(unused), "unused_disjoint_from_test_by_construction": True,
                         "test_games": len(test_seeds), "unused_seed_range": [unused[0], unused[-1]] if unused else None},
        "rollout_cost": {"probe_v2_finish_only_mean_ms": probe["finish_only"]["mean_ms"],
                         "probe_v2_construct_plus_finish_mean_ms": probe["construct_plus_finish"]["mean_ms"],
                         "generation_workers": 8,
                         "manifest_wall_s": 18946.9},
    }

    # --- D2a: nonlinear residual probe (random tanh features) on train -> val ---
    base_tr = M._pred_linear(w_s1, Str, Atr)
    resid_tr = ytr - base_tr
    Xtr_full = np.concatenate([Str, Atr], axis=1)
    rng = np.random.default_rng(1878200001)
    W_r = rng.normal(0, 1.0 / np.sqrt(Xtr_full.shape[1]), size=(Xtr_full.shape[1], 256))
    b_r = rng.normal(0, 0.1, size=256)
    Phi_tr = np.tanh(Xtr_full @ W_r + b_r)
    pen_r = np.ones(Phi_tr.shape[1] + 1); pen_r[0] = 0.0
    X_ridge = np.concatenate([np.ones((len(Phi_tr), 1)), Phi_tr], axis=1)
    w_res = M._ridge(X_ridge, resid_tr, 10.0, pen_r)

    def pred_nonlin(pos_mask):
        base = pred_linear_full(pos_mask, w_s1)
        idx = np.where(pos_mask)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        Phi = np.tanh(np.concatenate([S, A], axis=1) @ W_r + b_r)
        corr = (np.concatenate([np.ones((len(Phi), 1)), Phi], axis=1) @ w_res).reshape(len(idx), -1)
        return base + corr

    # --- D2b: within-position pairwise logistic on action-feature differences ---
    def pair_data(pos_mask, cap=200000):
        idx = np.where(pos_mask)[0]
        Xs, ys = [], []
        sti = 0
        for i in idx:
            m = np.where(Cmask[i] > 0.5)[0]
            if len(m) < 2:
                continue
            for a in range(len(m)):
                for b in range(a + 1, len(m)):
                    d = float(Ymean[i][m[a]] - Ymean[i][m[b]])
                    if d == 0:
                        continue
                    Xs.append(Sa[i][m[a]] - Sa[i][m[b]])
                    ys.append(1.0 if d > 0 else 0.0)
        X = np.asarray(Xs); y = np.asarray(ys)
        if len(y) > cap:
            sel = np.random.default_rng(1878200002).choice(len(y), cap, replace=False)
            X, y = X[sel], y[sel]
        return X, y

    Xp, yp = pair_data(tr)
    # pairwise logistic with intercept forced 0 (antisymmetric): fit via Newton on [da] without intercept col effect
    Xp1 = np.concatenate([Xp, np.zeros((len(Xp), 1))], axis=1)  # dummy intercept col (penalized out below)
    w_pair, conv_pair = M._newton_logistic(Xp1, yp, lam=1.0)
    w_pair = w_pair[:-1]

    def pred_pair(pos_mask):
        idx = np.where(pos_mask)[0]
        return (Sa[idx] @ w_pair)

    # WH ranking on val (stored weights, standardized [1,root,act])
    w_wh = np.array(res["win_head_weights"])
    def pred_wh(pos_mask):
        idx = np.where(pos_mask)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        return (M._design(S, A) @ w_wh).reshape(len(idx), -1)

    d2 = {
        "nonlinear_residual_random_tanh256": {**_metrics(pred_nonlin(va), Ymean[va], Cmask[va]),
                                              "model": "S1 linear + tanh random-projection residual ridge alpha=10 (seed 1878200001)"},
        "pairwise_logistic_da": {**_metrics(pred_pair(va), Ymean[va], Cmask[va]),
                                 "converged": conv_pair},
        "WH_ranking_val": _metrics(pred_wh(va), Ymean[va], Cmask[va]),
        "linear_S1_val_refit": val_metrics["S1_linear_refit"],
        "tuned_classical_val": val_metrics["tuned_spsa"],
    }
    # paired regret deltas vs tuned on val with game-clustered CI
    def regret_arr(pred):
        idxv = np.where(va)[0]
        out = []
        for k, i in enumerate(idxv):
            m = Cmask[i] > 0.5
            pick = int(np.argmax(np.where(m, pred[k], -np.inf)))
            out.append(float(Ymean[i][m].max() - Ymean[i][pick]))
        return np.asarray(out)

    reg_tun = regret_arr(spsa_pred(va))

    def _cluster_ci(dvals):
        seeds_va = gseed[va]
        uniq, inv = np.unique(seeds_va, return_inverse=True)
        agg = np.bincount(inv, weights=dvals, minlength=len(uniq))
        cnt = np.bincount(inv, minlength=len(uniq)).astype(float)
        rng = np.random.default_rng(1878200003)
        idxs = rng.integers(0, len(uniq), size=(2000, len(uniq)))
        means = agg[idxs].sum(axis=1) / cnt[idxs].sum(axis=1)
        return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]

    for name, pred in (("nonlinear", pred_nonlin(va)), ("pairwise", pred_pair(va)), ("linear_S1", pred_linear_full(va, w_s1))):
        d = reg_tun - regret_arr(pred)  # positive = model better (lower regret)
        d2[f"regret_gain_vs_tuned_{name}"] = {"mean": float(np.mean(d)), "cluster_ci95": _cluster_ci(d)}

    out = {
        "schema": "mitsake-m2b-d12/v1",
        "cpu_seconds_process_time": float(time.process_time() - cpu0),
        "wall_seconds": float(time.perf_counter() - wall0),
        "D1": d1, "D2": d2,
    }
    (ARCH / "M2B_D12.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("D1",)}, indent=2))
    print("D1 unused:", d1["unused_games"], "bilinear:", bilinear_gain, "S1 agree:", agree)


if __name__ == "__main__":
    main()
