# Hypotheses

Status labels: `preregistered`, `inconclusive`, `supported`, `refuted`, `superseded`.

The timing probe on 2026-10-10 (one greedy-vs-heuristic game, seed 2, 2.42 s, 23 turns, scores 404–432) fixed the sample size. It is not part of HY-001 or HY-002.

## HY-001 — Placeholder leave and exposure vs maximum score

- Status: **inconclusive** (run 2026-10-10, EX-001).
- Claim: `HeuristicAgent` has a score-rate above 0.5 against `GreedyAgent`.
- Result: 16 wins, 1 draw, 13 losses in 30 games. Score-rate 0.55, interval 0.372 to 0.728. Mean spread −3.67 (SE 18.6).
- The interval contains 0.5, which was the inconclusive condition. The spread point estimate favors greedy.
- Do not edit `TILE_LEAVE` or `OPEN_TW_PENALTY` to fit these 30 games.
- Lexicon: ENABLE, 168,551 words. Not CSW24. Endgame: `wespa_double`. Seed 20261010, alternate start.

## HY-002 — Maximum score vs play-biased random

- Status: **supported** on this opponent and lexicon (EX-002).
- Result: greedy won 20/20. Mean spread +403 (SE 20.6). Wilson interval for a 20/20 sweep is about 0.84 to 1.00. The preregistered normal interval was degenerate (0 to 0 around 1) because the sample variance was zero.
- This supports "score maximization beats uniform legal plays." It does not support tournament strength.

## HY-003 — Move-choice rack inference

- Status: open. Not implemented.
- Claim: reweighting unseen-rack samples by how well a fixed opponent policy explains the observed move raises score-rate over tile-count-only sampling at the same rollout budget.
- Blocked on search speed. The probe managed about 10 opponent replies per second.

## HY-012 — Exact endgame in SearchAgent

- Status: **inconclusive** (EX-011, session 9).
- Claim: with bag empty, exact solve (≤6 rack tiles) improves search score-rate vs greedy by ≥0.10.
- Result: control 0.55, after 0.575 over 20 games; spread improved but below bar. See `EX-011_search_exact_endgame_results.md`.

## HY-013 — Equity-aligned opponent reply in SearchAgent

- Status: **inconclusive** (EX-012, session 10).
- Claim: opponent max-`equity` reply and `equity(our) − equity(reply)` rollout raises score-rate vs `HeuristicAgent` by ≥0.08 and paired spread by ≥12 over 40 games.
- Result: control 17–0–23 (score-rate 0.425), treatment 18–0–22 (0.450); paired mean spread +10.15 (SE 17.4). Win bar (≥22) not met.
- Default remains `max_score`; treatment via `--search-reply-eval max_equity`.

## HY-014 — Equity-aligned rollout utility on max_score reply path

- Status: **inconclusive** (EX-013, session 11).
- Claim: with `reply_eval="max_score"` unchanged, trial value `equity(our) − max_opponent_immediate_score` raises paired spread vs `HeuristicAgent` by ≥12 over 40 games and wins ≥22.
- Result: control 17–0–23 (mean spread −30.95), treatment 18–0–22 (−28.83); paired mean spread **+2.13** (SE 3.79). Only 3/40 games changed spread vs control. Win bar not met.
- Default remains `rollout_utility="legacy"`; treatment via `--search-rollout-utility equity_minus_reply_score`. Distinct from HY-013 (reply model).

## HY-015 — One-ply root playout spread

- Status: **inconclusive** (EX-014, session 17). Not supported.
- Claim: on `reply_eval="max_score"`, when the root play empties the mover's rack and the bag cannot refill, scoring the trial as `move.score + 2 * opponent face value` and skipping the reply raises paired spread vs `HeuristicAgent` by ≥ 10 over 40 games, with the paired 95% interval's lower bound above 0.
- Result: paired mean **+0.10** (SE 0.10, 95% CI −0.096 to +0.296). Record 17–0–23 on both arms. One game changed (Δ +4). The terminal branch ran in 4 of 40 games. Wall ratio 1.016.
- The control stays `legacy`. Nonterminal trials stay on the legacy expression. Opponent replies that go out are not part of this claim.
- Default remains `rollout_utility="legacy"` (D-016). The mode exists and is opt-in. Do not rerun these 40 seeds under a new formula and call it EX-014.

## HY-018 — Common random numbers across root candidates

- Status: **inconclusive** (EX-015, session 18). Not adopted (D-017).
- Claim: drawing opponent racks once per trial index and reusing them for every top-`k` candidate lowers ranking noise and raises paired spread vs `HeuristicAgent` by ≥8 with 95% CI lower bound >0, at ≤5% wall-time cost.
- Result: control 17–0–23 (mean spread −30.95), treatment 19–0–21 (−1.00); paired mean **+29.95** (SE 22.11, 95% CI −13.4 to +73.3). All 40 games changed spread vs control because `SearchAgent.rng` diverges from move one. Wall ratio 1.114.
- Default remains `pair_trial_samples=False`; opt-in via `--search-pair-trial-samples`.
- **EX-016 (session 19):** isolated decision-local sampling + CRN **rejected** (D-018). Paired mean −2.25 (SE 16.7, 95% CI −35.0 to +30.5). CRN cut resampled move-choice multiplicity on two fixtures but did not improve match spread. Legacy EX-015 confound documented; isolated control is not legacy RNG (mean +1.6 vs −30.95 on same seeds).

## HY-016 — Deeper simulation

- Status: **not adopted**. Opt-in code exists. EX-017 profile failed (D-019). EX-018 cleared the three-fixture gate (D-020). EX-019’s 40-game match is **invalid** on wall time (D-022), so the strength claim is still **untested**, not refuted. EX-020’s 4-game prefix does not authorize another 40-game run at cap 2500 (D-023).
- Claim: one bounded **our-side** maximizing ply after the opponent’s maximizing reply, `legacy` trial semantics, `rollout_depth_ms_cap=2500`, no CRN / no isolated sampling.
- Why it is next: EX-013/014 utility tweaks moved ≤3 games; EX-016 showed CRN does not buy spread; session-18 / EX-016 profiles show reply gen dominates wall at 6×4. BestBot’s “five moves” claim is not evidence for this engine.
- Gates: hidden rack unchanged; `exact_endgame` on; depth and caps fixed in prereg before any match.

## HY-026 — Max-score reply explains equity overrides on identical racks

- Status: **mechanism supported** on the EX-021 sample (EX-026). Not a strength result. Not adopted (D-026).
- Claim: on identical sampled racks, when champion search still overrides the equity-best move, the chosen move's predicted max-score reply is lower, and that reduction exceeds the score-plus-leave sacrifice, on at least 70% of those remaining overrides.
- Result: 37/37 remaining shared-rack overrides (1.00). Independent samples: lower reply 65/65; reduction strictly larger than sacrifice 64/65. The other case is a 1e-16 utility tie. Removing the reply term returns equity on 62/65 independent overrides.
- Default reply stays `max_score`. This does not reopen EX-012, EX-023, or EX-025.

## HY-027 — Shared racks are a separate ranking mechanism

- Status: **mechanism supported** on the EX-021 sample (EX-026). Not a strength result. Not adopted (D-026). `pair_trial_samples` stays false.
- Claim: scoring every candidate on the equity-best candidate's recorded racks, with no new draw and no use of `SearchAgent.rng`, changes the independent override rate by at least 0.10 or changes the selected notation on at least 20% of rollout decisions.
- Result: override rate 0.596 to 0.413 (difference 0.183). Notation changed on 60/109 rollout decisions (0.550). 28/65 independent overrides disappeared.
- A fresh diagnostic seed was not this test. A strength match is a new id and must pass the 1200 s prefix ceiling.

## HY-028 — Isolated shared racks improve match spread

- Status: **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT**. Strength claim untested. EX-027 did not run a 40-pair match (D-027). `pair_trial_samples` and `isolated_trial_sampling` stay false.
- Claim: with decision-local sampling on both arms, one opponent rack per trial index shared across root candidates raises paired mean spread versus `HeuristicAgent` by ≥ 8 over 40 games relative to independent per-candidate samples, and the 95% CI lower bound is above 0.
- Result: no 40-pair estimate. Native prefix walls 37.16 s and 48.73 s. Unadjusted ×10 estimate 859 s. Conservative estimate 1250.1 s, above the 1200 s stop. Prefix game spreads are excluded.
- Do not rerun seed 20261310 as the strength sample. A cheaper budget is a new id.

## HY-029 — Predicted reply reductions track the heuristic's true-rack reply

- Status: **INCONCLUSIVE** (EX-028, D-028). Not a strength result. Not adopted.
- Claim: on the 37 EX-021 search-to-move independent overrides, Spearman correlation between EX-026 predicted reply reduction and the heuristic's true-rack reply gap is positive, and a four-game cluster bootstrap 95% interval lies above 0.
- Result: coefficient **0.0084**, cluster interval **−0.171 to 0.256**, 37/37 rows included, wall 22.42 s. Undefined bootstrap fraction 0. Support rule missed. Failure rule (coefficient ≤ 0) also missed.
- Secondary, not a gate: predicted utility vs one-ply margin gap, coefficient **−0.057**, interval **−0.222 to 0.231**.
- Default reply stays `max_score`. This does not reopen EX-012, EX-023, EX-025, or EX-027.

## HY-030 — Shared racks change the full candidate order

- Status: **RANK_SHIFT** on the EX-021 sample (EX-029, D-029). Not a strength result. Not adopted.
- Claim: independent trial means and shared-rack means produce different six-candidate orders on at least 20% of the 109 rollout decisions.
- Result: order changed on **96/109** (0.881). Mean Spearman **0.432**. Winner-notation checksum 60 matched EX-026. Wall 250.81 s, one replay with EX-030.

## HY-031 — Two recorded trials still separate shared and independent winners

- Status: **SIGNAL** (EX-030, D-030). Not a strength result. Not adopted. Champion stays 6 candidates and 4 trials.
- Claim: using only trials 0 and 1, shared vs independent winner notation differs on at least 20% of rollout decisions, or the override rates differ by at least 0.10.
- Result: notation changes **56/109** (0.514). Override gap **0.266**. Secondary three-candidate cut also cleared both bars (48/109, gap 0.211) and was not the decision.
- This does not reopen EX-027 or authorize a two-trial match.

## HY-032 — One-ply value of champion search depends on bag stage

- Status: **STOPPED_AT_RUNTIME_GATE** (EX-031, D-031). Not measured on the main sample. Not a strength result. Not adopted.
- Result: native pilot 134.297 s. The 16-game projection was 1611.56 s, above 1200 s. No stage label was assigned.
- Claim: on fresh ENABLE positions, the game-cluster 95% interval for the mean one-ply margin (Policy S minus Policy H, positive favors search) lies above 0 in at least one adequately sampled bag stage, and a preregistered stage-difference interval excludes 0.
- The margin is the spread change after the move and one `HeuristicAgent` reply on the true opponent rack. It is not the legacy search utility.
- Failure and inconclusive rules, seeds, and the 1.0 practical bar are in `experiments/EX-031_stage_margin_preregistration.md`. No champion change.

## HY-033 — The same one-ply margin on a cheaper trajectory

- Status: **STOPPED_AT_RUNTIME_GATE** (EX-032, D-032). Not a strength result. Not adopted.
- Claim: identical to HY-032, on heuristic-versus-heuristic positions, with one search evaluation per position.
- Result: measured pilot wall **106.588 s**. The 16-game projection was **1279.06 s**, above 1200 s. No stage label. Seeds 20261510 and 20261511 are not a margin sample.

## HY-034 — The same margin on a 10-game main sample

- Status: **SINGLE_STAGE_SIGNAL** (EX-033, D-033). Not a strength result. Not adopted.
- Claim: identical to HY-033, on 10 main games.
- Result: overall mean **−0.944**, CI **−1.673 to −0.326** (HARM), 233 positions, 10 games. Late mean **−2.804**, CI **−5.173 to −0.666** (HARM). Early, middle, and approximate bag-empty intervals include 0. Opening has 17 positions and stays **UNDERPOWERED**. Stage-difference intervals include 0. Pilot plus main wall **543.21 s**.
- This does not show that the effect changes by stage. It shows harm on the pooled positions and in the late bin.

## HY-035 — Approximate-search overrides are not a few costly mistakes

- Status: **SPREAD** on the EX-033 store (EX-034, D-034). Not a strength result. Not adopted.
- Claim: the negative one-ply margin is carried by a small set of overrides, or by a late-game search policy.
- Result: disagreement mean **−1.654**, CI **−3.086 to −0.571**, 133 overrides, 10 games. The worst 10% of negative overrides hold **0.358** of the negative mass. The worst game holds **0.172**. Late-game selective search is not supported by EX-033.
- 68 overrides are worse on stored score, leave, and exposure together. 91% of harmful overrides have a lower immediate score. An exploratory filter that refuses those score sacrifices has mean **+0.592** on these same games. That number is not a confirmation.

## HY-036 — A frozen score filter improves the held-out one-ply margin

- Status: **INCONCLUSIVE** (EX-035, D-035). Not adopted. Not a win rate.
- Claim: refusing a search override when its immediate score is lower than the heuristic move raises the one-ply margin on seeds 20261640–20261649, with a game-cluster interval above 0.
- Result: filtered mean **−0.112**, CI **−0.444 to 0.118**, 232 positions, 10 games. The sign flips if one game is dropped. Unfiltered mean on the same rows **−0.922**, CI **−2.176 to 0.610**.
- Do not add another cutoff. The open question is the reply term, not a new rule.

## HY-M717 — data-poor Box Thirding for Scrabble root actions

- Status: **INCONCLUSIVE; not adopted** (M717).
- On a frozen top-64 support with 32 native calls, B3 minus equal-call equity-top32 independent-uniform regret was +4.270 points/root (95% bootstrap [-1.059,+10.694]); paired-uniform secondary +3.629 ([-1.015,+8.401]). B3 averaged 20 unique actions and 12 repeats. Static equity-top1 mean regret was 1.884 with 55% reference matches.
- Interpretation: this B3 schedule may spend too much of a small budget deepening a random subset and discard a strong equity prior. The interval is wide; no inferential harm or general B3 claim. Do not retune on M717 roots.
- Next selected mechanism is M718 delayed-resolution information-set search, a different family.

## HY-004 — Exact endgame threshold

- Status: partially addressed (EX-011 uses threshold 6); broader bag-empty minimax not wired.
- Claim: below some unseen-tile count, minimax on the unseen multiset gains more points per game than the one-ply heuristic, at a time cost we can name.
- The solver must not receive the opponent's rack as a known fact.

## M718/M719 research update (2026-11-17)

M718's exact two-world test supports delayed resolution in the registered toy game; its single seed-free Scrabble adapter probe exceeded 6,000ms before diagnostics. This is a feasibility failure, not a Scrabble-strength result or a falsification of the toy mechanism. Retire fixture 7180001.

M719 transfers Mandi et al.'s pairwise decision-focused ranking loss (ICML 2022/PMLR 162, https://proceedings.mlr.press/v162/mandi22a.html) to fixed-support Scrabble move choice. Root-normalized soft pairwise logistic fitting uses only M714 development outcomes and removes per-root value offsets. Synthetic recovery, deterministic fitting, per-root offset invariance, and model reproduction pass. Fresh-root reference regret is not yet measured; the model is not a production candidate.

M719 stopped before target evaluation because fixed seed-free fixture 7190001 did not meet the 12-40 legal-action eligibility gate. Retire the fixture without replacement; no values or fresh source seeds. Preserve the model as unadjudicated reusable work. The new slate selects M720 behavior-cell action support in the Root candidate generation family; its descriptor mechanism and equal-call test still require preregistration.

M720 behavior-cell support changed the 12-action set on 14/20 fresh Random-vs-Greedy roots, but equity and treatment both selected the union-reference best action on all roots: regret delta 0.000/root (95% [0,0]). Integrity passed; registered result is inconclusive, no strength inference. M721 now tests the frozen M719 pairwise model without refit on SearchAgent-generated roots, addressing the target state distribution; this does not use M720 roots/values for training or tuning.

## M726 - Fill-to-12 support and SearchAgent width cap

- Status: INCONCLUSIVE; no advancement. On 20 fresh public roots both `equity_score_union` after the SearchAgent cap and `equity4_score8_fill12` selected the same move. Treatment-minus-control independent validation value was exactly 0.000/root (95% CI [0,0]); support overlap averaged 80%.
- The registered missing-twelfth trigger cannot occur when at least 12 legal actions exist and the control is the union of two distinct top-12 lists. Future root-support studies need a different causal mechanism. This result is not a playing-strength claim.
- Next selected family: Belief state; M727 will test fixed-work sampled rack inference with uniform and true-rack oracle controls.


**M730 disposition (2026-11-17):** The full-phase symbolic QD transfer hypothesis remains untested. The frozen seed-free fixture yielded 2 eligible roots from 20 local games against a minimum of 5, so no labels or evolution ran. Classify as cohort/eligibility infeasibility; do not score roots or widen the gate. Proposed target frames remain unused. See M730 disposition and M731 slate.


**M731 disposition (2026-11-17):** The exact bag-one regret hypothesis remains untested. The seed-free frame yielded only 2 eligible roots from 20 games against a minimum of 3; scorer and oracle did not run. Retire fixture seeds; proposed target ranges remain unused. The next slate selects M732 fresh competitive reproduction of the M729 profile-conditioned reply-policy mechanism after its infrastructure-only interruption.

**H-M732 (Opponent action/reply; streak 1):** Under fixed root support, 8 depth-2 trials, and 6,000ms decision cap, frozen M704 HASTY T2/T2 and SIMMING T6/T6 reply sampling improve paired spread against their matching Macondo profiles versus max-score. Falsified for the target if integrity/resource gates pass and equal-profile 95% bootstrap upper endpoint is <=0. No target outcomes yet. Preregistered in `M-732_profile_reply_fresh_confirmation_preregistration.md`; analysis consistency is sealed in amendment01.


**M732 disposition:** Frozen profile-conditioned reply hypothesis remains untested: the one-shot competitive collection failed on an external Macondo helper timeout/panic, and all outcome artifacts are quarantined. Do not analyze or retry its seeds. The pinned v0.13.9 source path is now verified. Selected next substantive hypothesis from the diversity slate: paired sequential best-arm identification for root rollout allocation versus uniform paired allocation on fresh roots, equal evaluator-call budget. Preregister before collecting; exclude M713 heldout data.


**M733 preregistered:** cheap disagreement-based root mining may enrich for positions where current top-equity action has higher simple regret under a disjoint fixed depth-2 holdout. Primary family Other: adversarial diagnostic position generation. Falsification/gates and source split are frozen in the M733 preregistration. No source seeds consumed; M713/M377/M682 data prohibited from reuse.


**M733 disposition:** The disagreement miner advanced as a diagnostic mechanism only. It enriched roots for regret of static top-equity candidate 0 within a 12-action support under the fixed evaluator (delta +1.7964, CI [+0.7888,+3.0049]). Candidate 0 was not the SearchAgent action. All scored roots had bag 11-20 and mined roots had higher legal-move counts; new matched design needed. No strength conclusion. Family streak Other=1.

**H-M734 (Opponent action/reply; streak 1):** Under frozen M704 depth-2 reply maps and identical Mitsake configuration, matching profile policy arms improve paired spread versus max-score against HASTY/SIMMING under the repository's rung-18 Macondo helper ceiling (600s SIMMING default), passing the frozen M732 analysis/resource gates. Falsify only if integrity/resource gates pass and equal-profile 95% upper endpoint <=0. M732 remains unadjudicated due its 12s override helper timeout/panic; all M732 outputs remain unopened/quarantined. Fresh M734 seeds are only proposed, not reserved.


**M734 disposition:** The frozen M704 reply-policy strength hypothesis remains untested. Seed-free Tier 2 could not complete under the registered budget: four HASTY arms completed, SIMMING/max-score timed out at 420s, and remaining SIMMING arms were not launched. No target seeds reserved; HASTY fixture outcomes remain unopened/quarantined. Opponent family streak=1.

**H-M735 (Root candidate generation/action support; streak 1):** Disagreement-directed selection enriched roots for high regret of the *actual frozen champion-selected action* versus random controls matched on bag band and legal-move count, using fresh public roots and a disjoint fixed-world holdout. Advance only if mean matched regret delta >=+0.50 and paired bootstrap lower 95% endpoint >0; falsify if upper <=0. Diagnostic only. No M733 data reuse.


**M735 disposition:** Completed with 80 fresh public roots, 20 branching/bag-matched pairs, and 40 disjoint-world holdouts. Integrity audit passed. Champion-action regret delta +2.1505, paired 95% CI [-0.6326,+5.5810]; both preregistered advancement and evidence-against gates missed. Inconclusive diagnostic; no strength inference. Retire full source frame 7350201-7350600 and fixture IDs 7350001-7350003. Root family streak=1.

**H-M736 (Search structure/endgame; streak 1):** Batch evaluation that shares root board parsing, cross masks, and legal-play generation across candidate actions and common worlds returns bit-identical values to the scalar fixed-world evaluator and improves median throughput by >=1.25x across six frozen fixture roots, with no root slower than scalar. This is a feasibility mechanism only; strength requires a separate equal-wall follow-up.


**M736 disposition:** Exact scalar/batch values matched across six public roots and three branching strata. Median throughput ratio 5.386x; minimum per-root 3.503x; integrity audit passed. Search-family streak=1. This is evaluator feasibility only, not playing strength. Retire fixture frame 7360001-7360020.

**H-M737 (Search structure/endgame; streak 2):** An opt-in 12-action, common-hidden-rack, batched legal-state depth-2 evaluator was hypothesized to improve paired spread at equal clocks. Its original adaptive/up-to-32-world form and two fixed-batch amendments all failed local feasibility at 1,735.932ms, 1,637.571ms, and 1,550.650ms against a 1,200ms cap. Competitive strength remains untested; no default or champion change.


**M737 disposition (2026-11-19):** All three frozen 12-action batched-policy variants failed the 1,200ms local decision cap (1,735.932ms adaptive/up-to-32-world; 1,637.571ms fixed 8-world; 1,550.650ms fixed 4-world). All frames retired; no score/action-value artifacts, strength evidence, or Macondo seeds. The strength hypothesis remains untested. Search-structure streak=2. See `M-737_disposition.md` and `M-737_integrity_audit.json`.

**H-M738 (Root candidate generation/action support; streak 1 after Search streak 2):** A MAP-Elites archive over public legal low-bag roots, scored by pilot regret of the actual champion move and indexed by bag phase, hidden-world support, branching, and board occupancy, enriches fresh exact observation-consistent champion regret versus descriptor-matched random roots at equal evaluation cost. Falsify enrichment if the paired-bootstrap 95% upper endpoint is <=0; diagnostic only. Preregistered in `M-738_qd_adversarial_root_discovery_preregistration.md`. No seeds reserved.


**H-M739 (Opponent action/reply; streak 1):** A pooled six-feature conditional logit over legal choices was predicted to improve heldout choice log likelihood versus training-selected profile-specific equity-softmax controls. Development falsified advancement: -0.45495 nats/choice (95% descriptive game-cluster CI [-0.55699,-0.35904]); HASTY -0.76138, SIMMING -0.14852. Confirmation was not collected. Reject this exact pooled model on this cohort; do not tune on its labels. No decision or strength evidence. Fresh QD root-discovery experiment selected for M740. See M739 disposition and results.


**H-M740 (Root candidate generation/action support; no family-streak change):** Fresh MAP-Elites counterexample enrichment was not evaluated. The one-shot fixture seed did not produce an eligible low-bag public root; no regret values, source cohort, or strength evidence exist. Retire the fixture seed; do not invoke the M740 source frame. A deterministic-fixture hypothesis is registered separately as M741.

**H-M741 (Compute allocation/sampling/metareasoning; preregistered):** Event-keyed coupling of public-conditional hidden-rack/bag worlds and stochastic reply events will create positively correlated action-return samples, reducing paired-difference variance and fixed-budget simple regret while preserving exact arm marginals. This is untested. M373's empty-bag cohort had no hidden-rack uncertainty; M674 did not isolate event-key semantics. See M741 preregistration.


**H-M741 implementation note (no mechanism result):** Event-key primitives passed 10 focused component tests. The tests establish deterministic call-order-independent keying and range behavior only; they do not validate Scrabble marginals or estimate variance/regret. Continue with deterministic legal fixtures and an independent physical-world enumerator under amendment01.


**H-M741 disposition (Compute allocation/sampling; no family-streak change):** Event-key primitives passed component tests, but the preregistered seedless six-rotation fixture gate produced only five eligible roots. No root rows, tile-marginal audit, rollout, covariance, regret, or strength result exists. Retire the fixed fixture ensemble; do not add rotations or seeds. The event-key mechanism remains untested.

**H-M742 (Search structure; selected, not preregistered):** A deadline-bounded public-observation search with legal anytime incumbent and batched shared-frontier evaluation may improve full-game spread against Macondo over the frozen champion under matched decision clocks. M683's analogous local search was not evaluated due cohort feasibility; M736's batch kernel passed exact parity and speed feasibility. Test directly in fresh competitive games after interface/runtime audit.


**H-M742 route correction (pre-preregistration):** Do not repeat EX-242's shared-visit ISMCTS. The corrected M742 candidate is delayed-resolution hidden-history subgame search, structurally distinct from UCB visit pooling. M718's toy exact result supports only the abstract mechanism; its Scrabble feasibility timed out. M742 remains untested and must pass fresh exact parity/runtime gates before any panel.

**H-M742 disposition:** M742 was preregistered and implemented as a sampled scenario-tree compiler with sequence-form LP. Synthetic Tier 1 passed (5 focused tests; 100 small finite-tree parity comparisons), but the frozen NWL23 Tier 2 worker exceeded the 20-second parent cap without a report. This is an adapter/runtime feasibility failure; the bottleneck is unidentified. No competitive values or seeds. Retire this implementation/fixture and do not retry unchanged; see `M-742_disposition.md`.

**H-M743 (Evaluation; selected, pre-preregistration):** A frozen lead/volatility-conditioned utility over the rollout final-spread distribution may improve win outcomes when leading or trailing while preserving mean spread under a registered noninferiority guard. This is a decision-utility hypothesis, not another value regressor. Preregister the map and paired court before implementation/data; no code or seeds yet. See `M-742_post_disposition_three_family_slate.md`.

**H-M743 selection correction 01:** Before preregistration or data, replace the generic variance-penalty idea with a calibrated win-probability surface `Phi((margin-tau)/(alpha+beta*sqrt(tiles_unseen)))`. The current Rust win-probability objective already has a fixed Gaussian scale/tempo approximation; the new hypothesis is empirical calibration from fresh Macondo game outcomes, evaluated on sealed seed clusters. This remains predictive evidence only; engine integration requires a separate strength experiment. See `M-743_selection_correction01_calibrated_win_surface.md`.


**H-M743 disposition:** The margin/tiles probit calibration hypothesis remains untested. Infrastructure failure provides no predictive or strength evidence; do not fit from the partial trace or repeat the same block.

**H-M744 (Root candidate generation/action support; untested):** Under a fixed root support size and native evaluation-call budget, retaining nondominated legal moves across immediate score, rack-leave value, and board exposure penalty may reduce held-out decision regret versus equity-score union. Component behavior passed; value hypothesis was not evaluated.

**H-M744 disposition:** The Pareto support implementation passed component correctness, but no hidden-world value/regret comparison ran. Tier 2 is closed after the frozen runner returned INCOMPLETE; do not collect its source frame or repeat fixtures. Hypothesis remains untested, not falsified.


**H-M745 disposition (Search structure; streak 2):** Restricted-sequence double-oracle implementation failed exact value parity on registered synthetic case 60 (-1 vs -3); cases 0 and 59 passed. Stop and retire all seed-74501 cases; do not repair or rerun on them. This rejects the tested implementation, not the general family. No Scrabble/Macondo data or strength evidence. See `experiments/M-745_disposition.md`.


**H-M746 disposition (Compute allocation/sampling; streak 1):** Action-value cost-space medoids used 16 worlds versus uniform 16 at equal exact-value accesses. Across 80 Smooth cases, delta regret -0.0281 (95% bootstrap [-0.0532,-0.0037]), below the preregistered -0.25 threshold. Across 80 Mixed cases, +0.0171 ([-0.0099,+0.0452]), inconclusive. Rare-catastrophe delta +0.0087 ([-0.0229,+0.0399]); harm gate not met. Reject advancement for this registered sampler; no Scrabble or strength inference. Do not tune/rerun the 240 cases.


**H-M747 disposition (Root candidate generation/action support; streak 1):** Conditional top-3 rank coverage at width 12 yielded no gain when pilot ranks were stable (delta 0; control regret 0 on all 80 roots) and was slightly adverse under moderate noise (+0.0020, 95% CI [0,+0.0061]). Under synthetic rank reversal it sharply reduced regret (-2.6360, CI [-2.8127,-2.4612]). Reject broad advancement; preserve the reversal anomaly as a hypothesis about pilot misspecification, not Scrabble evidence. Retire all 240 cases; no tuning or real-game inference.

**H-M748 (preregistered; Root candidate generation/action support; family streak 2):** On a fresh legal NWL23 root, conditional top-3 action-rank coverage from 16 public-uniform one-reply rack worlds may preserve moves whose within-world ranking improves under the native legal-state depth-2 evaluator. Compare fixed width-12 supports against scalar pilot top-12, then measure descriptive regret on 128 disjoint rack worlds. This one-root study tests feasibility and mechanism transfer only; it cannot establish prevalence or playing strength. Falsifiers: no eligible root, protocol/cost gate failure, or no meaningful pilot/deep rank variation; a pass only authorizes a separately preregistered multi-root study.

**H-M748 disposition (Root candidate generation/action support; streak 2):** On one fresh local NWL23 root, cheap-pilot/depth-2 rank correlation was low (mean Spearman 0.261), but conditional coverage and scalar top-12 selected the same 12 actions and both chose the full-pool best action on 128 independent validation racks (zero descriptive regret). The preregistered durable pre-deep snapshot was not persisted before deep values, so classify the run as exploratory with a protocol deviation. This does not reproduce M747?s synthetic rank-reversal decision gain and is not a strength claim. Retire seed 7480001 and all worlds; do not rerun.

**H-M749 (preregistered; Compute allocation/sampling/metareasoning; family streak 1):** At an equal budget of 192 action/world evaluations, paired sequential halving across 12 candidate actions will reduce selected-action regret versus 16 uniform worlds per action in correlated-Gaussian and heteroscedastic synthetic response regimes, without a registered rare-catastrophe harm signal. The 240-case suite and exact generator, staged allocations, bootstrap, and gates are frozen in `M-749_paired_sequential_halving_preregistration.md` and `M-749_implementation_freeze.json`. Synthetic results can only test the allocation mechanism, not Scrabble strength.

**H-M749 disposition (Compute allocation/sampling/metareasoning; streak 1):** Paired sequential halving used exactly 192 evaluations per arm on all 240 synthetic cases. Regret deltas favored treatment modestly in correlated Gaussian (-0.0131, 95% CI [-0.0257,-0.0020]) and heteroscedastic (-0.0394, [-0.0959,-0.0017]) strata but missed the preregistered -0.05 practical gate; the rare-catastrophe harm gate did not fire. No Scrabble inference. Retire cases and do not tune.
**H-M750 selected (Evaluation, utility, and learned value/policy models; family streak 1):** Reassess a calibrated win-probability surface over public score margin and tiles remaining using a new seed-free one seat-swapped seed-cluster-per-process collection smoke before any fresh labels are reserved. M743 failed before fitting, and all its seeds/partial trace are retired; its single-call smoke is infrastructure evidence only. No win-probability model claim or strength inference yet.


**H-M780 disposition (2026-11-20; utility transfer):** Empirical W/D/L ranking vs spread produced +5.41 mean paired spread over 28 clusters (95% CI [-18.67,+29.49]); neither registered advancement nor rejection gate passed. Absolute treatment strength gate failed (-20.64 mean, CI [-43.87,+2.59], 17-0-39). Wall advantage vs Macondo was large, but process CPU was 1.13% of Macondo; treatment cost ~7.3% more wall and ~6.5% more CPU than spread control. Classify strength as inconclusive and compute as unmatched; do not repeat unchanged or tune on these seeds. See experiments/M-780_disposition.md.


**H-M781 preregistered (2026-11-20; compute budget):** Under fixed M752 parallel depth-2 settings, compare uniform 8/16/32 trials per candidate on eight fresh paired clusters against Macondo v0.13.9 SIMMING. A higher budget is eligible for independent confirmation only if it passes the frozen paired +8/lower>0, absolute +10/lower>0, and full decision-wall ratio upper<1 gates. Development only; see experiments/M-781_budget_curve_preregistration.md. No outcomes inspected; cluster 20297420 integrity passed, 20297421 active.


**H-M781 disposition (2026-11-20; compute budget):** The frozen 8/16/32 development curve stopped at its first integrity failure: budget32 hit its 900s arm watchdog at seed 20297424. Only 4/8 clusters passed; do not analyze or aggregate outcomes. Retire 20297420-20297427. This is operational infeasibility, not evidence about budget strength. See M-781 disposition/checkpoint.

**H-M782 disposition (2026-11-20; compute budget):** On 8/8 valid fresh clusters, M752 16 trials versus 8 yielded +5.8125 mean spread points (cluster t95 [-51.5870,+63.2120]); advancement gate +8/lower>0 failed, result inconclusive. Absolute 16-trial strength gate also failed (-19.9375, t95 [-68.3708,+28.4958], W/D/L 4-0-12). Neither budget selected; both had wall ratios below 1 but compute was highly unequal. Reject advancement for this two-point package; do not rerun or extend uniform-32 unchanged. This does not falsify higher trial counts in general. Seeds retired 20297428-20297435.

**H-M783 candidate selected for source audit (not yet preregistered; hidden-rack inference):** The tested M752 package samples opponent racks uniformly, while pinned Macondo v0.13.9 has a RangeFinder posterior conditioned on observed actions. Test whether an existing Mitsake full-rack action-conditioned posterior, or a clean reimplementation of the pinned mechanism, predicts held-out opponent racks better than the hypergeometric prior at acceptable inference cost. Distinct from M739's pooled conditional action-choice predictor and M629's sparse one-tile-leave study. Any predictive result is mechanistic only; a separate equal-compute decision-value experiment and fresh strength evaluation are required before a strength claim. Source audit and preregistration remain outstanding.

**M783 route audit disposition (2026-11-20; hidden-rack inference):** Do not advance the proposed fresh predictive-only screen unchanged. Prior history-backed Macondo RangeFinder work M539-M553 already measured predictive lift, inference-budget sensitivity, repeat stability, and downstream tactical value. This closes the route for duplication; it does not falsify hidden-rack inference generally. No seeds or code were used. See `experiments/M-783_rangefinder_route_audit.md`.

**H-M784 active:** Re-rank remaining source-to-Mitsake integrations under the current owner directive, explicitly accounting for prior no-go/inconclusive studies and current implementation state. Select the next substantive integration only after a candidate has a novel causal mechanism, a correctness oracle, and a bounded path to strength-versus-total-thinking-time evaluation. No seeds are reserved.

**H-M784 disposition:** The rerank closed unchanged repeats of posterior inference, legal-state/full-game rollout, bingo stratification, adaptive root allocators, worker-count tuning, context caching, PEG, and one-decision clock policies using archived evidence through M782 and EX-225/227/234/238/240/245-277. The selected untested mechanism is a game-level time bank that transfers savings from stable root choices to later unstable ones. See `experiments/M-784_integration_gap_rerank.md`.

**H-M785 preregistered (Compute allocation / metareasoning):** With a 72,000ms per-game ceiling and 12,000ms per-decision cap, transfer time saved by the frozen EX-277 stability stop into later unstable decisions. Treatment converts the dynamic cap to a bounded trial horizon from 64 at 6s to 128 at 12s. Versus fixed 64-trial / 6s decisions, predict more completed trials on unstable roots and a positive fresh paired spread difference without higher actual game-total search time. Amendment 01 was made before data because code inspection showed cap changes alone do not increase the frozen loop's trial horizon. Falsifiers and gates are frozen in `experiments/M-785_game_time_bank_preregistration.md`. Implementation is under Tier 1; no official seeds reserved.


**H-M785 status / M786 replication:** M785 produced no competitive evidence because both panel processes failed at SearchAgent construction before game play; the preregistered cooperative movegen option was incorrectly rejected. This is an implementation/configuration failure, not a hypothesis result. The guard fix passed a focused regression. M786 repeats the frozen hypothesis on fresh seeds 20297441-20297445; original gates and champion status remain unchanged.


**H-M785 status after M786:** M786 did not produce a complete paired panel. Both arms stopped at the 900-second outer watchdog with 29 turns/14 covered helper calls and valid initial-state pairing. This is operational evidence that the frozen one-thread panel bound was too short, not a strategic outcome. No hypothesis update. M787 repeats the same arms and criteria with fresh seeds and a prospectively larger bound.


**H-M789 disposition:** The game-level time bank transferred savings and passed panel integrity, but did not meet the +8/positive-lower-CI strength advancement gate and increased decision wall by 16.1% and process CPU by 15.4%. This rejects advancement of the tested policy for the current strength-versus-total-time objective; the n=5 interval is too wide to falsify every possible clock-allocation method. Do not repeat unchanged.

**H-M790 active (source audit):** Confidence-based simulation stopping and elimination may allocate less work to statistically resolved moves while preserving practical move utility. This is a candidate, not yet an approved hypothesis: inspect Stop99's win-probability assumptions and Mitsake's spread objective, then define calibration/correctness tests and compute-bounded treatment before seed reservation.


**H-M790 source-audit update:** The promising distinct candidate is paired anytime elimination over counterfactual root actions, but only if a bounded utility aligns with the owner objective and shared hidden-rack/draw scenarios satisfy the sampling assumptions. A simple alpha-spending Hoeffding bound for paired differences in [-1,1] is a correctness baseline; no candidate implementation or evidence yet. Exact Stop99 and EX-214 prior art, objective mismatch, and the v0.13.8 local-source trap are recorded in `experiments/M-790_confidence_stopping_source_audit.md`. Next inspect scenario generation and downstream utility; then decide whether a synthetic calibration prototype is valid.

**H-M790 disposition:** The preregistered paired Hoeffding-mixture rule produced only 0.87% work savings on separated synthetic arms at 64 scenarios, failed its >=15% practical gate, and certified no roots. No false-best elimination occurred in 5,000 runs/family, but this is mechanism simulation only. Reject this fixed boundary/horizon; do not tune or rerun seed 79001. See `M-790_disposition.md`.

**H-M791 (compute allocation / sequential inference):** A variance-adaptive predictable plug-in empirical-Bernstein CS for paired bounded action outcomes may reduce sample work where paired outcome variance is low while preserving time-uniform familywise coverage. Fresh seed 79101 and exact formula frozen in `M-791_prpl_eb_preregistration.md`.

**H-M791 disposition:** Range/formula fixtures passed and no false-best elimination appeared in 5,000 replicates per family (unique-best one-sided exact 95% upper 0.000599). The separated family saved only 0.28% work, and both near/exact-tie families used essentially the full 768 evaluations; no roots were certified. The registered >=15% practical gate failed. Reject this fixed 64-scenario PrPl-EB allocation as practically ineffective. No Scrabble sampler validity or strength inference. Do not tune/repeat seed 79101. The confidence-stopping route is closed; next select directly from the owner-ranked real-position integration backlog.

**H-M792 (Search structure / depth control):** On positions with 9-14 unseen opponent-plus-bag tiles (2-7 bag tiles under a full opponent rack), using four rollout plies rather than two should improve late-game move choices while leaving earlier positions at depth two. Macondo v0.13.9 `elite.go` motivated the schedule. Seedless schedule/feasibility sub-gates passed (6/6 eligible states completed depth four, 0/12 excessive overruns, one move changed); playing-strength value is unknown. Interrupted-rollout PRNG rollback and direct transition parity remain open. See M792 preregistration/disposition.

**H-M793 preregistered (Parallel late-depth implementation):** A pure-Rust parallel four-ply worker can reproduce the serial four-ply evaluator on identical prepared hidden-rack/draw-order worlds while retaining cap, fallback, tile-transition, and PRNG rollback correctness. Do not enable adaptive parallel search or reserve official seeds until deterministic parity and interruption fixtures pass. See `M-793_parallel_late_depth_preregistration.md` and `M-793_implementation_checkpoint.md`.


**H-M794 preregistered (Search structure / depth control):** At 16 trials and equal worker count, extending rollout continuations to four plies only when 9-14 tiles remain unseen improves general competitive spread versus fixed depth two, while total Mitsake decision wall remains below Macondo SIMMING decision wall. Falsifiable as a fixed eight-cluster paired development screen; strength and absolute-superiority intervals plus efficiency upper bound are conjunctive. Mechanism correctness is established by M793, but no competitive evidence yet.


**H-M794 disposition:** All eight clusters passed integrity. Adaptive depth four had a +6.0 paired spread point estimate (95% t interval [-26.32,+38.32]), below the +8/lower-bound>0 advancement rule; absolute mean +16.75 ([-8.23,+41.73]) also failed its lower-bound gate. The treatment invoked depth four on 13/180 decisions, with zero cap hits/fallbacks. Its decision-wall/Macondo ratio was 0.05099, but its CPU ratio was 0.02294; no compute-matched strength claim. No arm selected, no confirmation, no tuning or promotion. Retire 20297461-20297468. The next candidate for preregistration is a six-ply parallel continuation in the same late unseen-tile band; this is a new unverified horizon hypothesis, not evidence that six plies will improve play.


**H-M795 preregistered (Search structure / depth control):** In Mitsake's 9-14-unseen band, extending adaptive parallel continuations from four to six alternating plies improves competitive spread by capturing more late tactical replies, while keeping game-total Mitsake decision wall below pinned Macondo SIMMING. The six-ply horizon is a new treatment; no evidence yet supports it. Correctness, per-ply conservation, interrupt/rollback, legal fallback and seedless feasibility gates precede any fresh strength panel. No seeds reserved. Full frozen hypothesis and criteria: `experiments/M-795_six_ply_late_depth_preregistration.md`.

**H-M795/M796 disposition:** Six-ply correctness and seedless feasibility passed, but both fresh competitive attempts stopped on incomplete panels after Windows Modern Standby (M795 after a lid event; M796 after explicit Power Button events). All seeds 20297469-20297484 are retired; only one M796 cluster passed integrity. No outcomes were analyzed, and no evidence for or against the six-ply strength hypothesis exists. Keep it unresolved; do not repeat on the same host without an execution environment that can remain awake without overriding explicit user controls. See `experiments/M-795_watchdog_diagnosis.md`, `experiments/M-796_disposition.md`, and checkpoint `session_checkpoints/2026-11-21-M796-power-button-stop.md`.

**H-M797 disposition (Search structure / endgame):** Greedy-vs-Greedy NWL23 generated 0/8 one-bag states, so the cross-world PEG-TT comparison never ran. Generator feasibility failure; TT hypothesis untested. Do not rerun or replace seeds 7970001-7970008.

**H-M798 disposition (Search structure / endgame):** One legal one-tile intervention at bag count two yielded 4/8 one-bag states, below the frozen 6/8 feasibility gate. Zero search calls; TT hypothesis untested. This supports earlier sustained intervention as a generator change, not an algorithm claim. Retire 7980001-7980008.

**H-M799 disposition (Search structure / endgame):** Sustained highest-score legal one-tile play at bag counts 2-20 generated 8/8 frozen states. The first search used the global Python installation and failed reading a missing native diagnostic accessor after entering native search; result unknown and state 7990001 excluded from recovery. Implementation/environment failure, no TT inference. See M799 disposition.

**H-M800 disposition (Search structure / endgame):** On the seven untouched M799 states, the correct venv completed 14/14 paired calls and all actions matched. Every arm hit the 6s cap and completed at most 6/32 finalist/world evaluations; zero full paired world sets. Treatment had cross-world hits in 3/7 positions (15 total), below gate. Full-set node/wall ratios are undefined. The registered practical fixed-budget mechanism gate failed, but incomplete world coverage prevents isolating intrinsic cache value. Do not raise caps or tune on this cohort. Next inspect world expansion and TT equivalence, then formulate a distinct computation-reduction hypothesis on fresh diagnostic data. No strength evidence or default change.

**H-M801 preregistered (Exact chance-state reduction):** At a one-tile bag, repeated copies of the same unseen face induce identical opponent-rack/bag states. Group each face and weight its exactly evaluated value by multiplicity; preserve physical-expansion expectation. Native parity fixtures and fresh equal-cap legal-state throughput gates are registered in `M-801_exchangeable_final_draw_aggregation_preregistration.md` and reference note `references/peg1_exchangeable_draw_aggregation_2026-11-22.md`.

**H-M801 disposition (Exact chance-state reduction):** Native exact-value parity passed for duplicate+blank and all-distinct pools and two root candidates. On eight fresh seeds, seven positions had duplicates and finalist support matched 8/8, but all arms hit 6s; treatment completed no additional physical-equivalent world mass (median mass ratio 1.00, mass-per-node ratio 0.962). This opt-in structural quotient has no demonstrated practical benefit in current world-major schedule. Do not tune or rerun. Diagnosis: interrupted deeper iterations discard earlier completed depths and unfinished worlds are visited serially. Next test common-depth round-robin across all finalists × unique worlds with no mixed-horizon candidate comparisons. No strength evidence/default change.

**H-M802 preregistered (Anytime search scheduling):** Round-robin across every finalist × physical final-draw world, completing each common horizon for the whole candidate set before deepening, should return a useful uniform-depth value vector on at least 6/8 fresh one-bag states under the same 6s cap. Preserve only complete common horizons; no mixed-depth root comparisons. Registered in `M-802_common_horizon_world_round_robin_preregistration.md`.

**H-M802 disposition:** Rust exact depth-three value parity passed against the physical per-world evaluator; deterministic stop after depth one preserved the complete common vector. On fresh seeds 8020001-8020008, round-robin completed depth one for all four finalists and eight draws on 5/8 positions (gate 6/8); no depth-three pair. All calls capped. Feasibility gate missed by one; no strength inference. Do not extend cohort.

**H-M803 preregistered (Exact aggregation × anytime scheduling):** Group identical unseen faces within M802's common-horizon schedule and weight values by multiplicity. Predict at least six of eight fresh states reach a full depth-one vector and at least six pairs gain 25% completed physical-equivalent mass versus physical-world round-robin. Exact weighted value, interruption, and tile invariants are hard gates. Registered before implementation/data in `M-803_grouped_common_horizon_round_robin_preregistration.md`.

**H-M803 disposition:** Exact physical/grouped common-horizon parity and interruption fixtures passed. On fresh seeds 8030001-8030008, treatment completed depth one on 4/8, equal to control's 4/8, with zero registered 25% mass lifts. No depth-three pair or strength inference. Close the PEG shared-TT, face-grouping and common-horizon packages for this fixed budget/four-finalist setup. Preserve correctness-verified variants as stepping stones; do not tune or rerun. Next rerank owner-directed integration gaps and choose a different structural family.

**H-M797 preregistered (Search structure / endgame solving):** Reusing exact state values across final-draw worlds in a one-bag PEG should reduce repeated search work while preserving root choices. **Disposition:** no search arms ran because the fixed eight-game Greedy self-play generator yielded zero decision states with one tile in the bag. This is a position-stratum feasibility failure; the TT hypothesis remains untested. Seeds 7970001-7970008 are retired local diagnostic seeds. Do not repeat the fixed generator or alter its frozen result. Next use a newly preregistered legal-state generator designed to reach the rare stratum. See `experiments/M-797_peg1_shared_tt_pilot_preregistration.md` and `M-797_disposition.md`.

**H-M804/M805 disposition (Bagless endgame):** Extending all-or-nothing exact search to 7-14 total rack tiles is not feasible under the registered six-second cap: corrected cohort completed 1/8. This rejects that bounded-exact package at this cap, not known-rack search generally. Do not tune or rerun unchanged.

**H-M806 disposition (Anytime integration):** The initial treatment was not recorded because the harness expected seven native return fields while the API returns six. No algorithm inference; seed block retired.

**H-M807 disposition (Common-horizon greedy-leaf bagless search):** M807 passed local feasibility, reaching depth six on 8/8 fresh bag-empty positions with combined rack total 7-14. Total decision wall was 146-4,645 ms; choices differed from default on 6/8. Without an oracle or competitive panel, value remains unknown. Follow up only through a fresh frozen competitive screen, while accounting for omitted pass actions.

**H-M808 disposition (Opt-in integration):** Focused integration and native correctness gates passed. This establishes routing/build/legality behavior, not strategic strength. Keep disabled by default pending an equal-budget competitive evaluation on a suitable host.

**H-M809 disposition (Bagless pass root action):** M808's play-only restricted root omitted a legal action. Encoding pass as the unique empty/non-horizontal key and preserving it through broad-screen pruning passed focused Rust shared-root/independent-continuation parity and interruption checks. The Python bridge returned a native-selected pass and retained legal-play fallback when no iteration completed. This establishes correctness only; strategic value is untested. With an empty bag, exchange is illegal under the engine rule requiring at least seven bag tiles, so plays plus pass cover the legal root action set. Keep opt-in pending fresh equal-compute competitive evaluation.

**H-M810 disposition (Panel reachability):** M808/M809's opt-in bagless route was not wired into the authoritative EX-043 panel. A default-off CLI option now reaches the existing SearchAgent guard and is recorded in panel JSON. Focused mocked panel/match routing and agent-construction tests passed; no Macondo call, game, or seed. This closes integration correctness only, not strength. Colab T4 allocation/cleanup passed a smoke test, but Linux engine/helper preflight and rights to process NWL23 assets in ephemeral cloud remain open.
**H-M817 disposition (Parallel PV scouts):** Parallel non-PV root scouts with serial fail-high re-search preserved serial action/value at fixed depths 1-4 and returned a legal completed-depth incumbent under deterministic interruption. On eight M816 development fixtures, paired actions matched 8/8; wall median ratio 0.846 missed the preregistered 0.75 threshold while geometric process-CPU ratio 0.547 passed 1.35. Two positions showed large node reductions and one similar-node position was about 2x slower, indicating substantial cost heterogeneity. No strength evidence; keep default-off and do not retune on reused fixtures. Next isolate search-work reduction versus worker/task overhead using fresh positions and common-depth telemetry.
**H-M818 disposition (Fresh parallel runtime confirmation):** On eight fresh local bagless states, four-worker PVS action parity was 8/8, median wall ratio 0.9926 (missed <=0.75), and geometric CPU ratio 1.0224. The M817 wall improvement did not generalize; close this worker configuration as an efficiency no-go, default-off.

**H-M819/M821 disposition (Candidate support):** M819 found two of eight cached Macondo references outside width12 `equity_score_union`; both were included at width24 and were the two bagless disagreements in those same states. M820 never reached search because the opt-in guard rejected width24; retire seeds 8200101-8200109 and infer nothing. After a preregistered guard repair, fresh M821 states gave width24 7/8 Macondo-reference agreement versus width12 6/8, with equal median depth, zero fallback, and geometric CPU ratio 1.256. This justifies further testing of a wider bagless candidate set but does not demonstrate strength or efficiency. Keep default width12. Next evaluate a distinct conservation-aware greedy-leaf mechanism, sourced to pinned Macondo/MAGPIE with a clean reimplementation.

**H-M822 disposition (Greedy leaf conservation):** On the preregistered fresh width24 cohort, conservation-on matched Macondo SIMMING 6/8 versus 6/8 control; root actions were identical 8/8, median depth was 6 in both arms, and fallbacks were zero. The registered +1 agreement gate failed. Treatment paired geometric CPU ratio was 1.468. Post-run root diagnosis found zero stuck score in every opponent rack; the heuristic did not affect selected root actions. Reject this unoptimized integration for advancement; preserve it as default-off reference/control. M823 tests an exact single-tile cross-set early exit followed by the same full-generation fallback.

**H-M823 disposition:** Native cross-set fixture passed, but the fresh collector failed at pair zero on missing SearchStats value telemetry. Retire 8230101-8230120; no outcome/Macondo calls. Collector failure, not an algorithm result.

**H-M824 disposition:** Same-depth action/value parity 7/7; treatment reached one additional depth and did not increase fallbacks, but geometric CPU ratio 0.9687 missed <=0.90. No strength inference.

**H-M825 disposition:** Shared-mask reuse preserved same-depth action/value 8/8, median depth 6/6, and fallbacks 0/0. CPU ratio 0.8585 passed the preregistered <=0.90 gate. Local efficiency result only. Post-freeze deadline-guard compatibility correction awaits validation. M826 targets reachable positive-stuck positions.


**H-M826 disposition (positive-stuck conservation stratum):** Sampler feasibility shortfall only: 5/103 eligible states across all 100 preregistered seeds had positive root stuck score, below n=8. No arm/reference decisions ran. Do not infer support or rejection of the valuation hypothesis, and do not extend the frozen block.


**H-M827 / H-M828 disposition (Compute allocation / sampling):** Four standardized rack-composition controls with 32/32 cross-fitting learned the transparent aligned synthetic generator, but on six fresh reachable roots and 64 estimator worlds this exact procedure increased aggregate held-out centered contrast MSE by 8.42%; only one root improved. Reject this frozen estimator/features/sample budget for the M736 depth-two kernel. Synthetic transfer failed; general control-variate methods remain unadjudicated. No SearchAgent integration or strength claim.


**H-M829 disposition:** Infrastructure stop before any sampled rack or native rollout value because support cardinalities were compared after one helper truncated to 12. The Pareto support hypothesis is untested by M829; retire its seed frame.

**H-M830 disposition (Root candidate generation/action support):** Corrected full-union parity passed and six fresh legal roots were evaluated. Score/leave/exposure Pareto support differed in membership but chose the same action as equity-score union in all six roots; held-out value deltas were all zero. Candidate selection median ratio was 3.40x. Close this exact support rule for the tested evaluator/width; no strength inference.


**H-M831 disposition (Compute allocation / sampling):** Exact blank-count strata with hypergeometric weights reduced synthetic aligned best-versus-runner contrast MSE by 13.33%, below the frozen 15% advancement gate. Paired simple-regret gain was positive ([+0.0104,+0.0180]); null penalty remained small (+0.00237, interval [+0.00038,+0.00452]); misspecified blank-vowel interaction also improved; bias <0.008. Close only the fixed 0/1/2 partition and minimum-one proportional allocation at 64 worlds. No real-root test or engine inference. Next candidate is adaptive stratum allocation targeting action-contrast variance.


**H-M832 disposition (Compute allocation / sampling):** Adaptive blank-stratum allocation by estimated centered action-contrast dispersion passed every preregistered synthetic gate. Aligned best-v-runner contrast-MSE reduction was 31.01%; adaptive regret 0.01733 vs fixed 0.03373, paired 95% gain interval [+0.01359,+0.01915]. Null regret penalty was 0.00243; common-mode penalty was 0.00080 and allocation-share TV 0.08327; maximum absolute bias was 0.00329. Preserve as a synthetic mechanism result and proceed only to the separately authorized fresh-root transfer diagnostic. No strength or production claim.


**H-M833/H-M834 disposition (Compute allocation / sampling):** The M832 adaptive blank-stratum allocator passed its synthetic gates but failed both fresh-root transfer tests. M833's late-draw cohort had only one active stratum on four of six roots; centered contrast-MSE reduction was 0.239%, with improvement on 1/6. M834 tested eight first-turn roots with all three strata active; aggregate held-out MSE was 0.668% worse, only 3/8 roots improved, and no root had worse mean reference regret. Close the exact bonus-4 adaptive allocation for the M736 depth-two kernel. Preserve synthetic behavior as a negative-transfer example; do not tune on these roots. No strength or production claim.

**H-M835-T1 disposition (Belief state, rack inference):** The exchange-conditioned exact posterior implementation matched an independent physical-instance enumerator over all feasible exchange actions in five finite fixtures. This validates only the combinatorics and uniform-over-legal-exchange-actions prior. Whether the action likelihood predicts real opponent racks is unknown. Next test robustness to policy mismatch using a preregistered synthetic design; do not connect the function to production or infer playing strength.

**H-M836 disposition (protocol):** Synthetic attempt 02 executed after the required corrected-source freeze command failed; preserve outputs as exploratory only and do not adjudicate the registered gates. The descriptive policy-dependent Brier pattern informs new hypotheses but cannot confirm or falsify M835's real-opponent value.

**H-M837 disposition (Root candidate generation/action support):** A fixed lower-tail opponent-reply support reserve (top12 base plus four best 10th-percentile candidates from P24) changed support but selected the same move as top16 on all six fresh low-branch roots. Held-out delta and P24 regret reduction were zero. Close this exact descriptor/sample budget for the tested regime; do not tune or reuse roots/worlds.

**H-M838 disposition (Search structure / imperfect-information planning):** Observation-keyed ISMCTS shared a single guess node on ambiguous states and chose the exact shared-policy action 32/32 at 10,000 simulations; perfect-information determinization created two hidden-specific nodes and selected its fused action 32/32. Skewed-prior and revealed-state controls passed 32/32. A postrun analyzer mapping defect was corrected against the preregistered explicit action criteria; no algorithm rerun. Synthetic only. Next test bounded Scrabble state construction/feasibility before any strength claim.

**H-M839 preregistered (Search structure; consecutive family count 2):** After a legal root play and tile draw followed by one fixed visible opponent pass, public-observation MCTS will merge physically distinct hidden rack/bag assignments only when the root player's complete observation matches, retain identical legal support inside those information sets, separate changed visible histories, and agree exactly with a duplicate-token weighted oracle on all common second-action score deltas. Diagnostic only; no playing-strength hypothesis. Falsifiers and ten-seed local frame are frozen in experiments/M-839_scrabble_second_decision_preregistration.md.

**H-M839 disposition (Search structure):** Unadjudicated. The local source generator exceeded the registered 60s cap and was interrupted after >90s; no fixture or value was produced. Retire 8391001-8391010 because the touched subset is unknown. The root/second-decision ISMCTS mechanism was not tested. Next substantive family must differ from Search after M838/M839.

**H-M840 preregistered (Belief state / rack inference; Search-family streak reset):** On sequences generated by a persistent latent exchange type, exact joint filtering over (type,current rack) will lower two-exchange current-rack Brier by >=5% pooled and beat a reset-type control on >=2/3 frozen pools, while matching a physical-instance oracle exactly and equaling the reset posterior after one exchange. Synthetic only; no real-opponent transfer claim. See experiments/M-840_persistent_exchange_type_preregistration.md.

**H-M840 disposition (Belief state / rack inference):** Exact persistent/reset posterior outputs matched the physical-instance oracle for all 194 unique pool/evidence/model cases, and the one-observation null passed. Across 144 synthetic episodes, persistent-type Brier improved only 0.0435% pooled (registered gate 5%) and was lower in 2/3 pools; reject the predictive benefit for this frozen policy pair/distribution. Mean true-type posterior was 0.5176. Exact preferred-action disagreement prior mass was 2/15, 29/120, 0 across the three pools, explaining weak identification; do not tune/reuse these episodes. No real-opponent or strength inference.

**H-M841 disposition (Runtime / measurement infrastructure):** Parent-owned direct-child deadline and durable logs passed all frozen gates. This addresses cooperative timeouts only when work runs in a supervised direct child; process-tree cleanup remains untested. M839's frame remains retired. Infrastructure does not advance the substantive-family streak.

**H-M842 disposition (Search structure):** Fresh fixture acquisition passed at seed 8421001/ply 34, but the exact information-set audit did not finish within 120s and persisted no public fixture or values. Operational budget failure; algorithm untested. Retire 8421001-8421010. Future diagnostic must persist public state before enumeration and instrument stages.

**H-M843 disposition (Evaluation / VOI):** Exact synthetic examples distinguish decision value from entropy (irrelevant perfect signal: 1 bit, VOI 0; noisy relevant signal: VOI 5/2), but the runner preceded source freeze. Preserve as exploratory only. No formal hypothesis adjudication or Scrabble transfer claim.

**H-M844 disposition (Opponent action / reply policy):** Frozen synthetic score-greedy-with-lapse rack likelihood was not evaluated: the supervised worker produced no durable output before 30s and was reaped. The stage is unknown. Do not rerun the same fixture or extend the cap. Future work requires a materially different computational design and progress checkpoints before lexicon load, rack move generation, and posterior aggregation.

**H-M857 selected (Evaluation, utility; first family after Search streak 2):** On a frozen seed-free suite of finite action-outcome distributions, a fixed lower-tail CVaR objective over spread will rank the deliberately catastrophic-tail action below a higher-mean alternative in the registered lead/trail fixtures, match an independent exact discrete-CVaR oracle, and remain invariant to common outcome shifts; a mean-spread control must retain its expected-mean ranking. Falsify if any oracle mismatch occurs, no intended tail-driven reversal occurs, a common-shift null changes ranking, or lead/trail fixtures reveal the same pathological preference. Tier 1 only; any Scrabble transfer requires fresh preregistration and equal scenarios. See M-856 slate; no code or data yet.

**H-M844 selection correction:** The selected mechanism duplicated observed-play posterior work in EX-222, M528, and EX-230. This is a selection-audit failure, not evidence for or against the unexecuted M844 candidate. Preserve the original preregistration and resource-stop record; do not rerun or tune it.

**H-M845 (Search structure / state representation; selected for M846 Tier 1):** Main-diagonal board transposition may be a rule-preserving Scrabble automorphism because it preserves letter order along words and exchanges horizontal/vertical axes. If verified, a canonical state key may merge transposed search subtrees. Falsify before benchmarking if board premiums, legal action sets, transitions, or exact values fail parity. Even if correct, reject for this regime if cache reuse is rare or canonicalization overhead erases paired CPU savings. No strength or default claim from Tier 1.

**H-M846 disposition (exploratory synthetic mechanism):** The key preserved legal action sets and exact values on three handcrafted board/rack snapshots. It reduced nodes by 32.09% on two symmetric fixtures and 0% on the asymmetric fixture. Implementation preceded detailed preregistration, so this is not confirmatory; synthetic snapshots provide no reachable-state, CPU, or strength evidence.

**H-M847 (Search structure / endgame transfer):** On fresh reachable bag-empty states with <=6 total rack tiles, main-diagonal value-key canonicalization will reduce transposition nodes often enough to lower paired process CPU by at least 10% without changing exact values/actions. Falsify transfer if fewer than 4/8 roots save >=10% nodes, CPU geometric ratio exceeds 0.90, or any exact value/action differs. A pass would authorize only a later competitive-strength design, not promotion.

**H-M857 preregistered (Evaluation / utility; first family after Search streak 2):** For finite equally weighted terminal-spread outcomes, select lower-tail CVaR at tau=.25 when the current score margin is nonnegative, and upper-tail CVaR at tau=.25 when behind. The frozen lead fixture must choose safe while mean spread chooses volatile; the trailing fixture must choose comeback; independent discrete-tail oracle, fractional mass at tau=.30, common-shift invariance, and deterministic tie behavior must all pass. Any mismatch or failure of a registered action reversal falsifies the mechanism. Synthetic Tier 1 only; no Scrabble transfer or strength evidence. See experiments/M-857_score_conditioned_tail_utility_preregistration.md.

**H-M857 disposition:** Tier-1 passed on the frozen synthetic suite: 20 focused tests passed under 30s; source hashes matched before and after. The treatment selected safe under lower-tail CVaR in the lead fixture, comeback under upper-tail CVaR when trailing, preserved ranking under a common +7 shift, handled 1.5-unit fractional tail mass, and resolved ties deterministically. This validates only the statistic and implementation on constructed distributions. No Scrabble transfer or strength inference. Do not integrate/tune; next test requires fresh local positions and equal paired worlds.

**H-M857 selection correction:** Although the standalone arithmetic tests passed, source/registry audit found native margin_cvar25 plus prior M630/M631 work already test this mechanism. Relabel as redundant implementation validation. Do not transfer/integrate/tune. M631's screen remains descriptive/inconclusive and its confirmation failed before any game. Next hypothesis requires a fresh three-family slate with code-symbol/prior-art auditing.

**H-M859 disposition (Compute allocation / metareasoning):** The exact two-step contingent planner matched an independent oracle on all 12 finite policies and obtained 1 versus 3/4 for myopic/static controls. This supports only the constructed mechanism. No estimate establishes a predictive model for unsampled Scrabble search outcomes, practical compute savings, or move/game-strength improvement. Do not transfer from this fixture alone; require a new preregistered, leakage-safe equal-native-call study with held-out exact action-value references.


**H-M860 preregistered (Search / imperfect-information planning):** On the fixed OUTSIDE(2/3)/INSIDE(1/3) nonlocality game, full-root OOS targeting the minimizing player's current information set with delta=.5 will recover the exact full-game average policy (p0(L)=1/2, p1(l)=1/6, value 5/6) at a lower finite trajectory budget than untargeted outcome-sampling MCCFR, while a local-only solve returns p1(l)=1/2 and has full-game exploitability 1/3. Tier 1 only; details/gates are frozen in experiments/M-860_oos_nonlocality_preregistration.md. No Scrabble transfer or strength claim.

**H-M860 adjudication:** The finite OOS runner met its 16k absolute exploitability gates (16/16) and had a positive 4k paired direction (+.01621; one-sided bootstrap lower +.00378), but missed the registered +.05 practical effect requirement. Post-run review found independent terminal-proposal enumeration and a separate full-tree CFR oracle were absent. Do not count as a verified mechanism pass; exploratory only; do not replay streams or transfer to Scrabble.

**H-M861 preregistered (Belief-state planning):** On a three-state partially observed game with noisy actions/observations, POMCP-style UCT keyed only by action-observation history will recover the exact Bayesian root action in noisy, perfect-observation, and uninformative-channel controls at a fixed sample budget, while a determinization baseline that keys on the hidden state will overvalue information gathering in the noisy case. The source-family distinction from M838 is posterior branching through stochastic observations; see the frozen preregistration. No Scrabble transfer or strength claim.

**H-M861 finite mechanism result: PASSED.** History-only sampled planning chose exact actions 16/16 in noisy/perfect/null channels; hidden-state-keyed control chose SAMPLE 16/16 in noisy although exact Bayesian action was SAFE. Noisy SAMPLE-arm mean was .65136 vs exact .70 and root visit counts 768-4,770/20k. Confirms only this depth-two observation-tree mechanism; root value calibration remains unresolved, and no Scrabble transfer/strength claim is supported. See M-861 disposition.

**H-M862 preregistered (Compute / fixed-budget tree search):** In finite max-min trees with shared hidden-world shocks across root/reply leaf returns, coupling leaf evaluation to common world indices inside tree-aware Successive Rejects (SR-MCTS) will reduce fixed-budget root-action misidentification versus independent SR-MCTS at the same leaf-evaluation cap. Include aligned-shock, zero-shock, and heterogeneous-shock controls; the independent-leaf theorem does not cover the paired treatment. Preregistration fixes a fresh 4x4 tree, aligned/null/heterogeneous shock controls, paired SR-MCTS vs independent SR-MCTS and uniform arms, discovery/confirmation streams, fixed budget, and bootstrap gates. Source freeze v01 recorded; no Scrabble claim.

**H-M862 disposition: NOT TESTED.** Paired-world SR-MCTS never reached its runner because the final frozen focused suite failed on exact float equality in an action-value diagnostic, although action, per-leaf counts, and elimination sequence matched the independent deterministic reference. No registered stream or algorithm efficacy result. Do not repair/replay; retire both unused seed blocks. This adjudicates implementation verification only, not the paired-world hypothesis.

**H-M863 preregistered (Evaluation):** Selecting a continuation policy by maximizing noisy sample means and evaluating that frozen policy on independent outcomes will reduce selected-policy value-estimation error versus reusing selection outcomes at equal total sample work. M863's registered test did not reach its runner: v03 focused tests failed on a work-accounting assertion. No efficacy result; retire labels and do not repair/replay.

**H-M863 adjudication:** UNTESTED due Tier-1 verification/protocol failure. The implementation's control samples use 40 outcomes for each of three policies per root, but the frozen helper counted only the selected policy's 40 observations; the focused work check expected the registered 240 total and failed. No confirmation outcomes exist.

**H-M865 preregistered (Root support / QD):** MAP-Elites on fresh legal low-bag roots will identify higher exact champion-action support regret than descriptor-matched held-out roots. The registered source-feasibility gate exhausted 264 local seeds with 24 eligible roots, only 3 common descriptor cells versus 16 required. No root states or values were saved; QD remains untested. Do not relax eligibility or extend/replay this frame.

**H-M865 adjudication:** Source-frame feasibility failure, not mechanism falsification. M740's one-seed infeasibility is now corroborated by a distinct wider frame under the same strict low-bag eligibility/descriptor bounds, showing 24/264 eligible games and narrow descriptor coverage. Retire 8651001-8651264; cancel conditional uninvoked 8652001-8653200. No strength evidence.

**H-M867 preregistered (Data/opponent population):** At equal local-game counts and paired initial tile shuffles, a fixed four-profile Greedy/Heuristic population will produce at least four descriptor cells represented in both seed parities and at least two more common cells than a fresh Greedy-vs-Greedy control. M865 is contextual only and is not used as a comparison cohort. Source metadata only; no root-state, value, or strength claim.

**H-M867 adjudication (Data/opponent population): FAILED registered source-coverage gate.** The four-profile treatment had 1 parity-common descriptor cell vs 2 for fresh GG control; both union coverages were 4 and identical. Eligible rates were 10/128 vs 9/128. Do not add profiles, extend seeds, or replay. This rejects only the fixed population/budget mechanism; M865 QD remains untested. No states, values, or strength outcome.

**H-M865 post-run correction (protocol/design):** its >=16 common-descriptor-cell gate was impossible. Eligible board occupancy is fixed at 84/85; bag-1 hidden-world support is at most 8; bag-2 support at most 36. With three play-count bands, total feasible descriptor support is at most 9. Retain observed 3 common cells as descriptive data only; withdraw the inference of narrow source coverage. Do not replay/relax. M740 used the same impossible descriptor-cell threshold; its one-seed fixture failure remains separate. QD remains untested.

**H-M868 selected for M869 Tier 1 (Root candidate generation/action support):** Goal-conditioned search over legal, observation-constrained trajectories can find replay-verifiable reachable public states in predeclared attainable feature regions that passive fixed-policy sampling misses. Seedless bounded prototype; success requires independently replayed legal history, tile/observation invariants, and descriptor recomputation. A witness proves feasibility only; no coverage, regret, or strength claim. Falsified at Tier 1 if no witness is found within the frozen cap or any hidden-information/invariant violation occurs.

**H-M869 preregistered (Root candidate generation/action support):** A bounded MAP-Elites search over policies whose move choice depends only on the acting `PublicView`, archived by the attainable descriptor cells they generate, will exceed fixed Greedy-vs-Greedy held-out parity-common coverage at equal game counts. Exact hypothesis, policy grammar, archive, 64 discovery/32 held-out seed split, <=9 cell bound, >=3 and +1 gate, and one-shot protocol are frozen in `experiments/M-869_qd_policy_source_preregistration.md`. No implementation freeze or game results yet.

**H-M869 adjudication (Root candidate generation/action support): INITIAL QD ARCHIVE EMPTY.** The frozen eight phase-conditioned public-view programs yielded 0/32 eligible roots; paired Greedy controls yielded 2/32, at two distinct cells. The registered rule stopped before children/held-out; the advancement gate is not applicable. This rejects the initialization/program/budget bootstrap, not QD variation or general source search. No root state/action/value persisted. Retire full 8691001-8691096; no replay or tuning on these labels. The sparse control hits make event rarity versus policy behavior unresolved.

**H-M871 preregistered (Root candidate generation/action support):** On fresh seeds, archive seeding with exact Greedy then structurally mutating only its late-bag decision rule will yield >=3 parity-common held-out descriptor cells and at least one more than same-seed Greedy control at equal held-out game counts. The hypothesis directly addresses M869's empty phase-policy archive; it does not reuse M869 rows/seeds. Full protocol/gates in `experiments/M-871_greedy_seeded_qd_source_preregistration.md`. M872 family rotation required after this second consecutive Root test.

**H-M871 disposition (Root candidate generation/action support): INVALID PROTOCOL — seed binding.** v02 focused tests passed and all frozen source hashes matched, but the runner invoked retired 8711001-8711160 rather than the amended reservation 8712001-8712160 because its hardcoded seed constants were unchanged. Quarantine the raw files and do not analyze the candidate-performance fields; this yields no support for or against Greedy-seeded QD. Both blocks are retired and M871 is closed. M872 is Runtime infrastructure, not a Root repeat.

**H-M872 disposition (Runtime/correctness): PASS — seedless reservation guard.** All 5 frozen hashes matched; focused tests 8/8 in 0.23s under Python 3.13.14. Stale-schedule mismatch, wrong/out-of-range slots, duplicate use, and factory-exception consumption behaved as preregistered. No game seeds or strength evidence. Existing runners are uncertified until integrated and separately frozen. Infrastructure only; Root-family streak remains two.

**H-M873 selected (Belief state / rack inference):** Public positions with greater counterfactual action disagreement across plausible hidden racks and opponent policies will yield more informative held-out observations and improve posterior rack/style scoring versus phase/action-count-matched random positions. Motivation: M840's chosen pools had weak action identifiability; M844 failed before data. Novelty condition: implement an active state selector, not a passive posterior retune. Must audit prior code, split templates before selection, preregister proper scoring rules, and bind every game call to M872's manifest guard. No seeds reserved yet.

**H-M873 Tier 1 disposition (Belief): PASS — exact finite information mechanism.** All six hashes matched pre/post; 12/12 tests in 0.19s. MI and posterior matched independent exhaustive oracles, including rack marginalization and a confounding null; expected log-loss reduction equaled information gain. This is not Scrabble reachability, calibration, or strength evidence. Next transfer only after a feasible reachable public-state design and M872 seed-guard integration.

**H-M873 selection correction and tier boundary:** The initial slate wording about counterfactual rack/action disagreement was narrowed by the prior-art audit before implementation. The preregistered Tier 1 only tests exact mutual-information arithmetic for actively ranking public contexts after marginalizing hidden racks. M873 Tier 1 passed but has no Scrabble transfer or strength result. Do not interpret the finite fixture as evidence for active context selection in real play. Any transfer requires fresh discovery/held-out contexts, proper posterior scoring, a matched random acquisition control, and M872 seed-guard integration.

**H-EX-257 disposition (Runtime / representation): FALSIFIED PRACTICAL SPEED PREDICTION ON REGISTERED SYNTHETIC WORKLOAD.** Eagerly deriving all candidate child contexts was predicted to reduce complete synthetic reply work by at least 10%. Exact reply outputs and build/reuse counts matched, but geometric treatment/control timing was 1.0150, missing the <=0.90 gate. EX-256's context-construction microbenchmark was not predictive of full reply work. Do not tune/repeat this mechanism; remove eager search pre-priming. This is not a general slowdown or strength result. See EX-257 preregistration/results/disposition.