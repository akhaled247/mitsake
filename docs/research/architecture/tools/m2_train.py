"""M2 training/evaluation per NEURAL_RESET_M2_PREREG_2026-12-31.md.

Sweeps S1 (linear ridge), S2/S3 (bilinear ALS r=8/16), WH (Newton
soft-label logistic on Ywin + Platt-on-val; always evaluated).
Baselines: static-equity top-1 (default heuristic), SPSA-tuned classical
shortlist weights on train NDCG, train-mean. Margin sweep selected on
val NDCG@5 only; test touched once for the selected sweep + WH +
baselines. Gate metrics with game_seed-clustered bootstrap CIs.
CPU time (process_time) and wall time both recorded.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
ARCH = ROOT / "docs" / "research" / "architecture"
NPZ = ARCH / "m1_labels.npz"
OUT = ARCH / "M2_RESULTS.json"
BOOT_SEED = 1878100001
SPSA_SEED = 1878100002
IDX = {"equity/50": 3, "score/50": 4, "leave_after/20": 8}


def _ridge(X, y, alpha, penalize):
    d = X.shape[1]
    A = X.T @ X + alpha * np.diag(penalize)
    return np.linalg.solve(A, X.T @ y)


def _design(S, A):
    n = S.shape[0]
    return np.concatenate([np.ones((n, 1)), S, A], axis=1)


def _fit_linear(S, A, y, alpha=10.0):
    X = _design(S, A)
    pen = np.ones(X.shape[1]); pen[0] = 0.0
    return _ridge(X, y, alpha, pen)


def _pred_linear(w, S, A):
    return _design(S, A) @ w


def _fit_bilinear(S, A, y, r, alpha, iters=20):
    ds, da = S.shape[1], A.shape[1]
    rng = np.random.default_rng(1878100003)
    U = rng.normal(0, 0.01, size=(ds, r))
    V = rng.normal(0, 0.01, size=(da, r))
    w = np.zeros(1 + ds + da)
    for _ in range(iters):
        # given V: features [1, s, a, kron(V^T a, s)] -> solve [b, wr, wa, vec(U)]
        Z = A @ V  # (n, r)
        inter = (Z[:, None, :] * S[:, :, None]).reshape(len(S), -1)
        X = np.concatenate([np.ones((len(S), 1)), S, A, inter], axis=1)
        pen = np.ones(X.shape[1]); pen[0] = 0.0
        sol = _ridge(X, y, alpha, pen)
        w = sol[: 1 + ds + da]
        U = sol[1 + ds + da:].reshape(ds, r)
        # given U: features [1, s, a, kron(U^T s, a)] -> solve [b, wr, wa, vec(V)]
        T = S @ U
        inter2 = (T[:, None, :] * A[:, :, None]).reshape(len(S), -1)
        # vec convention: inter2 columns ordered (t_j * a_i) -> reshape (r, da) then T
        X2 = np.concatenate([np.ones((len(S), 1)), S, A, inter2], axis=1)
        pen2 = np.ones(X2.shape[1]); pen2[0] = 0.0
        sol2 = _ridge(X2, y, alpha, pen2)
        w = sol2[: 1 + ds + da]
        V = sol2[1 + ds + da:].reshape(da, r)
    return {"w": w, "U": U, "V": V, "r": r}


def _pred_bilinear(model, S, A):
    w, U, V = model["w"], model["U"], model["V"]
    lin = _design(S, A) @ w
    inter = np.einsum("ij,jk,ik->i", S, U @ V.T, A)
    return lin + inter


def _newton_logistic(X, y, lam=1.0, iters=60, tol=1e-9):
    n, d = X.shape
    w = np.zeros(d)
    pen = np.ones(d); pen[0] = 0.0
    for it in range(iters):
        z = np.clip(X @ w, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        g = X.T @ (p - y) / n + lam * pen * w / n
        Wd = p * (1.0 - p)
        H = (X.T * Wd) @ X / n + np.diag(lam * pen / n)
        step = np.linalg.solve(H, g)
        w = w - step
        if np.max(np.abs(step)) < tol:
            break
    z = np.clip(X @ w, -30, 30)
    p = 1.0 / (1.0 + np.exp(-z))
    grad_norm = float(np.max(np.abs(X.T @ (p - y) / n + lam * pen * w / n)))
    return w, {"iterations": it + 1, "grad_norm": grad_norm}


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


def _ndcg_top1(pred, Y, mask):
    """pred/Y/mask: (n,K). Returns (ndcg@5 mean, top1 acc, n_idcg0)."""
    ndcgs, tops = [], 0
    n_idcg0 = 0
    for i in range(Y.shape[0]):
        m = mask[i] > 0.5
        if m.sum() == 0:
            continue
        gains = np.clip(Y[i][m] - Y[i][m].min(), 0.0, None)
        order = np.argsort(-pred[i][m], kind="stable")
        g5 = gains[order][:5]; dcg = float(np.sum(g5 / np.log2(np.arange(2, 2 + len(g5)))))
        ig = np.sort(gains)[::-1][:5]; ideal = float(np.sum(ig / np.log2(np.arange(2, 2 + len(ig)))))
        if ideal <= 0:
            n_idcg0 += 1
            continue
        ndcgs.append(dcg / ideal)
        tops += int(order[0] == int(np.argmax(Y[i][m])))
    return (float(np.mean(ndcgs)) if ndcgs else 0.0,
            float(tops / len(ndcgs)) if ndcgs else 0.0, n_idcg0)


def _per_position_metrics(pred, Y, mask):
    """Per-position sums for clustered bootstrap: mae_sum, se_sum, cnt, top1_hit, ndcg_sum, ndcg_cnt, brier handled separately."""
    n = Y.shape[0]
    mae = np.zeros(n); se = np.zeros(n); cnt = np.zeros(n)
    hits = np.zeros(n); ndcg_sum = np.zeros(n); ndcg_cnt = np.zeros(n)
    for i in range(n):
        m = mask[i] > 0.5
        if m.sum() == 0:
            continue
        err = pred[i][m] - Y[i][m]
        mae[i] = np.sum(np.abs(err)); se[i] = np.sum(err ** 2); cnt[i] = m.sum()
        gains = np.clip(Y[i][m] - Y[i][m].min(), 0.0, None)
        order = np.argsort(-pred[i][m], kind="stable")
        g5 = gains[order][:5]; dcg = float(np.sum(g5 / np.log2(np.arange(2, 2 + len(g5)))))
        ig = np.sort(gains)[::-1][:5]; ideal = float(np.sum(ig / np.log2(np.arange(2, 2 + len(ig)))))
        if ideal > 0:
            ndcg_sum[i] = dcg / ideal; ndcg_cnt[i] = 1.0
            hits[i] = 1.0 if order[0] == int(np.argmax(Y[i][m])) else 0.0
    return {"mae": mae, "se": se, "cnt": cnt, "hits": hits, "ndcg_sum": ndcg_sum, "ndcg_cnt": ndcg_cnt}


def _cluster_boot(per_pos_by_seed, seed_values, n_boot=20000, seed=BOOT_SEED):
    """per_pos_by_seed: dict metric -> per-position array; seed_values: game_seed per position."""
    uniq, inv = np.unique(seed_values, return_inverse=True)
    keys = list(per_pos_by_seed.keys())
    agg = {}
    for k in keys:
        agg[k] = np.bincount(inv, weights=per_pos_by_seed[k], minlength=len(uniq))
    rng = np.random.default_rng(seed)
    out = {k: [] for k in keys}
    B = 2000
    for _ in range(n_boot // B):
        idx = rng.integers(0, len(uniq), size=(B, len(uniq)))
        for k in keys:
            out[k].append(agg[k][idx].sum(axis=1))
    return {k: np.concatenate(v) for k, v in out.items()}


def main() -> None:
    wall0 = time.perf_counter()
    cpu0 = time.process_time()
    z = np.load(NPZ, allow_pickle=False)
    Xroot, Xact, Ymean, Ywin, Cmask = z["Xroot"], z["Xact"], z["Ymean"], z["Ywin"], z["Cmask"]
    split, gseed = z["split_code"], z["game_seed"]
    tr = split == 0; va = split == 1; te = split == 2
    n_pos = len(Ymean)

    # standardization from train only
    r_mean, r_std = Xroot[tr].mean(0), Xroot[tr].std(0) + 1e-9
    flat_tr = Xact[tr][Cmask[tr] > 0.5]
    a_mean, a_std = flat_tr.mean(0), flat_tr.std(0) + 1e-9
    Sr = (Xroot - r_mean) / r_std
    Sa = (Xact - a_mean) / a_std

    def rows(mask_pos):
        idx = np.where(mask_pos)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        m = Cmask[idx].reshape(-1) > 0.5
        return S[m], A[m], Ymean[idx].reshape(-1)[m], Ywin[idx].reshape(-1)[m], idx

    Str, Atr, ytr, ywtr, _ = rows(tr)
    Sva, Ava, yva, _, _ = rows(va)

    def pred_all(model_kind, model, pos_mask):
        idx = np.where(pos_mask)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        if model_kind == "linear":
            p = _pred_linear(model, S, A)
        else:
            p = _pred_bilinear(model, S, A)
        return p.reshape(len(idx), -1)

    # --- sweeps S1-S3 on val selection ---
    fits = {}
    fits["S1"] = ("linear", _fit_linear(Str, Atr, ytr, 10.0))
    fits["S2"] = ("bilinear", _fit_bilinear(Str, Atr, ytr, r=8, alpha=10.0))
    fits["S3"] = ("bilinear", _fit_bilinear(Str, Atr, ytr, r=16, alpha=30.0))
    val_scores = {}
    for name, (kind, model) in fits.items():
        pv = pred_all(kind, model, va)
        ndcg, top1, _ = _ndcg_top1(pv, Ymean[va], Cmask[va])
        val_scores[name] = {"ndcg5": ndcg, "top1": top1}
    selected = max(val_scores, key=lambda k: (val_scores[k]["ndcg5"], val_scores[k]["top1"], -int(k[1:])))
    # tie-break: higher NDCG, then higher top1, then lower index -> max with -index works via tuple above (negated)
    sel_kind, sel_model = fits[selected]

    # --- SPSA tuned classical baseline on TRAIN NDCG (raw features) ---
    def spsa_scores(w, pos_mask):
        idx = np.where(pos_mask)[0]
        F = np.stack([Xact[idx][:, :, IDX["equity/50"]], Xact[idx][:, :, IDX["score/50"]],
                      Xact[idx][:, :, IDX["leave_after/20"]], np.ones_like(Xact[idx][:, :, 0])], axis=2)
        return F @ w

    def train_ndcg(w):
        return _ndcg_top1(spsa_scores(w, tr), Ymean[tr], Cmask[tr])[0]

    rng = np.random.default_rng(SPSA_SEED)
    w_spsa = np.array([1.0, 0.0, 0.0, 0.0])
    for k in range(200):
        ck = 0.05 / (1 + k) ** 0.101
        ak = 0.10 / (1 + k + 20) ** 0.602
        delta = rng.choice([-1.0, 1.0], size=4)
        g = (train_ndcg(w_spsa + ck * delta) - train_ndcg(w_spsa - ck * delta)) / (2 * ck)
        w_spsa = w_spsa + ak * g * delta
    tuned_w = w_spsa

    # --- win head (WH): Newton soft-label logistic on [root, action], Platt on val ---
    Xtr_w = _design(Str, Atr)
    w_wh, conv_wh = _newton_logistic(Xtr_w, ywtr, lam=1.0)
    classic_feats_tr = np.stack([Atr[:, IDX["equity/50"]], Atr[:, IDX["score/50"]], Atr[:, IDX["leave_after/20"]]], axis=1)
    Xb_tr = np.concatenate([np.ones((len(classic_feats_tr), 1)), classic_feats_tr], axis=1)
    w_base_wh, conv_base = _newton_logistic(Xb_tr, ywtr, lam=1.0)

    def win_logits(pos_mask, which):
        idx = np.where(pos_mask)[0]
        S = np.repeat(Sr[idx], Xact.shape[1], axis=0)
        A = Sa[idx].reshape(-1, Sa.shape[2])
        if which == "wh":
            return (_design(S, A) @ w_wh).reshape(len(idx), -1)
        # baseline uses raw classical features (unstandardized is fine: same features as SPSA inputs)
        F = np.stack([Xact[idx][:, :, IDX["equity/50"]], Xact[idx][:, :, IDX["score/50"]],
                      Xact[idx][:, :, IDX["leave_after/20"]]], axis=2).reshape(-1, 3)
        Xb = np.concatenate([np.ones((len(F), 1)), F], axis=1)
        return (Xb @ w_base_wh).reshape(len(idx), -1)

    # Platt scaling fit on val (2-param Newton on logit)
    def platt_fit(logits, y):
        Xp = np.concatenate([np.ones((len(logits), 1)), logits.reshape(-1, 1)], axis=1)
        w, conv = _newton_logistic(Xp, y.reshape(-1), lam=1e-4)
        return w, conv

    va_rows_yw = Ywin[va].reshape(-1)
    va_mask = Cmask[va].reshape(-1) > 0.5
    w_platt, conv_platt = platt_fit(win_logits(va, "wh").reshape(-1)[va_mask], Ywin[va].reshape(-1)[va_mask])
    w_platt_b, conv_platt_b = platt_fit(win_logits(va, "base").reshape(-1)[va_mask], Ywin[va].reshape(-1)[va_mask])

    def win_probs(pos_mask, which):
        lg = win_logits(pos_mask, which)
        wpl = w_platt if which == "wh" else w_platt_b
        return _sigmoid(wpl[0] + wpl[1] * lg)

    # --- test evaluation (single look: selected sweep + WH + baselines) ---
    te_idx = np.where(te)[0]
    pred_sel = pred_all(sel_kind, sel_model, te)
    pred_tuned = spsa_scores(tuned_w, te)
    pred_static = Xact[te][:, :, IDX["equity/50"]]
    train_mean = float(np.average(ytr))
    pred_mean = np.full_like(pred_sel, train_mean)

    def mae_rmse(pred):
        m = Cmask[te] > 0.5
        err = pred[m] - Ymean[te][m]
        return float(np.mean(np.abs(err))), float(np.sqrt(np.mean(err ** 2)))

    mae_sel, rmse_sel = mae_rmse(pred_sel)
    mae_tun, rmse_tun = mae_rmse(pred_tuned)
    mae_stat, rmse_stat = mae_rmse(pred_static)
    mae_mean, rmse_mean = mae_rmse(pred_mean)
    ndcg_sel, top1_sel, _ = _ndcg_top1(pred_sel, Ymean[te], Cmask[te])
    ndcg_tun, top1_tun, _ = _ndcg_top1(pred_tuned, Ymean[te], Cmask[te])
    ndcg_stat, top1_stat, _ = _ndcg_top1(pred_static, Ymean[te], Cmask[te])

    p_wh = win_probs(te, "wh")
    p_base = win_probs(te, "base")
    m_te = Cmask[te] > 0.5
    brier_wh = float(np.mean((p_wh[m_te] - Ywin[te][m_te]) ** 2))
    brier_base = float(np.mean((p_base[m_te] - Ywin[te][m_te]) ** 2))
    # calibration slope: Newton logistic of Ywin on logit(p_wh)
    lg = np.log(np.clip(p_wh[m_te], 1e-9, 1 - 1e-9) / (1 - np.clip(p_wh[m_te], 1e-9, 1 - 1e-9)))
    Xcal = np.concatenate([np.ones((len(lg), 1)), lg.reshape(-1, 1)], axis=1)
    w_cal, conv_cal = _newton_logistic(Xcal, Ywin[te][m_te], lam=1e-4)
    slope = float(w_cal[1])

    # --- clustered bootstrap CIs (game_seed) for deltas ---
    def per_pos(pred):
        return _per_position_metrics(pred, Ymean[te], Cmask[te])

    pp_sel, pp_tun = per_pos(pred_sel), per_pos(pred_tuned)
    boot_in = {
        "mae_sel": pp_sel["mae"], "mae_tun": pp_tun["mae"],
        "se_sel": pp_sel["se"], "se_tun": pp_tun["se"], "cnt": pp_sel["cnt"],
        "ndcg_sel": pp_sel["ndcg_sum"], "ndcg_tun": pp_tun["ndcg_sum"],
        "ndcg_cnt": pp_sel["ndcg_cnt"],
        "top_sel": pp_sel["hits"], "top_tun": pp_tun["hits"],
    }
    agg = _cluster_boot(boot_in, gseed[te])
    def rel_ci(num_key_sel, num_key_tun, denom_key="cnt", kind="mae"):
        if kind == "mae":
            a = agg[num_key_sel] / agg[denom_key]
            b = agg[num_key_tun] / agg[denom_key]
            rel = (b - a) / b
        elif kind == "rmse":
            a = np.sqrt(agg[num_key_sel] / agg[denom_key]); b = np.sqrt(agg[num_key_tun] / agg[denom_key])
            rel = (b - a) / b
        else:
            a = agg[num_key_sel] / np.maximum(agg[denom_key], 1e-12)
            b = agg[num_key_tun] / np.maximum(agg[denom_key], 1e-12)
            rel = (a - b) / np.maximum(b, 1e-12)
        return [float(np.percentile(rel, 2.5)), float(np.percentile(rel, 97.5))]

    cis = {
        "mae_rel_improvement_ci95": rel_ci("mae_sel", "mae_tun", kind="mae"),
        "rmse_rel_improvement_ci95": rel_ci("se_sel", "se_tun", kind="rmse"),
        "ndcg_rel_improvement_ci95": rel_ci("ndcg_sel", "ndcg_tun", denom_key="ndcg_cnt", kind="rel"),
        "top1_rel_improvement_ci95": rel_ci("top_sel", "top_tun", denom_key="ndcg_cnt", kind="rel"),
    }

    # --- latency (inference math only, features precomputed) ---
    def lat_batch1():
        s1 = Sr[te][0]; a1 = Sa[te][0, 0]
        reps = 2000
        t0 = time.perf_counter()
        for _ in range(reps):
            if sel_kind == "linear":
                _design(s1[None, :], a1[None, :]) @ sel_model
            else:
                _pred_bilinear(sel_model, s1[None, :], a1[None, :])
        return (time.perf_counter() - t0) / reps * 1000.0

    def lat_batch16():
        s16 = np.tile(Sr[te][0], (16, 1)); a16 = Sa[te][0]
        reps = 500
        t0 = time.perf_counter()
        for _ in range(reps):
            if sel_kind == "linear":
                _design(s16, a16) @ sel_model
            else:
                _pred_bilinear(sel_model, s16, a16)
        return (time.perf_counter() - t0) / reps * 1000.0 / 16.0

    lat1, lat16 = lat_batch1(), lat_batch16()

    gates = {
        "mae_rel_ge_2pct": bool((mae_tun - mae_sel) / mae_tun >= 0.02),
        "rmse_rel_ge_2pct": bool((rmse_tun - rmse_sel) / rmse_tun >= 0.02),
        "ndcg_rel_ge_0p5pct": bool((ndcg_sel - ndcg_tun) / ndcg_tun >= 0.005 if ndcg_tun > 0 else False),
        "top1_rel_ge_0p5pct": bool((top1_sel - top1_tun) / top1_tun >= 0.005 if top1_tun > 0 else False),
        "brier_rel_ge_1pct": bool((brier_base - brier_wh) / brier_base >= 0.01),
        "calibration_slope_in_0p9_1p1": bool(0.9 <= slope <= 1.1),
        "latency_batch1_le_10us": bool(lat1 * 1000.0 <= 10.0),
        "latency_batch16_le_10us": bool(lat16 * 1000.0 <= 10.0),
    }
    passed = all(gates.values())

    def _params(kind, model):
        if kind == "linear":
            return [float(x) for x in np.asarray(model)]
        return {"w": [float(x) for x in model["w"]], "U": model["U"].tolist(), "V": model["V"].tolist()}

    dof = {"S1": 34, "S2": 298, "S3": 562}
    out = {
        "schema": "mitsake-m2-results/v1", "experiment": "M2",
        "status": "passed" if passed else "failed", "gates": gates,
        "selected_sweep": selected, "val_scores": val_scores,
        "test": {
            "mae_selected": mae_sel, "rmse_selected": rmse_sel,
            "mae_tuned": mae_tun, "rmse_tuned": rmse_tun,
            "mae_static_equity": mae_stat, "rmse_static_equity": rmse_stat,
            "mae_train_mean": mae_mean, "rmse_train_mean": rmse_mean,
            "mae_rel_improvement": float((mae_tun - mae_sel) / mae_tun),
            "rmse_rel_improvement": float((rmse_tun - rmse_sel) / rmse_tun),
            "ndcg_selected": ndcg_sel, "ndcg_tuned": ndcg_tun, "ndcg_static": ndcg_stat,
            "top1_selected": top1_sel, "top1_tuned": top1_tun, "top1_static": top1_stat,
            "brier_wh": brier_wh, "brier_baseline": brier_base,
            "brier_rel_improvement": float((brier_base - brier_wh) / brier_base) if brier_base else 0.0,
            "calibration_slope": slope,
            "clustered_cis": cis,
        },
        "spsa_tuned_weights": [float(x) for x in tuned_w],
        "win_head_convergence": {"wh": conv_wh, "baseline_wh": conv_base, "platt": conv_platt, "platt_baseline": conv_platt_b, "calibration": conv_cal},
        "dof": dof, "model_size_bytes_float32": {"S1": 34 * 4, "S2": 298 * 4, "S3": 562 * 4},
        "latency_ms_per_candidate": {"batch1": float(lat1), "batch16_per_candidate": float(lat16)},
        "selected_model": _params(sel_kind, sel_model),
        "win_head_weights": [float(x) for x in w_wh],
        "platt_weights": [float(x) for x in w_platt],
        "baseline_win_weights": [float(x) for x in w_base_wh],
        "standardization": {"root_mean": [float(x) for x in r_mean], "root_std": [float(x) for x in r_std],
                            "act_mean": [float(x) for x in a_mean], "act_std": [float(x) for x in a_std]},
        "cpu_seconds_process_time": float(time.process_time() - cpu0),
        "wall_seconds": float(time.perf_counter() - wall0),
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("selected_model", "win_head_weights", "baseline_win_weights", "platt_weights", "standardization")}, indent=2))


if __name__ == "__main__":
    main()
