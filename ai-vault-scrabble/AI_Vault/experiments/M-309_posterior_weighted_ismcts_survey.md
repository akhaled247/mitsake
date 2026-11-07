# M-309 — posterior-weighted information-set response search (superseded)

> **Disposition (2026-11-06): superseded before panel use.** The EX-278 survey and preregistration were written and partial Rust scaffolding was started, then removed after M-309 was reframed as a 24-hour forensic audit. EX-278 had no completed implementation, release build, or panel; seeds `20266139-20266168` were retired unused. The completed diagnostic is [`M-309_live_forensic_report.md`](M-309_live_audit/M-309_live_forensic_report.md). It recommends more live data before selecting an intervention. No strength gain is established and rung 13 remains blocked.

**Date:** 2026-11-06. **Rung:** 13 remains blocked. **Selected experiment:** EX-278.

## Finding and source mechanism

The opponent's unseen rack determines which replies are legal, so a response search that samples racks uniformly can spend most of its information-set visits on hands inconsistent with the observed move history. Cowling, Powley, and Whitehouse's ISMCTS shares response statistics across hidden-rack determinizations and adjusts action exploration for availability ([paper](https://doi.org/10.1109/TCIAIG.2012.2200894)). Richards and Amir's Scrabble opponent model uses observed plays to weight possible racks with a Bayesian model ([IJCAI 2007 paper](https://www.ijcai.org/Proceedings/07/Papers/239.pdf)). These are mechanism sources only; no source code, rack tables, or trained models are copied.

## Prior evidence and distinction

- EX-222's fixed observed-play posterior was ambiguous (+5.2, 95% CI [-28.5,+38.9]); its mean ESS was about 140/256. The posterior was not sufficiently concentrated to guide a choice by itself, so the posterior likelihood, support, and temperature remain frozen.
- EX-242's uniform-rack ISMCTS response search was crushed on its five-game screen (-50.8, 95% CI [-175.79,+74.19]) while the matched control was not. It sampled the wrong prior for later-game histories and overran the control's measured compute. Do not rerun either constituent alone.
- EX-278 combines the fixed EX-222 posterior with EX-242's shared information-set response tree. Each ISMCTS iteration will draw an opponent rack proportional to the posterior particle weight; the sampled rack controls legal replies and response availability. If no valid posterior is available, retain the existing uniform-rack fallback. This tests whether a more history-consistent set of worlds makes response search useful. It changes neither the posterior likelihood nor the response evaluator/objective.
- This is not another root allocator, posterior temperature retune, or standalone ISMCTS trial. It uses a fixed 12-root, 64-request exploration court under a total 6,000 ms decision budget, with elapsed inference and search both counted.

## Risks and falsification

The particle posterior may still be diffuse, may omit the true rack, or may be biased by the move-choice likelihood. Weighted sampling could also collapse onto a few duplicate hands. The implementation must validate particle multiplicities against unseen-tile counts, normalize valid nonnegative weights, expose ESS/unique-world/fallback counts, and guarantee that an invalid/empty support takes the registered uniform fallback. Search must obey the 6,000 ms end-to-end deadline. A complete five-game screen with mean spread <= -40 or score rate <= .15 is a harmful stop. No confirm is eligible if the compute mismatch exceeds ±5%, the screen is incomplete, or correctness/parity/build gates fail.

## Seed and policy record

The owner-approved post-EX-239 exploration policy allows integrated hypotheses and up to 6,000 ms per decision, 8 hours per hypothesis, a 2-hour five-game screen, and a 4-hour paired 20-game exploration confirm. Screen blocks `20266139-20266143`, conditional confirm `20266144-20266163`, and conditional hasty guardrail `20266164-20266168` were registered in `docs/plan/benchmark-seeds.md` before this memo, preregistration, or implementation. Exploration evidence cannot clear rung 13; formal promotion remains frozen on EX-182.

