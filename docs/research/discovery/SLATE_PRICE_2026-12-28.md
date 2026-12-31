# SLATE-PRICE exposure fallback after veto: local screen (gate failed, closed)

**Tree node:** SLATE-PRICE (parent SLATE).
**Status:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. **Gate failed on
activation (8/194 = 4.12% < 5%) and on outcome direction; route closed without
retuning.** Original six-candidate support and rank-one score floor unchanged;
no support expansion stacked on SLATE.

## Design executed (frozen preregistration)

505 eligible roots (512 fresh natural champion self-play games
`9130000001-9130000512`; 7 `bag_lt20` kept as zero opportunity; 0 unreached),
selected actor seat and 1-based own turn uniform `{0,1} × {2..7}`. At each
root run the frozen champion 6×4 depth-1 legacy-equity court, record raw
rollout winner and natural veto (raw winner score below static rank-one
floor). Intervention applies only on veto: among feasible support actions
within 2 static equity points of rank one, choose the lowest cross-fitted
predicted opponent legal-reply exposure (5-fold by root; ridge alpha=1.0; 12
public/own-rack action features; labels from 4 coherent public label worlds
per root; no online reply generation). Controls: retain rank one, tie-order
placebo, and constrained feasible rollout maximum. Evaluated all policies on
disjoint 16-world C1 static-equity and C2 reply-aware guarded continuations
per root. All 505 eligible roots completed; zero floor breaches, zero
champion/estimate mismatches.

Forecast model: 1,046 root-action rows; held-out RMSE per fold 9.46–12.41
points against mean exposure 40.82.

## Result

- Eligible roots: 505; natural veto roots: 194/505 (38.4%).
- Changed legal fallback on veto: **8/194 = 4.12%** of natural vetoes
  (8/505 = 1.58% of eligible roots). Gate `>=5%` of vetoes: **FAIL**.
- Primary C1 static-equity terminal spread deltas per all eligible root
  (paired root bootstrap 95% CI, 20k resamples):
  - treatment − rank_one: **-0.2178**, CI **[-0.6198, +0.1172]** (fail
    direction and CI).
  - treatment − constrained_rollout: **-0.1954**, CI **[-0.7056, +0.3170]**
    (fail CI lower >0).
  - treatment − tie_order_placebo: -0.0999, CI [-0.6470, +0.4582].
  - constrained_rollout − rank_one: -0.0224, CI [-0.6135, +0.5535].
- C2 reply-aware continuation sensitivity: treatment − rank_one **+0.2022**,
  CI **[-0.0236, +0.5125]**; treatment − constrained **+0.4667**, CI
  [-0.1087, +1.0397]; neither lower bound >0. Veto-only C1 treatment − rank
  one -0.5670 [-1.6315,+0.2954]; C2 veto-only +0.5264 [-0.0609,+1.3209].
- No selection/evaluation world overlap; all seeds fresh exact-boundary
  collision-scanned. No timeouts dropped.

## Decision

**FAIL / CLOSED.** Both preregistered activation and primary directional
gates failed; C2 sensitivity did not rescue (CI lower <0). No retuning, extra
seeds, support change, panel, default change, or strength inference.

Evidence: `SLATE_PRICE_PREREG_2026-12-28.md`,
`SLATE_PRICE_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/slate_price.py`.
