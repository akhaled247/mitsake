# M742 preselection audit 01: existing information-set search evidence

**Date:** 2026-11-19. Completed after the initial M741 slate selected a direct public-observation MCTS screen, but before any M742 preregistration, implementation, or seed reservation.

## Finding that changes the slate

The initial slate's Search candidate was too close to an already tested approach. EX-242 enabled a shared information-set MCTS response tree with uniformly sampled hidden racks, availability-adjusted UCB, root-play/opponent-reply/root-counter horizon, up to 512 iterations, and a 6,000ms cap. Its five-game screen against Macondo simming was **-50.8 mean spread** (95% CI [-175.79,+74.19]) and met the preregistered crushed boundary; the confirm was not run. Its Hasty guardrail did not collapse, but that does not reverse the simming result. The measured treatment averaged 343 iterations and 5,298ms per decision with broad root-visit entropy. This is direct negative evidence against repeating shared-statistics ISMCTS with similar horizon and rollout structure. Full result: `EX-242_information_set_mcts_results.md`.

M683's separate public-observation MCTS algorithm was not evaluated because its local source cohort yielded one eligible root per split. M683 therefore cannot be treated as a positive or negative algorithm result, but it does not justify another near-identical competitive MCTS trial after EX-242.

M718 tested a structurally different delayed-resolution approach. Its abstract exact fixture passed: shared-information reasoning chose PLAY at value 0 while the perfect-information control chose SAFE at -0.6. Its first Scrabble adapter probe hit a 6-second parent deadline before producing structural diagnostics or values. This is mechanism evidence in a toy game plus Scrabble feasibility failure, not a strength result. Full record: `M-718_disposition.md`.

## Disposition of the initial M742 selection

The original M741 slate's selection of “time-bounded public-observation MCTS in direct Macondo play” is **superseded before preregistration**. No code, seed, or outcome was produced for it. The reason is incomplete audit of EX-242 at slate time. Preserve the slate unchanged as historical evidence and use the corrected slate in `M-741_post_disposition_three_family_slate_correction01.md`.

The corrected candidate retains M742 but changes the mechanism to delayed-resolution subgame search: grow a sampled hidden-history subgame through an opponent decision, keep information sets explicit, and apply an imperfect-information subgame solver before backing up root values. This is materially different from EX-242's UCB visit pooling and should first pass an independently solved small-game parity fixture and a bounded Scrabble runtime feasibility gate. The EX-242 panel/labels, M683 roots, M718 fixture seed, and all other heldout outcomes are not tuning inputs.
