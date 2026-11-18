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
