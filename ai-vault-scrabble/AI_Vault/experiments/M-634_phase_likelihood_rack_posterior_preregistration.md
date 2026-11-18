# M634 preregistration: phase-conditioned action likelihood for rack inference

**Date:** 2026-11-14. **Primary family:** Belief state, rack inference, hidden-information modeling (streak 1 after the Data/opponent-characterization experiment M632; M633 was infrastructure-only). **Class:** fresh held-out rack-prediction diagnostic. No playing-strength or production claim.

## Question and hypothesis

M632 independently confirmed that Macondo's observed move choices are better predicted by full-support `softmax(static_equity / T)` with T6 when the public bag before the move is >=10 and T4 below 10 than by fixed T4. M566 found that fixed T4 improved hidden-rack composition Brier over the existing T3 posterior, but the uniform unseen-tile baseline still had lower Brier; M567's fixed 50:50 shrinkage was inconclusive. Action prediction therefore does not establish calibrated hidden-state inference.

M634 tests the missing link on fresh games: for each candidate pre-move rack/leave, use the frozen M632 temperature selected by the publicly observed bag phase as the likelihood of the actual Macondo move. The hypergeometric unseen-tile prior, proposal process, 64-particle budget, and 500ms inference cap stay fixed. The falsifiable prediction is lower actual post-move rack-composition Brier than the current T3 softmax posterior, without a material regression in either phase.

## External mechanism and transfer boundary

Richards and Amir's IJCAI-2007 Scrabble model factors a leave posterior into a tile-count prior and `P(observed play | leave)`. Their published likelihood is a 0/1 indicator for whether the observed move is statically top-ranked, under the assumption that the computer opponent uses the same static evaluator. M634 replaces that brittle deterministic choice assumption with M632's independently validated full-support categorical action likelihood. The paper's Quackle 0.91 opponent and historical game results are not evidence for today's NWL23/Macondo setting. No external code is copied.

Cross-domain comparison: BOMCP uses a Gaussian-process belief over action values to guide progressive widening in large-action POMDP search. It addresses action expansion and is not the selected mechanism; M634 estimates a latent tile rack from a single observed action under a finite tile-count prior.

Primary references: Richards & Amir, [“Opponent Modeling in Scrabble,” IJCAI 2007](https://ijcai.org/proceedings/2007/239), sections 4–5; [BOMCP, Bayesian Optimized Monte Carlo Planning](https://arxiv.org/abs/2010.03597), sections 1 and 3. Implementation notes and limits are recorded in `M-634_research_diversity_slate.md`.

## Frozen data collection

- Collect 20 fresh NWL23 games, seeds **20270863–20270882**, against the pinned Macondo v0.13.9 `SIMMING_BOT` at a 12-second context, one helper thread, and the registered EX-182 Mitsake control configuration. Use the repository venv and freeze the interpreter, native extension, helper, data, lexicon, environment, and analysis source before collection. Stop on the first helper failure/panic or the 3,600-second cap; no seed replacement, retries, or pooling.
- Capture public turns and Macondo's actual acting rack as an offline-only label. Replay every board, score, bag, rack size, seed, and terminal transition. The observer state and posterior predictions must be frozen before the scorer reads any rack label.
- Select the first eligible observer state per game **in each phase**, at most two per game. An eligible state has at least five earlier search-seat plays, the current observed Macondo action is a play, the immediately preceding search-seat action is a play using 1–6 tiles, and the resulting public bag is nonempty. Phase is computed from the exact public bag immediately before Macondo's observed move: high `>=10`; low `1–9`. Do not select on rack labels, candidate posterior values, or engine telemetry outcomes.
- Require at least 15 distinct games and 15 eligible states in each phase before opening labels or calculating Brier values. If either phase misses this minimum, classify cohort infeasible and stop with no replacement states or seed block.

## Posterior treatments

For each frozen state, call the existing `update_rack_posterior` scorer twice from identical public transitions with the same per-state proposal seed, particle budget 64, batch-normalized full-support softmax likelihood, 500ms cap, and fallback handling:

1. **Control:** current fixed temperature T3.
2. **Treatment:** frozen M632 public phase map, T6 in the high phase and T4 in the low phase.

If a call falls back, score the same registered operational fallback distribution (uniform unseen-tile composition) and report fallback counts. No model fitting, temperature selection, particle-budget tuning, or data-dependent code changes are allowed after collection begins. The uniform unseen-tile composition is a required calibration reference.

For each state, the target is the actual opponent rack after the observed move/refill. Brier is mean squared error across all 27 tile types after normalizing predicted and actual rack counts by rack size. The scorer must reproduce M632's action probability using the complete legal action support for the reconstructed pre-move rack. If full support cannot be computed within the frozen 500ms bound, use the registered fallback and count it; do not truncate support.

## Outcomes and gates

- Primary: equal-phase-weighted mean of per-game mean `Brier(T6/T4 phase) - Brier(T3)`. Bootstrap games as clusters with 20,000 replicates and fixed analysis seed 634. Lower is better.
- Predictive support: the upper endpoint of the two-sided 95% game-cluster bootstrap interval must be below **-0.00001**. Require at least 75% completed posterior calls in each arm/phase (fallbacks remain in the primary operational score).
- Phase guardrail: in neither phase may the point estimate worsen by more than **+0.00010** Brier versus T3. Report phase-specific intervals descriptively; do not claim separate confirmation from this sample.
- Calibration guardrail: treatment's equal-phase-weighted point Brier must not exceed the uniform baseline by more than **+0.00010**. Report treatment-vs-uniform uncertainty descriptively. If the guardrail fails, the hypothesis does not advance even if T3 is beaten.
- Integrity requires 20/20 complete games, exact public replay, actual-rack labels withheld until predictions are frozen, minimum phase coverage, same proposal seeds/settings across arms, complete move replay, and matching frozen input hashes.

Do not change these gates after observing outcomes. A passing result supports rack-belief prediction only. It does not authorize stream-mode use, depth-2 integration, strength claims, default changes, champion changes, or promotion. Any later strategic transfer requires separate runtime and matched-compute strength preregistration under the authoritative court.

## Reproduction and disposition

From `mitsake/`, use `.\.venv\Scripts\python.exe` for collection and analysis. Exact commands, code/data hashes, raw-output paths, and independent integrity checks will be recorded in the implementation freeze and results report. Do not inspect panel outcomes before both prediction arms and label-blind state selection are frozen.

No 20270883+ seeds are reserved. No M602/M603/M632 games, labels, or move outcomes may be reused for tuning or evaluation. M633's failed stream runtime gate remains closed and is not retested here.
