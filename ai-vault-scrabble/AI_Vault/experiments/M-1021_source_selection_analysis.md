# M-1021 source selection analysis (2026-12-13)

## Mandate

After M-1020 symmetric-root dedup failed local gates (0/12 action change), select one **source-backed** strength candidate distinct from closed M-1005–M-1020 mechanisms and listed exclusions (EX-275/276, EX-199, EX-224, partial CRN Macondo panels, parallel inner movegen, static-equity reply, empirical win prob, symmetric root).

## Operations audited (not filenames)

| Operation | Prior outcome | M-1021 verdict |
| --- | --- | --- |
| Root objective `empirical_win_prob` | EX-275/276 + M-1019 duplicate stop | **Excluded** |
| Trial rebalance top-4 | EX-199 / M-1009 | **Excluded** |
| Counter-search reply tree | EX-224 family | **Excluded** |
| Partial CRN + paired worlds | M-1005 local pass; M-1008/M-1017 Macondo fail | **Retained opt-in; not re-panelled** |
| Parallel inner movegen | M-1016 local pass; M-1017 Macondo fail | **Excluded from next route** |
| Static-equity reply ply | M-1018 fail | **Excluded** |
| Symmetric root orbit dedup | M-1020 fail | **Excluded** |
| `pair_trial_samples` alone | EX-220 crushed; M-950/M-951 stability | **Excluded** |
| Board-conditioned bingo strata | EX-234 closed (cost + ambiguous harm) | **Excluded** |
| RAVE rack-leave blend | EX-237 ambiguous harm | **Excluded** |
| ISMCTS hidden-rack response | EX-242 crushed | **Excluded** |
| `board_bingo_stratified` rack draw | EX-234 (same mechanism) | **Excluded** |
| Top-4 **threat_min** (min our static-equity counter) | M-1007 reverted | **Excluded** |
| Top-4 **opp_leave_min** | M-1012 reverted | **Excluded** |
| Top-4 **spread_min** pessimistic reply | M-1011 **integrity stop only**; no valid effect | **Deferred** — see diagnostic route |
| `static_equity` full inner (Macondo) | M-981–M-985 integrity class | **Excluded** |
| `cvar25` / `margin_cvar25` root select | EX-253+ / M-857 redundant | **Excluded** |
| `depth2_inner_eval=score_exch` | M-1006 fail | **Excluded** |

## Source gaps still open in principle

1. **Macondo `Simmer` shared opponent rack per simulation world across roots** — implemented as `pair_trial_samples`; external evidence negative or stability-only (EX-220, M-951).
2. **Board-feasible bingo rack strata (Heuri 2022)** — implemented as `board_bingo_stratified`; EX-234 closed on cost/outcome.
3. **Pessimistic opponent reply among top score lines** — M-1011 `spread_min_top4` never reached valid effect gates (activation counter integrity). M-1007/M-1012 tested adjacent top-4 policies with negative local screens.
4. **Posterior / leave-weighted rack draws** — EX-200/203/222; M-1014 duplicate.

## M-1021 decision

**No new opt-in production mechanism is authorized for implementation this cycle.** Every candidate mechanism either repeats a closed Macondo outcome, duplicates an integrity-stopped local route, or lacks a credible unmeasured implementation path that is not a retune of M-1011/M-1007/M-1012.

**Registered instead:** seedless **diagnostic** `M-1021` — measure top-4 score-reply **spread proxy dispersion** on fresh midgame fixtures (whether pessimistic `spread_min_top4` would activate and with what margin). This informs whether a **future** distinct prereg (not M-1011 cohort) is worth an opt-in implementation. **No SearchAgent treatment arm; no Macondo; no official seeds.**

## Macondo

Not preregistered for M-1021. Next unused official block remains **20301475** for a future mechanism that clears a local screen.