# M-1026 source selection analysis (2026-12-13)

## Mandate

After M-1025 (`static_equity` inner eval, 12/12 inner means differ, **1/12** root action), select a mechanism distinct from the closed **depth2_inner_eval** / top-4 reply family that can change **root move choice** under matched serial depth-2 thinking time — not only inner trial valuations.

## Pattern from M-1022–M-1025

Inner-reply or inner-ply retargeting often activates on every position but fails the **≥3/12** root-action gate. Root selection remains dominated by full 64-trial-per-candidate empirical means under uniform allocation.

## Excluded (unchanged)

| Mechanism | Reason |
| --- | --- |
| M-1025–M-1022 inner eval / top-4 family | closed local screens |
| M-1023 `equity_charge`, M-1003 `equity_select`, M-1018 reply | static-equity partial paths |
| EX-224 `counter_search*` | closed family |
| M-1005/M-1008 partial CRN | retained; no retune |
| M-1016/M-1017 parallel inner movegen | closed external fail |
| `game_time_bank` Macondo route M-789 class | external court; not local single-position proxy |
| `margin_cvar25` / `cvar25` | EX-253+ / M-857 redundant |
| `legal_state` transition | EX-225 ambiguous |
| `empirical_win_prob` | M-1019 duplicate |

## Selected: EX-277 `move_stability` clock (root trial scheduler)

**Source:** Stockfish PV-instability time management → Mitsake EX-277 (`EX-277_move_instability_clock_preregistration.md`); implementation in `search.rs` (`move_stability_clear_leader`).

**Hypothesis:** Equal-batch stability early-stop (or cap-bounded extension) changes which root candidate wins the empirical mean **without** altering spread objective, inner score plies, or rack model — directly targeting the root-action bottleneck seen in M-1022–M-1025.

**Distinctness:** `search_clock_policy=move_stability` vs `flat`; not an inner-eval knob; not tested on the M-10xx **12×64 @ 6000 ms** held-out regret court (Macondo EX-277 / calibration M-620–M-624 only).

**Implementation:** existing opt-in only; **no** new engine hunks.