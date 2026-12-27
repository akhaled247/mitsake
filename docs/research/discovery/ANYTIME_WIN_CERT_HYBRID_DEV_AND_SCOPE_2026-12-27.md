# Anytime win-certificate hybrid: development check and 11–14 tile scope

**Stage:** exploration / mechanism development. Local public diagnostics only;
no official seeds, new games in the scope probe, default changes, or strength
claims.

## Implementation and local correctness

- Commit `bcf83d64` adds `exact_endgame_anytime_win_certificate_ms` (default
  `0`, opt-in). With a positive value, the bag-empty anytime path first spends
  the remaining decision budget minus the reserved certificate budget on fast
  exact-spread search, then gives the remaining reserved time to the legacy
  threshold outcome solver. Only a complete win (`category == 1`) overrides
  the incumbent; spread completion, draw/loss proofs, timeout, and exceptions
  preserve the normal path.
- Commit `20db9841` exposes the four win-certificate counters in external-panel
  game details and aggregate diagnostics.
- Focused suite: **125 passed** (endgame, movegen, CLI, new hybrid validation/
  budget/override/draw-preservation/spread-short-circuit tests); external-panel
  tests `33 passed`.

### Fresh-seed activation and clock check

Artifact: `ANYTIME_EXACT_WIN_CERT_HYBRID_ACTIVATION_2026-12-27.json` (script
`anytime_exact_win_certificate_hybrid_check.py`), run with fresh disjoint
nonofficial diagnostic seeds `916200000 + index`; archive IDs are join keys
only.

- All five archived crossing decisions: chosen action matched the fast winning
  action **5/5**; both previously missed crossings were recovered by the
  certificate (**2 attempts / 2 completions**).
- Max wall **1,732.8 ms**; max decision-deadline overrun **0.0 ms**.
- The earlier temporary activation check that accidentally passed archived
  deal IDs to `SearchAgent` is preserved separately as
  `ANYTIME_EXACT_WIN_CERT_ARCHIVED_SEED_ACTIVATION_EXCLUDED_2026-12-27.json`
  and is excluded from decision evidence.

## Fresh local development panel (10 clusters, fresh local seeds)

Artifact: `ANYTIME_WIN_CERT_PANEL_DEV_10_2026-12-27.json`; fresh nonofficial
local seeds `915450001–915450010`, 2 games/arm/cluster (20 games/arm), control
vs hybrid (`anytime_tiles=14`, certificate reserve `500 ms`, 2,000 ms decision
budget, 20 ms reserve).

| Metric | Control | Hybrid |
|---|---:|---:|
| Match-point rate | 0.4000 | 0.4000 |
| Paired delta MP | — | 0.0000, 95% CI [-0.20, +0.20] |
| Mean spread | -37.05 | -29.10 |
| Paired delta spread | — | +7.95, 95% CI [-15.9, +29.55] |
| Mean Search rollout ms/game | 1,210.9 | 2,581.4 |
| Exact-spread solves / 20 games | 8 | 23 |
| Certificate attempts / solves | 0 / 0 | 15 / 3 |
| Certificate nodes / seconds | — | 35,006 / 6.559 s |
| Max decision overrun ms | 0.0 | 0.0 |

The panel is a development smoke check, not evidence of a strength difference:
10 clusters are underpowered and the spread/MP intervals cross zero widely.
It confirms certificate activation, no decision-deadline overrun, and roughly
2.1x Search rollout time.

## 11–14 tile scope diagnostic on M1475 first bag-empty states

Artifacts:
- `ANYTIME_WIN_CERT_11_14_SCOPE_M1475_2026-12-27.json`
- `ANYTIME_WIN_CERT_11_14_SCOPE_M1475_SUPPLEMENT_2026-12-27.json`
- `ANYTIME_WIN_CERT_11_14_SCOPE_M1475_FAST_SUPPLEMENT_2026-12-27.json`
- scripts: `anytime_win_cert_11_14_scope_probe.py`,
  `anytime_win_cert_11_14_scope_supplement.py`,
  `anytime_win_cert_11_14_scope_fast_proof.py`

Selection: all **53** M1475 games whose first public bag-empty Search decision
had 11–14 combined rack tiles (11: 19, 12: 7, 13: 8, 14: 19). No outcome
selection; panel/final outcomes were not read. Archived seed/game IDs are join
keys only; both control and hybrid agents used the same fresh disjoint
nonofficial diagnostic seed per row (`916000000 + index`). Guarded control
matched the archived legal move **53/53**.

| Scope result | Count |
|---|---:|
| Exact-spread completions | 14 / 53 |
| Certificate attempts | 39 / 53 (all non-spread cases) |
| Certificate completions (wins) | 8 / 53 |
| Incumbent fallback (no override) | 31 / 53 |
| Changed decisions vs guarded control | 18 / 53 |
| Changed by exact spread / certificate | 12 / 6 |
| Child-proof status: proven win→win | 12 |
| Child-proof status: proven nonwin→nonwin (loss→loss) | 6 |
| **Proven nonwin→win or loss→draw conversion** | **0** |
| **Proven win lost** | **0** |
| Unresolved changed-decision child proofs | 0 |

Timing:
- Hybrid decision wall (ms): mean **1,501.9**, median **1,965.4**, p90
  **1,966.5**, max **1,968.5**; decisions over 2,000 ms: **0**; deadline
  overruns: **0**.
- All 31 fallback decisions consumed near-full actor clock (min 1,965.0 ms;
  median 1,965.8 ms; max 1,968.5 ms) without changing the action.
- Initial probe wall **97.1 s**; supplemental legacy child proofs **39.9 s**;
  final fast exact child proofs **1.0 s** — about **138 s total**, below the
  four-minute local cap.

The final changed-decision audit resolves all 18 changed decisions through one
of the two deterministic child-proof paths. These are optimal-reply child-state
proofs, **not** evidence of later game execution or match outcomes.

## Decision: **NARROW**

- **Exclude 11–14 tiles from the hybrid's recommended reach.** Use the hybrid
  only up to 10 combined rack tiles (`exact_endgame_anytime_tiles <= 10` when
  `exact_endgame_anytime_win_certificate_ms > 0`) for development/candidate
  use; leave the code flexible for research, default remains `0`.
- Rationale: at 11–14 tiles, 31/53 states spent almost the entire 2 s clock and
  fell back unchanged; every changed decision (18/18) preserved the optimal
  W/D/L outcome (12 win→win, 6 loss→loss); there were **zero proven non-win
  conversions**. Certificate and spread gains in this range are margin-only on
  this sample, while the clock cost is maximal (~2 s almost every state).
- **Defer/avoid broadening** 11–14 work unless a materially cheaper
  proof/action policy appears. Keep the opt-in hybrid capped to <=10 for any
  later development probe; do not start official confirmation, broader panel
  work, or a default change from this evidence.
