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
