# EX-261 preregistration — predictive bingo-threat extension

**Registered:** 2026-11-03 after M-276 and seed registration; before code or panel.  
**Status:** exploration only.  
**Formal promotion court:** frozen EX-182, unchanged.

## Hypothesis and single intervention

A depth-2 rollout can stop after the opponent replies and refills even when the sampled opponent rack has a legal bingo on the resulting board. The agent's next move may be able to close that lane, so the line is tactically unresolved at the fixed horizon. Extending only those sampled worlds through our intervening move and the opponent's next reply may improve root choice by measuring both the danger and the chance to block it.

The sole primary intervention is a **predictive bingo-threat quiescence extension**. After the root play and simulated opponent reply/refill, check whether the opponent's now-known sampled rack has any legal seven-tile bingo on the resulting board. If so, extend that same rollout by at most two plies: choose our next move using the existing max-score response rule, then choose the opponent's next legal response using the same rule. Re-evaluate bingo legality on the changed board after our move. Do not extend if no legal bingo exists; do not extend on a root bingo; do not extend a second time. Preserve the same hidden world and legal draw/transition semantics throughout. Final root selection continues to use the existing raw mean trial value.

This is a new trigger and continuation point. It does not change the rack prior or likelihood, bingo-class sampling, root allocator, trial reward, reply evaluator, objective, or champion default.

## Frozen treatment and control court

| Setting | Treatment | Matched control |
|---|---|---|
| Engine / lexicon | Rust / NWL23 | same |
| Opponent | `macondo-simming` | same |
| Depth / decision cap | base depth 2; one selective extension to effective depth 4; 6,000ms total rollout allowance | depth 2; 6,000ms total rollout allowance |
| Candidates / pool | 12 / `equity_score_union` | same |
| Requested trials | 48 total | 48 total |
| Opponent rack model | `draw_conditioned_observed_play`, 128 particles, fixed EX-222 likelihood at temperature 6.0, inference ceiling 3,500ms charged against the decision allowance | same |
| Reply / utility / transition | max-score / legacy / legacy | same |
| Objective / endgame | spread / exact threshold 6 | same |
| Score-safety guard | enabled | enabled |

Both arms are capped at 6,000ms per Mitsake decision to compare at matched exploration compute. Extended lines consume time that otherwise funds more depth-2 trials. Keep the registered allocation policy identical in both arms; do not add an allocator change. If the existing search entry point interprets the cap as rollout time rather than total decision time, ensure posterior inference is charged inside the 6,000ms wall-clock budget as required by the EX-259 correction.

## Required instrumentation

Record per panel and per decision: opportunities to test the trigger, legal bingo threats found after opponent reply/refill, trigger frequency, extended trials and plies, whether our intervening move removed all legal bingos, whether the opponent's next reply used all seven tiles, exact legal-state/tile-conservation failures, cap hits, incomplete extensions, fallback counts, completed trials, actual Mitsake compute, effective cap, posterior time, update/full-update counts, ESS, and any exposed opponent compute or timeout. The opponent's actual CPU is not exposed by the current harness; report this limitation if unchanged.

Each arm requires at least 90% of eligible observed-play transitions to complete all 128 particles within the 3,500ms inference ceiling, exact tile conservation, and zero invalid transitions. Report over-budget mean decision compute if it exceeds 6,000ms. A capped extension may use existing fallback semantics but must be counted as incomplete and cannot be described as a completed depth-4 line.

## Registered seed blocks and run order

Seeds were initially registered before this preregistration and implementation. The first launch failed on the opening decision before completing a game because the native court incorrectly required posterior particles even on the no-history prior. No JSON or usable game result was produced. The initial treatment screen block `20265266–20265270` is retired as consumed; remaining original reservations through `20265320` are retired unused and will not be reused. Corrected seed blocks were registered before relaunch:

- Treatment screen: `20265321–20265325`, five games, maximum two hours.
- Matched-control screen: `20265326–20265330`, five games, maximum two hours; run only if treatment passes correctness/fidelity and is not crushed.
- Treatment exploration confirm: `20265331–20265350`, 20 games.
- Matched-control exploration confirm: `20265351–20265370`, 20 games.
- Hasty guardrail: `20265371–20265375`, five games, diagnostic only if treatment is not clearly harmful after both confirms.
- Run treatment and control screens serially; if continuation gates pass, run confirms serially within a combined four-hour wall-time cap. A timeout consumes its entire started block. No replacement seeds or partial-panel inference.

The first corrected relaunch on `20265321` also failed before any game completed and wrote no JSON. The effective native rollout cap had been reduced by measured inference time, but the Rust court compared it to exactly 6,000ms. EX-261's configured cap remains fixed at 6,000ms; the Rust gate now accepts the lower effective cap while inference remains charged against the total decision budget. Retire block `20265321–20265325` as consumed and retire remaining second-amendment reservations through `20265375` unused. Final registered blocks are treatment screen `20265376–20265380`, matched-control screen `20265381–20265385`, treatment confirm `20265386–20265405`, matched-control confirm `20265406–20265425`, and conditional hasty guardrail `20265426–20265430`. These were registered before the next panel launch; next fresh seed is `20265431`.

## Correctness and quality gates

Before any strength panel: focused tests must cover threat detection against exact legal move generation (including blanks and cross-words), action-conditioned board differences, extension trigger and single-extension limit, sampled-world/tile conservation, legality of all four plies, cap fallback, and control parity with extension disabled. Run Rust/Python parity where applicable, `cargo test --release`, `maturin develop --release`, and the project-required Python quality gate. Keep all existing tests and quality floors intact; do not overlap tests and a Macondo panel.

## Continuation and decision rules

After a complete treatment screen, stop for a correctness/fidelity failure, mean spread `<= -40`, or score rate `<= .15`. Do not run the control after a failed treatment gate. If treatment passes, run the matched screen; run both confirms only if treatment is not clearly harmful. A five-game screen never clears a rung. Report arm means and 95% CIs, score rates, treatment-minus-control spread and approximate Welch 95% CI, compute, fidelity, extensions, cap/fallback rates, replay divergence, and loss patterns.

This is an exploration package, not a promotion test. Only a separately locked and preregistered confirm on the frozen EX-182 court can clear rung 13: mean spread `>= +8` and 95% CI lower bound `> 0`.

## Provenance

Mechanism motivation comes from Richards and Amir, [*Opponent Modeling in Scrabble* (IJCAI 2007)](https://ijcai.org/proceedings/2007/239), which identifies candidate-dependent opponent bingo possibility as relevant to hidden-rack modeling, and Beal, [*A Generalised Quiescence Search Algorithm* (1990)](https://doi.org/10.1016/0004-3702(90)90072-8), which motivates selective extension of tactically unsettled lines. The rack-conditioned trigger, one-cycle continuation, and Rust integration are original. No upstream source code, GPL code, or data tables are copied.
