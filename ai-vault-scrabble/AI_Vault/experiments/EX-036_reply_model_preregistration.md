# EX-036 — Reply model on held-out panel (planned)

## Hypothesis (HY-036)

On a **fresh held-out seed block**, `SearchAgent` with `reply_eval="max_equity"` improves paired match spread vs the champion control (`reply_eval="max_score"`, `rollout_utility="legacy"`) when both play **heuristic**. EX-012 was inconclusive on seed `20261010`; EX-026 implicated the reply term in override disagreements. This id re-tests reply alignment on seeds not used in prior adoption claims.

## Baseline (control)

- Champion: `candidates=6`, `trials=4`, `exact_endgame=True`, `reply_eval="max_score"`, `rollout_utility="legacy"`, `rollout_depth=1`, `pair_trial_samples=False`, `isolated_trial_sampling=False`.
- Lexicon: ENABLE.
- Endgame: `wespa_double`.
- `base_seed=20261641`, `games` as below (see `docs/plan/benchmark-seeds.md`).

## Treatment (single intervention)

- `reply_eval="max_equity"` only; all other search kwargs match control.

## Protocol

| Stage | Games | Seeds | Gate |
| --- | --- | --- | --- |
| Prefix | 10 | `20261641` … `20261650` | If paired mean Δspread (treatment − control) **&lt; +5.0**, **STOP** — no main sample |
| Main | 40 | `20261641` … `20261680` | Only if prefix passes |

Paired on identical `(game_seed, starting seat)`. Agent A is always `search`; agent B is `heuristic`. Compare control vs treatment arms (two match_eval runs or one script with both configs).

Native (`SCRABBLE_NATIVE=1`) preferred; record `movegen_backend` in JSON.

## Success criteria (adoption)

Align with vault win bar and [`docs/intent/scrabble-ai.md`](../../../../docs/intent/scrabble-ai.md):

1. Paired mean spread improvement (treatment − control) with **95% CI lower bound &gt; 0**.
2. Mean improvement ≥ **+8.0** points on the main sample (SC-1 alignment).
3. Full pytest green at git `HEAD`; no illegal moves in histories.

## Fast path

Per owner intent: prefix may authorize **continuing** without a new prereg if prefix Δspread ≥ **+5.0** and wall time is within 1200 s projected for main. **No default promotion** without criteria (1)–(2).

## Motivation artifact

Cite P0 baseline: `BENCH-champion_vs_heuristic_20261601_40games_*.json` (search vs heuristic spread on held-out panel).

## Decision rule

- **Adopt:** (1) and (2) → default `reply_eval="max_equity"` + `DECISION_LOG` + `CHAMPION_REGISTRY`.
- **Reject:** prefix fail or main CI crosses zero → keep champion; write results md.
- **Inconclusive:** positive point estimate but CI straddles 0 → no default change.

## Experiment ID

`EX-036` / `HY-036` — status **planned** until prefix run.
