# Post-M672 three-family research slate (M673 routing)

**Date:** 2026-11-16. **Authority:** current NWL23/Macondo strength objective, current constraints, and `docs/spec/RESEARCH-DIVERSITY-POLICY.md`. M672 is disposed inconclusive; its confirmation data are closed to tuning. Champion/defaults and EX-182 remain unchanged. Root candidate-generation/action-support streak is 1. Compare distinct families before starting the next hypothesis.

## What M672 changes in the evidence

The current E4+S8 candidate package did not meet the preregistered champion-relative adoption criterion: confirmation mean -1.4, t95 df19 CI [-76.034,+73.234]. The confidence interval is too wide to establish either a useful win or harm. Treatment used 712.9ms mean decision search versus 155.6ms control while both had zero deadline overruns. The five-pair screen is futility-only and cannot be pooled. This makes further tuning on M672 outcomes inappropriate. A remaining broad weakness is the champion's single fixed `max_score` reply assumption, while the mission requires strength across strong opponents.

## Candidate hypotheses

| Candidate | Primary family | Mechanism and falsifiable question | Expected information / strength impact | Cost / uncertainty |
|---|---|---|---|---|
| **A. Ambiguity-aware minimax-regret reply choice** | Opponent action or reply policy | At each tested root, evaluate the same legal root actions under a frozen set of plausible reply policies (`max_score`, `max_equity`, `level5_mix`) on common hidden-rack worlds. Choose the action minimizing worst-case regret across these policy models. Does it reduce out-of-model regret over the current single `max_score` choice at equal model-evaluation calls, on fresh reachable states and more than one Macondo policy profile? | High information about model risk and potentially high general-playing impact; directly addresses a single-reply-policy assumption and opponent diversity. | Medium implementation and medium diagnostic cost; high uncertainty because prior single-softmax reply screen M649 was adverse/inconclusive and model diversity may not match real opponents. |
| **B. Observable-history constrained information-set search** | Search structure and endgame solving | Enforce a single action at indistinguishable public histories across hidden rack worlds and test shallow nonempty-bag regret against exact shared-history references. | Very high structural upside; a successful result could falsify determinization as the right decomposition. | High cost and very high uncertainty: M628 sensitivity was below its minimum, M670's exact overlap was infeasible, and M618 found no fusion in its tested endgame. |
| **C. Phase-conditioned terminal outcome value** | Evaluation, utility, and learned value/policy models | Learn a calibrated W/D/L value from public game state and test whether a frozen policy using it improves decisions over spread utility on held-out Macondo games. | High potential if score-to-win conversion is systematically wrong; directly targets game objective. | High data/validation cost and high uncertainty: M626's W/D/L criterion comparison was inconclusive and M664 data adequacy failed. |

## External source transfer

Shen and How's adversarial ensemble work maintains diverse opponent policies and optimizes robustness across them; it reports a robustness/complexity tradeoff in a bespoke asymmetric game. Transfer only the mechanism of evaluating against a frozen model ensemble and explicitly measuring worst-case performance. It does not validate a Scrabble minimax-regret policy. Scrabble's hidden rack adds a second source of uncertainty, so every model must share identical rack worlds and legal-action support. Smallest useful transfer: compare fixed-model regret matrices on legal reachable Scrabble roots, then test out-of-sample against distinct Macondo profiles. Source: https://arxiv.org/abs/1909.08735 (Shen & How, arXiv:1909.08735v1, 2019; opened 2026-11-16). No source code or model artifacts copied.

Ganzfried et al. show that an opponent model can exploit repeated-play information but depends on static-strategy assumptions and suitable priors; this cautions against identifying the fixed Macondo `SIMMING_BOT` profile with all opponents. Source: https://arxiv.org/abs/2212.06027 (opened 2026-11-16). The newer consistent-model paper's sequence-form convex optimization is for a finite extensive-form strategy and static opponents; direct transfer to Scrabble's huge, private-rack state space is not presently feasible. Source: https://arxiv.org/abs/2508.17671 (opened 2026-11-16).

## Selection

Select **A**. It directly attacks the likely model-mismatch limitation exposed by fixed max-score replies, and it can be falsified first with a bounded regret matrix before spending on competitive games. It is materially different from M649's single streamed-softmax reply and M667's Bayesian mixture over gamma values: M673 chooses by worst-case regret over a frozen policy set, not a temperature or posterior-weighted average. M649 is evidence against the old one-model reply treatment; do not reproduce it. M667 remains a failed predictive mixture; do not reuse its cohorts.

M673 starts in the Opponent action/reply policy family (new family streak 1 after Root candidate support). Do not use M672 outcomes or seeds for tuning. First preregister the deterministic mechanism diagnostic and out-of-sample multi-profile strength stage; freeze exact model set, common rack worlds, compute budget, and held-out criteria before implementation. No champion/default/EX-182 change.

## Tier-1 model-set and runtime amendments

Amendment 01 replaced unavailable depth-2 `max_equity` with Python serial modes, before code/data. A runtime-only pilot then projected the Python adapter at roughly 43 hours, over the frozen 3-hour cap. Amendment 02 therefore supersedes amendment 01's model set with `{max_score, score_top3_uniform, equity_softmax_all}` and routes all modes through current native depth-2 reply mechanisms. No Macondo positions or competitive seeds were accessed. Native mode tests passed, but its local runtime projection is approximately 2.80 hours with little headroom; the evaluation remains gated on another bounded local feasibility pilot. See `M-673_model_set_amendment_02.md` and `M-673_native_adapter_tier1_runtime.md`.


## Pre-data source-audit correction

Source audit found `max_equity` is not accepted by the current depth-2 `SearchAgent` and the native fixed-world diagnostic hardcodes max-score. Before data or implementation, M673 model set was amended to `{max_score, level5_mix, equity_softmax_all}`; all are existing depth-2 reply mechanisms in the Python serial path. A research-only adapter must call the same frozen depth-2 transition/utility implementation and prove deterministic fixture parity; no native diagnostic shortcut may silently substitute max-score. The profile inventory reports HASTY Lua, SIMMING CGP, and ELITE shell/CGP as locally feasible; ELITE notes it is approximately SIMMING BestPlay, so these are not three fully independent opponent engines. See `M-673_model_set_amendment_01.md`.
