# Research log

## 2026-10-10

Environment first, then sources, then code. Internet search and page retrieval worked. Compilers for Rust, C++, and Go did not.

The engine literature that we could actually open agrees on a pipeline: generate every legal move, rank by score plus a leave value, then spend simulations on the top of that list. Sheppard's 2002 abstract is explicit that a chess tree does not fit, because the opponent's rack is hidden and the branch factor is large. Quackle and Macondo both document a short Monte Carlo (about two plies) rather than a full-game tree. The 2025 BestBot post, seen only as a search snippet, says their tests preferred five plies and that they prune with a t-test. That is a hypothesis to copy only after our own two-ply runner is fast enough to test the depth. It is not a result we measured.

GADDAG is the published fast generator (Gordon 1994, used by Quackle and Macondo). The first generator here is a trie walk limited to anchor lines. It was chosen because it is small enough to check against an independent enumerator. At about 40 ms and a few hundred moves on ENABLE, it is fast enough for one-ply matches and slow for large simulations. D-003 records the revisit condition.

CSW24 was not fetched. ENABLE was, under the public-domain statement in R-09, and every result in `BASELINE_RESULTS.md` is an ENABLE result.

No paper in this log was used as source code.


## 2026-11-08 - Root-action screening and best-action identification

M-368's full-legal depth-one screen improved exact-best coverage from 7/8 to 8/8 solved roots but had +0.25 mean paired regret (95% game-cluster CI [0.0, 0.75]); the low-score-rank false selection shows that wider candidate coverage alone does not guarantee better recommendations. M-369 preregisters a protected portfolio: keep static score top-eight moves and add non-overlapping PEG top-eight moves before deepening, under the same clock. This is a hedge against premature candidate elimination, not a confidence-bound algorithm.

External transfer reviewed: Kaufmann & Koolen, *Monte-Carlo Tree Search by Best Arm Identification*, NeurIPS 2017, https://papers.neurips.cc/paper/7075-monte-carlo-tree-search-by-best-arm-identification.pdf. Their mechanism propagates confidence intervals from bounded i.i.d. stochastic leaf evaluations through max/min nodes, then uses root best-arm identification. The assumptions are not met by Mitsake's deterministic truncated PEG values, so no interval guarantee transfers directly. Garivier, Kaufmann & Koolen, *Maximin Action Identification: A New Bandit Framework for Games*, COLT 2016, https://proceedings.mlr.press/v49/garivier16b.html, similarly studies stochastic sequential action-pair outcomes and LUCB/racing. These sources motivate the root-action allocation framing but are not evidence that the protected-set mechanism works. No source code was copied. The M-369 diagnostic implementation is complete and its candidate-union invariants passed targeted Rust tests; the fresh collection has not begun.


### Open-source Scrabble-engine transfer note - BestBot/Macondo (2026-11-08)

Cesar Del Solar's May 4, 2025 BestBot article describes a five-ply Monte Carlo policy for most turns, with a periodic Welch t-test that prunes moves judged unable to win so surviving moves receive more simulations; it also describes a fully exhaustive alpha-beta endgame when the bag is empty. The post reports its own testing conclusion that five plies performed best, but gives no numerical comparative table or detailed test distribution in the page inspected, so treat that as an implementation report rather than independently verified evidence. Source: https://blog.woogles.io/posts/2025-05-04-the-mathematics-and-algorithms-behind-bestbot/ (accessed 2026-11-08).

Transfer candidate: a sequential statistical elimination rule could match Mitsake's fixed compute to root-action uncertainty in the midgame. Its assumptions would need to account for paired/common-random-number rollouts, correlated move values, hidden racks, and repeated looks; naive repeated Welch tests could over-prune. Smallest useful study: on preregistered states with high-budget reference move values, measure false-elimination rate and simple regret under a fixed per-position budget before any match panel. This is parked: Mitsake has already tested several root-allocation families (including UCB-V, WU-UCT, and Gumbel/halving variants), so the next attempt needs a genuinely new stopping/error-control mechanism and an audit of the prior outcomes. No Macondo/Quackle source was copied; the current M-369 package tests the separate late-game protected candidate portfolio.


### Macondo source-level stopping rule (pinned 2026-10-30 master)

At commit `f262fef01f93d89715c506e082bde5278f3ed306` (master dated 2026-10-30), `montecarlo/stopping_condition.go` implements an `AutoStopper`: default checks every 128 simulations, minimum 128 samples before pruning, candidate UCB versus leader LCB with `c = sqrt(2 ln(K/delta))` over active arms, and a simulation ceiling `2000 + 625 * maxPlies`. It also has a similar-play cutoff after 750 iterations and a near-win-probability-boundary equity tiebreak. This source is GPL-3.0; only the described mechanism is recorded, and no code is copied. The exact code is pinned at https://github.com/domino14/macondo/blob/f262fef01f93d89715c506e082bde5278f3ed306/montecarlo/stopping_condition.go.

An unexpected version difference: Del Solar's May 2025 BestBot post describes a Welch t-test cutoff, while the newer source uses UCB/LCB pruning. The blog and code may describe different versions or levels of detail; use the pinned implementation for source-level claims. The source comment calls its bounds time-uniform, but the visible `c` formula and repeated checks deserve an independent coverage audit rather than blind transfer. A candidate Mitsake experiment would first simulate false-prune/familywise rates under repeated looks with bounded correlated move returns, then compare a confidence-sequence stopping rule with uniform allocation on fresh NWL23 states. This is distinct from the already harmful UCB-V and WU-UCT allocators (EX-260/272), but remains parked until M-369 is disposed and the repeated-look guarantee is checked.


M-370 disposition: the independent Bernoulli repeated-look audit did not support the 5% false-prune concern (maximum Wilson 95% upper endpoint below 0.67% across 27 cells). In a 1-point-gap, 50-arm condition, only 24.08% selected the true best, but single-final and alpha-spending controls were equally weak. This indicates difficulty resolving small gaps under the modeled budget, not a demonstrated stopping-rule advantage. Full transfer remains parked because Macondo/Scrabble arm correlations and hidden-rack draws were not modeled. See `experiments/M-370_macondo_stopping_rule_audit_results.md`; no source code was copied.

### Paired-difference confidence-sequence transfer (reviewed 2026-11-08; parked)

Howard et al. (Annals of Statistics 2021, https://doi.org/10.1214/20-AOS1991; preprint https://arxiv.org/abs/1810.08240) develop nonasymptotic confidence sequences, including empirical-Bernstein and martingale bounds, with validity uniform over time under their stated conditions. Ham et al. (2023, https://arxiv.org/abs/2302.14136) provide design-based intervals and confidence sequences for arm means and pairwise differences under adaptive assignment, conditioning on finite potential outcomes; their main assumption includes action-selection probabilities bounded away from zero and one. Gupta, Joshi & Yağan (2021, https://arxiv.org/abs/2109.04941) use C-LUCB with supplied pseudo-reward upper bounds on conditional arm means; correlation alone is insufficient.

Potential new mechanism: for each independently sampled hidden-rack world, evaluate active root candidates on the same world, form paired return differences `D(i,j)`, and use an anytime-valid bounded empirical-Bernstein confidence sequence with familywise control over candidate pairs. Eliminate `i` only when a paired lower bound for `mu(j)-mu(i)` is positive; keep a fixed compute ceiling and return the current empirical best if unresolved. This differs from EX-015/016, which tested CRN sampling itself without a strength improvement, and from UCB-V/WU-UCT/Gumbel allocators, which changed sample allocation without paired anytime-valid difference bounds. The benefit is a testable variance reduction in the paired difference, not an assumed benefit from correlation.

Falsification study, only after M-369 disposition: preregister correlated bounded potential-return vectors with positive, zero, and negative pair correlation; include ties, small gaps, heteroscedastic arms, and without-replacement world generation. Compare paired-difference CS elimination against independent-arm CS and fixed uniform evaluation at equal rollout cost. Primary outcomes are familywise false elimination of the true best and simple regret; report budget-to-identification and unresolved rates. Calibrate on development distributions, then test the frozen rule on held-out distributions before any Scrabble-position or match study. Main risks: payoff bounds too wide, K-squared comparisons, allocation violating design-based positivity, and mismatch between simulator return distribution and actual play. No source code is copied; this direction remains parked until the active M-369 diagnostic is disposed.

### M-371 result — paired-difference CS calibration

The corrected, frozen bounded potential-outcome audit completed in 549.922 seconds: 1,000 replicates in each of nine cells (8 arms; gaps 0/.02/.06; common-noise variance fractions 0/.5/.9). There were zero eliminations of any truly optimal action. The Wilson 95% upper endpoint was 0.383% in every cell, below the familywise 5% calibration threshold. At gap .06, mean stopping worlds were 995.6, 871.3, and 706.4 as common-noise fraction rose from 0 to .5 to .9; at gap .02 the rule used the full 1,024-world budget. This is calibration under the specified bounded iid world generator only. There was no independent-arm confidence-bound comparator, and zero observed regret is not strength evidence. See `experiments/M-371_paired_cs_results.md`; no Scrabble seeds or source code were used.

### M-372 result — held-out synthetic comparator

Paired CS, independent-arm CS, and fixed uniform sampling were compared over 8 held-out bounded cells (500 replicates each, 8 actions, max 8,192 action evaluations). No false-best eliminations occurred in any method/cell (zero-event Wilson upper .762% per cell). At gap .06, paired CS used 15.9% and 29.6% fewer evaluations than independent-arm CS under same-sign common noise fractions .5/.9; savings under mixed-sign loadings were 5.1% and 9.3%. All methods selected the best in all 2,000 clear-gap replicates. At gap .02 all methods used the full budget; regret differences were near zero. This supports a synthetic compute-efficiency mechanism only; no gain in selected action or real Scrabble transfer is established. See `experiments/M-372_paired_vs_independent_cs_results.md`; no source code copied.

M-373 transfer question: existing Rust paired trial mode generates shared hidden-rack/draw worlds across candidate actions and stores each candidate's return vector in aligned trial order. The live return values are not surfaced to Python. A low-risk next diagnostic is a fresh empty-bag NWL23 cohort, M-310-gated, using the existing fixed-world `diagnostic_depth2_trial_value` API to evaluate the same sampled legal opponent racks for each top-12 action. Measure paired covariance, `Var(X_i-X_j)` relative to `Var(X_i)+Var(X_j)`, and observed range across roots; do not claim anytime coverage because a certified utility bound is not established. Previously rejected EX-015/016 tested CRN play policies, not this statistical stopping rule, but remain important risks and must inform interpretation.


### M-373 result ? empty-bag rack worlds are degenerate

The 40-game M-357 cohort (seeds `20266519-20266558`) completed in balanced seats and passed M-310: 471 valid turns, all 471 unseen-multiset checks passed, no excluded games or privacy violations. Eight selected empty-bag roots completed. At bag zero, the public unseen multiset is exactly the opponent rack, so each root?s 64 sampled ?worlds? were order permutations of one rack multiset. Every candidate return had zero across-world variance; paired-difference spans were zero and variance ratios undefined. Classify this as a design/feasibility failure, not evidence against paired-world variance reduction when tiles remain in the bag. The analyzer?s output-only `range(12)` bug was corrected after its first failed, artifact-free invocation; details and hashes are preregistered. Do not repeat empty-bag sampling for hidden-rack uncertainty. Next useful test must select bag-positive roots and leave the residual unseen tiles as the stochastic draw bag. See `experiments/M-373_paired_return_covariance_results.md`; no production or strength claim.


### M-374 preregistration ? bag-positive covariance

The M-373 empty-bag audit found that hidden opponent-rack uncertainty vanishes when the bag is empty. M-374 therefore targets fresh bag-positive roots (bag 1?20, combined racks 7/8), one earliest qualifying root per game. It samples 64 opponent racks from the public unseen multiset and leaves the residual tiles as the draw bag for the fixed-world native evaluator. M-373 roots/outcomes are excluded. Primary descriptor is the median over roots of the fraction of pairs with positive shared-world covariance; minimum eight complete roots, bootstrap median (10,000 resamples, seed 3740001). Fresh 40-game M-357 cohort seeds `20266559-20266598`, four-hour collection cap, no retries. No strength/CS claim. Implementation and supporting source hashes are frozen in `experiments/M-374_bag_positive_return_covariance_preregistration.md`.


### M-374 collection interruption

Collection was stopped when the user explicitly paused the research goal. Preserve the partial observation trace `experiments/traces/M-374_paired_covariance_observation_20266559.jsonl` (644 rows, game indices 0-27, seeds `20266559-20266586`). The scheduled 40-game cohort is incomplete; no M-310 audit, analyzer, or outcome inference was performed. The frozen protocol disallows retry/substitution, so retire the full reserved block `20266559-20266598`. On resume, preregister a fresh cohort beginning at seed `20266599` before collecting.


### M-375 preregistration and cross-domain transfer

M-375 is a fresh, independent replication of the bag-positive paired-return covariance diagnostic, not a completion or extension of M-374 data. It reserves seeds `20266599-20266638` and freezes the same root criteria, 64 shared legal rack/draw worlds, minimum eight complete roots, median pairwise variance-saving fraction threshold >0.5, and no strength claim. M-374's partial cohort is retired and excluded without audit or analysis. External sources: Yadav et al. 2026 (arXiv:2605.04732) propose depth-dependent CRN coupling for rollouts under policy agreement beyond depth; Wright & Ramsay 1979 document that CRN can induce negative response correlation and increase variance; Kleijnen 1988 advocates analyzing the general covariance matrix. M-375 measures empirical covariance rather than assuming the CRN benefit. Full source transfer, assumptions, and URLs are in `experiments/M-375_bag_positive_return_covariance_preregistration.md`.


### M-375 design failure and corrected M-376 preregistration

M-375 completed 40 fresh games and passed M-310 (485/485 unseen-multiset checks, no privacy violations), but its inherited 7/8 combined-rack filter found zero bag-positive roots. A public-telemetry support count found 107 turns with bag 1-20 and combined rack size 14, spanning all 40 games. No M-375 candidate return/covariance/move-quality values were analyzed. M-376 preregisters the corrected full-rack sum 14 condition on fresh seeds `20266639-20266678`, keeping all world-sampling and decision thresholds unchanged.


M-389 disposition: 32 complete reused roots; 48-way candidate pool failed to improve regret over the 12-way pool under equal 96-call budgets (+1.451, 95% CI [?0.618,+3.730]). M-390 protected-incumbent study reached 0 complete roots before 2h cap; no inference. Next: M-391 process-level timeout isolation and native-call throughput audit.

### M-447/M-448: slate-width timeout stratum produced no signal

The fresh mobility cohort produced 22 eligible validation rows across 11/15 games. All baseline and M431 exact solves completed; actions and regret matched on every row (maximum latency 1.449s). This is a preregistered no-signal because no timeout activated, not a falsification on difficult roots. Candidate slate width >=16 is inadequate alone.

### M-449: development exact-complexity descriptors

On nine M447 training rows from five games, one-ply summed opponent reply counts had descriptive Spearman rho=.650 with exact nodes, compared with .353 for ranked slate width; rack size was similarly associated (.685). The descriptor missed substantial complexity variation, including a 6.170s/229,303-node root with only 4,729 summed replies. Treat as a feature lead only. No held-out confirmation, timeout classifier, strength claim, or production change. See `experiments/M-449_exact_complexity_discovery_results.md` and row-level JSON.

### M-450: reply-sum complexity descriptor failed held-out replication

Fifteen fresh mobility games produced 19 eligible states in 13 groups. Reply-count-sum rho=.460 did not beat slate-width rho=.467, far below the preregistered +.10 difference. Rack size/board occupancy and score spread were more associated descriptively, but the sample does not support a calibrated predictor. Public audit wrote a passing artifact and then raised a post-write console-summary KeyError because the validation-only cohort had no training split; the audit JSON passed with 13 groups and complete hashes/privacy fields. This is a tooling defect, not a cohort-integrity failure.

### M-451/M-452: alpha-beta root-order mechanism, then held-out failure

Source inspection found fresh exact roots begin with empty history scores, so action order initially follows GADDAG generation order. M451's four-mode ablation on nine M447 training states preserved exact utility/legal returns. Actor-aware score-first reduced nodes 9/9 (geometric ratio .427); score-last worsened them. M452 froze score-first and tested the 19 M450 positions: utility remained exact, but geometric node ratio was .968 and only 6/13 groups improved, missing both promotion-to-next-stage thresholds. This supports root-order sensitivity but rejects the static score-first rule as a general speedup. R-63 documents the transfer sources. Next investigate iterative-deepening/PV-informed internal ordering on fresh development data; no default change.


### M-398 ? paired finalist displacement gate (2026-11-09)

The paired studentized lower-bound rule did not validate the protected challenger schedule on the M-396 reused roots. With six shared finalist worlds and a 4.032 threshold, no challenger passed. Gated selection reduced mean regret versus unconditional protected final-mean choice by 1.405 points, but the 95% root-bootstrap interval crossed zero and the preregistered two-point signal failed. Gated regret remained 2.616 worse than narrow12. Six of 40 roots hit the 120-second cap; 34 completed without implementation/integrity errors. No strength inference. Preserve as a negative result. Next fresh-root test increases finalist evidence and limits the finalist set to one challenger plus incumbent; do not tune on this reused cohort. See M-398 report and manifest.


## M453?M459 ? Ordering experiments and failure lineage (2026-11-12)

Actor-favorable root scoring showed a development node signal that failed its fresh cohort (M451/M452). History and score variants likewise failed to generalize (M453/M454). Full two-ply root ordering reduced node counts but paid substantial prepass and tail costs (M455). A fresh cohort gate failure (M456) yielded no exact evidence; M457 then caught a copied supervisor wiring error before data collection and was retired without reusing seeds. M458 passed public coverage, preserved exact utility/legal behavior, and showed average node/runtime improvements for bounded K values, but all violated the preregistered worst-group ceiling. The large adverse cases are genuine node-count regressions, not wall-clock noise alone. M459's fixed rank displacement constrained the tail but removed node savings and increased aggregate runtime. Current evidence rejects static ordering and static displacement caps as general solutions. Next investigate a cheap, prepass-bounded selection trigger that permits broad two-ply ordering only when its shallow estimate improves on the baseline-first action; evaluate that trigger as a new development hypothesis and require a fresh cohort before any confirmation claim.

## M460 — Selective trigger diagnostic (2026-11-12)

M460 compared baseline, ungated K=8, and a trigger that reordered only when the best screened two-ply utility beat the baseline-first action. It reused all 36 M458 development positions; all outputs were legal and exact utilities matched. Gated K=8 wall GM .925, node GM .761, 12/18 groups improved, maximum group ratio 3.163. Node ratios exactly matched ungated K=8; thus the proposed screen failed to reject harmful ordering in practice. No fresh confirmation or production change. Next investigate baseline-first preservation with two-ply ordering among remaining moves.

## M461–M462 — Baseline-first ordering failure and PVS signal

M461 kept the baseline-first action fixed before reordering remaining roots. K=32 reduced node GM to .819 but missed runtime/tail gates (wall GM .915, worst group 2.32); K=8 was neutral. M462 shifted from ordering to root-level minimal-window search: first action full-window, later actions null-window with full re-search when they beat the incumbent. On the same development positions it preserved exact results and passed the screen (wall GM .766, nodes .735, 15/18 groups, worst group 1.30). Advance to a completely fresh validation cohort. The method follows minimal-window/PVS theory ([Marsland and Schaeffer 1985](https://ijcai.org/proceedings/1985/210)); Macondo documents alpha-beta endgame search with transposition tables and aspiration windows ([Macondo how-it-works](https://domino14.github.io/macondo/howitworks.html)). No source code was copied.


## M463 ? Fresh PVS timing validation

M463 collected 20 new validation games, passed its public audit with 19 eligible positions across 14 game groups, and compared baseline exact alpha-beta with root PVS. All actions were legal and exact utilities matched. PVS wall GM .851, node GM .823, 12/14 groups faster, worst group 1.089; validation gate passed. The remaining practical question is deadline-bounded exact solving: normal EX-182 exact calls are unbounded, while deadline-limited calls use a separate solver. Next preregister a bounded PVS diagnostic before any broader game panel. No default/champion change.

## M465 — Bounded PVS validation is inconclusive (2026-11-12)

A fresh 60-game cohort yielded 94 exact positions in 45 groups. Every move was legal and each completed result matched the exact oracle. PVS completions exceeded baseline by 2, 4, and 3 at 100/300/1000ms, with no baseline-only completions; however, 41–43 groups tied and Holm-adjusted sign tests were .250/.1875/.250. The registered gate failed. This distinguishes a correctness pass from insufficient behavioral evidence: M464's completion signal remains unconfirmed. The audit/analyzer gate-name typo was corrected before outcome analysis in a copied runner; frozen inputs stayed intact. Do not Macondo-screen this candidate on M465 alone. Consider one larger fresh replication to raise discordant-group count, without changing candidate or analysis. See the full report and erratum.

## 2026-11-12 � M467 deadline feasibility failure

M466 passed its fresh bounded-PVS replication (533 eligible positions, 267 groups), permitting one five-game Macondo exploration screen. M467 mode 0 control telemetry breached the frozen 1,200 ms total Mitsake decision cap on 9/16 early decisions (maximum 1,459.9 ms). Stopped before treatment. No strength comparison is available; all five reserved seeds are retired. The next research step is causal timing isolation on fixed public states, separating candidate generation, rollout, and exact solver time and checking how the soft deadline maps to the native cap. Artifacts: M467 freeze, partial JSONL, and results report.

## 2026-11-12 � Warm deadline feasibility established; M471 registered

M468 found 250ms reserve reduced fixed-state overruns (8/16 to 1/16) but failed; the first control call was cold. M469's warm 300ms reserve had zero treatment overruns but the 8-state cohort produced only two control overruns. M470 tested 32 states across four fresh greedy trajectories, with one native/trie warmup measured outside timed calls: 0ms reserve overran in 10/64 decisions (max 1,464ms); 300ms reserve overran in 0/64 (max 1,084ms). This supports a matched-budget Macondo screen only. Added opt-in panel warmup and tested it. M471 is frozen for five paired Macondo-simming games on 20268136-140, same 1,200ms deadline and 300ms reserve in both arms, with root order 0 vs 13. See M468-M471 artifacts. No promotion or default change.


## M478 - posterior action value (2026-11-12)

A 5-state/25-pair public-state diagnostic found posterior-induced root actions had no lower median regret under a one-reply reference. The posterior changed 20% of actions, with mixed cross-evaluated outcomes. Do not treat TVD convergence or move changes as decision value. Next test candidate-comparison variance under shared posterior worlds while holding the marginal rack distribution fixed.

## M479-M481 - paired posterior-worlds diagnostic and deadline defect

M479 tested common posterior rack worlds but its native loop did not stop iterating after the search cap. This produced 7,725 fallback evaluations and 18/25 overruns, invalidating the equal-budget interpretation. M480 added a boundary stop: finish the current shared world for all root candidates, then stop before another. On the same pairs, fallback calls fell to 226 and max overrun from 5,386ms to 193ms. M481 reran the frozen regret comparison after the repair; compute validity passed, but only one of five state medians improved (mean state-median regret delta -0.209). Close the broad CRN hypothesis. Investigate what distinguishes the consistently responsive state before considering any state-conditional policy. See M479-M481 result reports and freezes.

## External transfer notes for M482 - decision-theoretic value of computation

Russell and Wefald, ?Principles of Metareasoning? (Artificial Intelligence, 1991), formalize choosing computations by their expected effect on the final decision relative to computational cost. Scrabble transfer: posterior entropy or particle count is not itself a reason to spend more inference time; the useful quantity is whether uncertainty over opponent racks can change the selected root action enough to repay the lost search budget. Smallest falsifiable study: on public held states, measure whether cheap pre-decision descriptors predict posterior-induced action leverage under a fixed independent reference, split by game group before evaluating outcomes. Source paper: https://doi.org/10.1016/0004-3702(91)90015-C (primary paper copy: https://iiif.library.cmu.edu/file/Newell_box00014_fld01011_doc0001/Newell_box00014_fld01011_doc0001.pdf).

Brown and coauthors, ?Opponent Modeling in Scrabble? (IJCAI 2007), model hidden-rack beliefs from the likelihood of observed moves under candidate racks. Its transferable mechanism is action-conditioned belief weighting over legal plays; its limitation for mitsake is that improving predictive likelihood does not establish decision value, as M478/M481 illustrate. Source: https://ijcai.org/proceedings/2007/239. No source code was copied.


## External transfer notes for M483 - best-arm identification and sparse decision sensitivity

Russo, *Simple Bayesian Algorithms for Best-Arm Identification* (Operations Research 2020; DOI 10.1287/opre.2019.1911; primary author PDF https://djrusso.github.io/docs/best_arm_identification_body.pdf) distinguishes probability that a move/design is optimal from the expected utility gap when it is optimal (top-two value sampling). Transfer: report posterior-vs-uniform action-change probability and conditional leverage separately; do not collapse a sparse switch event into OLS on mostly-zero leverage. Caveat: this is a diagnostic-label idea only. M415 already tested a Top-Two Probability allocation and failed, so no allocation algorithm is being proposed or copied. Smallest falsifiable next study: fresh game-group holdout for cheap public descriptors predicting the fixed one-reply reference switch event, with a prevalence-only baseline, PR metrics, and a minimum event count declared before evaluation.

Brown et al., *Opponent Modeling in Scrabble* (IJCAI 2007, https://ijcai.org/proceedings/2007/239), bias sampled racks using likelihood of the observed play and report a 630-game Quackle-era comparison. Transfer: rack inference can affect play, but empirical magnitude is tied to their opponent/evaluator and must be retested on the current NWL23 Macondo domain. M478/M481/M482 support separating belief fit, action change, proxy regret, and general game strength. No source code copied.

### M500 (2026-11-12): Direct matchup estimate and seat anomaly

The frozen 200-game EX-182 vs Macondo v0.13.9 default-transformer cohort completed cleanly: W/D/L 88/2/110, mean Mitsake spread -7.73, SE 6.62, t95 [-20.71,+5.25]. This is inconclusive under the preregistered Macondo edge rule (mean <= -8 and upper bound <0). The exploratory opponent characterization is separate from the official v0.13.8 court. A balanced split had seat means +9.78 when Mitsake started and -25.24 when second; this may be ordinary seat value or interaction and needs a fresh, properly blocked design. Next audit seed/deal generation under seat reversal before preregistration. Details: `experiments/M-500_macondo_tf_200game_characterization_results.md`.


## M506: isolate opening rack assignment from seat order (2026-11-13)

Hypothesis: first-move advantage remains after each agent's opening rack is held fixed across the seat swap. Frozen sample: 200 paired seeds, EX-182 vs Macondo v0.13.9 FAST_ML_BOT/macondo-tf, with rack and ordered-bag SHA-256 fingerprints. Implementation adds opt-in rack swapping in the paired-seat collector and logs fingerprints on all turn events. Syntax, CLI, Game tile-invariant, consumed-seed two-game technical pair, and frozen-input hash checks passed. A missing `MACONDO_DEFAULT_LEXICON=NWL23` broke the first technical attempt before a completed game; the corrected setup passed and the configuration was added to the preregistration/freeze.

Collection interruption: segment 3 process/session disappeared after 80 terminal games plus one partial game for seed 20269518. Retired that pair, continued only the nine untouched registered seeds in separate artifacts, then completed segment 4. Outcome-blind integrity audit passed for 199 pairs/398 terminal games, all rack/bag fingerprints, no truncations in completed runs, and 6,927.1 seconds total. No replacement/retry. Attrition-aware analysis (correct df=198) gave conditional start-minus-second +21.21, CI [+3.05,+39.36]; M505-minus-M506 component +5.45, Welch CI [-22.88,+33.79]; pair-average -11.32, CI [-22.15,-0.49]. Exact 200-pair gate not completed; no promotion or general strength claim. Artifacts: preregistration, freeze, segment 1/2/3/continuation/4 telemetry and reports, interruption deviation, attrition analyzer/result.

External source transfer: Cowling, Powley & Whitehouse (2012), *Information Set Monte Carlo Tree Search*, DOI 10.1109/TCIAIG.2012.2200894, identifies strategy fusion and determinization-level budget fragmentation; transferable mechanism is to aggregate choices/statistics at the acting player's information set and test against an exact small-game oracle. The 2007 IJCAI paper *Opponent Modeling in Scrabble* proposes Bayesian likelihood weighting of opponent rack hypotheses from move selection; its reported Quackle/TWL06 result is old and does not override M494/M495's inconclusive NWL23 Macondo outcome comparisons. Next research: inspect whether Mitsake's deeper reply continuation conditions decisions on hidden rack information that the acting simulated player could not observe; generate a small exact counterexample before designing any strength experiment. Source links: https://doi.org/10.1109/TCIAIG.2012.2200894 ; https://ijcai.org/proceedings/2007/239 .


## M507 - imperfect-information response repair (2026-11-13)

Transfer source: Cowling, Powley & Whitehouse, ?Information Set Monte Carlo Tree Search,? IEEE TCIAIG 2012, https://doi.org/10.1109/TCIAIG.2012.2200894. Mechanism applied: aggregate decisions at the acting player's information set to avoid strategy fusion across hidden outcomes. This is a narrow transfer, not an ISMCTS implementation. The legacy EX-224 branch in `mitsake/scrabble_native/src/search.rs` passes a root hypothetical post-refill rack into simulated opponent reply minimization. The M507 expected mode samples eight shared residual-bag worlds, draws opponent refill before root counter refill, and selects one response by expected counter-score minus reply-score. Synthetic exact oracle and source audit passed; no external code copied. Evidence is recorded in `experiments/M-507_native_information_set_repair_results.md` and the implementation freeze. Unresolved: whether eight worlds adequately estimate response values across ordinary states, whether added cost is competitive under a fixed decision budget, and whether removing this leak improves playing strength. Next smallest experiment: public-state cohort with larger fixed-world reference and runtime/error reporting, preregistered before collection.


### M515: independent K4 replication completed with deadline deviation

All 20 common seeds completed in both arms, but four Mitsake decisions exceeded the frozen 1,200ms limit; paired strength inference is invalid. Descriptive paired mean -51.4, nominal t95 df19 [-109.2,+6.4], 7 positive/13 negative; confirmation not met. Full depth-2 trials 23,751 control and 8,344 treatment; deadline overruns 3 and 1. All frozen hashes matched; zero truncations; wall 1,866.7s. Stop unchanged K4 per preregistration. Investigate selective allocation with a fresh-state diagnostic and strict deadline audit. Artifacts: M515 results report, integrity audit, mechanical paired JSON, supervisor and raw traces. No promotion/default change.


### External transfer for M516 (2026-11-13)

Kuchibhotla et al., "Near-Optimal Confidence Sequences for Bounded Random Variables," PMLR 139 (2021), https://proceedings.mlr.press/v139/kuchibhotla21a.html: their best-arm procedure samples using confidence-sequence radii and eliminates arms when intervals separate, under independent bounded samples. Transfer: compare Scrabble reply candidates by per-world paired value differences and test early elimination against a 512-world reference. Important limitation: the M516 two-standard-error stopping rule is only a small-sample heuristic, not their confidence-sequence guarantee. Gupta, Joshi & Yagan, "Best-Arm Identification in Correlated Multi-Armed Bandits," https://users.ece.cmu.edu/~oyagan/Journals/BestArm_Correlated.pdf uses known conditional pseudo-reward bounds; Mitsake has no verified such bounds, so C-LUCB pruning is not adopted. No code copied. M516 preregistered; implementation freeze must precede execution.


### M516 paired-world response racing result (2026-11-13)

Fresh seeds 5071320-5071327, plies 6/18: 16/16 states completed in 68.46s. Racer used mean 4.94 worlds; mean reference regret 0.000, game-cluster bootstrap 95% [0,0], 100% agreement. Mean candidate-world evaluations 13.69 vs fixed K8 24 (-42.97%); projected kernel time 32.67ms vs 57.46ms. Fixed K2/K4/K8 regret-agreement: 0.306/87.5%, 0.194/93.75%, 0.333/93.75%. All 17 freeze hashes matched, Rust release build and focused native/Python per-world parity passed; independent integrity audit passed. Discovery only; next integrate the identical rule into full search and register fresh Macondo screen. No strength evidence.


### M517 paired-world racing full-search screen (2026-11-13)

Five fresh pairs (10/10 terminal games), total 462.49s. All 41 frozen source/config hashes and 20 Macondo data hashes matched. One treatment decision overran 1,200ms at seed 20269637, game 4 turn 8, 1,244.497ms; preregistered paired inference invalid. Descriptive paired mean -56.0, t95 df4 [-283.5,+171.5], 2/3 positive/negative. Full depth-2 trials 1,338 treatment vs 6,241 control; medians 934.0/933.0ms. No confirmation; no pooling/promotion. Diagnostic reconciliation: M516 racer candidate-work average 13.69 was lower than K8's 24 but above fixed K4's 12, and projected kernel cost also exceeded K4. Close unchanged candidate. Next investigate root-action-level selective allocation of response-aware compute.


### M518 parametric win-probability objective result (2026-11-13)

Five fresh pairs; all ten games complete, 416.19s, no truncations or decision overruns; all 41 source/config and 20 Macondo data hashes matched on post-run audit. Win-probability minus spread paired mean -3.2, t95 df4 [-136.5,+130.1], 2/3 positive/negative. W-D-L 2-0-3 treatment vs 3-0-2 control. Treatment completed 6,622 depth2 trials vs 6,114 and median search time 603.5 vs 793.5ms. Valid but continuation gate failed; no confirm/promotion. Next hypothesis is direct empirical win/loss objective, not another Gaussian-parameter tweak.


M519/M520 closeout: M519 was valid but nonpositive (-40 mean, paired CI [-161.85,+81.85]); M520 had 1,176 native/Python matches but its toy fixture had zero world-value variation and no root reversal. M520 is exploratory because no pre-run freeze was recorded. See experiment artifacts.


### M521 diverse information-set diagnostic (2026-11-13)

Frozen 12 standard-tile fixtures with 720 ordered residual deals each completed in 2.16s. All 12 input hashes matched post-run; 41,760 native/Python world values matched within 1e-9. Eight fixtures showed hidden-world value variance, but only six had >=2 legal root plays, below the preregistered 8/12 sensitivity gate. No root-policy reversals occurred in the output, but this cannot be treated as a registered null result. Next cohort may use an outcome-independent legal-action eligibility filter, record every attempt, and use a fresh PRNG stream. No production or strength claim.


### M522 disposition (2026-11-13)

The eligibility-only continuation accepted 30 fixtures in 42 attempts and completed in 9.49s. All 146,880 native/Python reply-world values matched within 1e-9; all 12 frozen inputs matched post-run. Sensitivity was still inadequate: only 18/30 fixtures varied across hidden refill worlds versus the preregistered >=20 gate. No best-root reversals appeared, but do not treat this as a null because the sensitivity gate failed. Close this toy generator family unchanged. Next investigate a different source of general playing strength; first priority is an audited equal-clock Macondo comparison, after verifying exactly how the helper enforces its per-decision budget.


### M524 matched-clock attempt invalidated (2026-11-13)

The equal-EX-182-clock budget characterization failed integrity. The Macondo 3s arm completed 20/20 games but recorded one Mitsake deadline overrun. The 1.2s Macondo arm failed in an endgame at seed 20269655 after 7 terminal games and a partial game: `context deadline exceeded`, then Macondo v0.13.9 `endGameBest` panicked on an empty move list. The full 20-seed block is retired, no replacements, and no paired spread analysis is valid. All 38 frozen inputs matched. The context override is effective (3s arm median 3,107ms; partial 1.2s arm 1,099.8ms), but the low context is not endgame-safe. Next hypothesis: equal 3s context with Mitsake 3s decision deadline and a preregistered feasibility reserve gate before any Macondo panel.


### M523 clock-control probe (2026-11-13)

Eight paired calls on the same fixed Macondo CGP returned valid plays in both contexts (16/16). The helper's 1.2s context median was 1.086s; 3.0s median was 3.072s; all 25 frozen inputs matched. This established the decision override is effective on the opening fixture, not endgame robustness. M524's later endgame panic supersedes any assumption of general low-clock feasibility.


## M528-M530: prospective test rejects temperature-only rack-posterior recalibration (2026-11-13)

M528 corrected retry1 replayed all 20 M527 games and evaluated 232 eligible states. tau=3 posterior tile-composition Brier was 0.003495 vs uniform 0.003262; mean seed-cluster difference +0.000230, bootstrap 95% [+0.000134,+0.000324]. Initial script v1 had a seat-bookkeeping error and yielded no eligible states; it is retained as an implementation failure, not a result.

M529 grouped the same opened games by seed into five fixed folds. Every fold selected tau=6; held-out score improved 4.44% over tau=3, but remained 2.33% worse than uniform. Its registered development signal authorized only a new prospective calibration check.

M530 used 20 fresh seeds (20269678-20269697), 20 games, and 3s Macondo/Mitsake contexts. Collection completed in 976.2s. The corrected analyzer replayed all 20 games exactly; 230 eligible states passed the count gate. There were zero truncations or Mitsake deadline overruns; Macondo median per-decision time was 3,096.5ms. Game-equal Brier was 0.003313 uniform, 0.003384 tau3, 0.003325 tau6. tau6-uniform was +0.0000128 (95% game-cluster bootstrap [-0.0000389,+0.0000580]), a 0.39% worsening; tau6 favored in 5/20 games. All three prospective thresholds failed. Close temperature-only recalibration; do not use these opened games to retune or claim strength. No default/champion change.

Analysis deviation: the first frozen M530 analyzer reached all replay rows but aborted at the terminal check because it referenced nonexistent `Game.game_over`; the engine terminal field is `Game.over`. No aggregate output was produced. Amendment retry1 changed that single attribute, py_compile passed, inherited hashes matched apart from the documented analyzer source change, and the same preregistered run succeeded. Both freeze and failure artifacts are retained; see M530 integrity audit.

External source investigation after M530 found Macondo v0.13.9 documents `SIMMING_INFER_BOT` and `SIMMING_WITH_ML_EVAL_BOT` bot codes and inference controls (`InferenceTau`, `InferenceSimIters`, wall-time or leaf-count budget). Its `decidelab` compares no-inference, a second no-inference run as a simulation-noise floor, and inference, then judges changed actions using the true opponent leave. `taufit` likelihood uses shallow 2-ply simulation win-probability candidate logits to model a 5-ply BestBot, unlike Mitsake static-equity choice likelihood. These sources motivate but do not prove that a simulation-conditioned model or stronger Macondo configuration improves play. No code copied. Next: audit actual runnable v0.13.9 bot variants and local ladder inventory, then preregister a fresh matched-budget challenge against the strongest verified configuration. Sources: https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/cmd/taufit ; https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/gen/api/proto/macondo ; https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/cmd/decidelab ; https://pkg.go.dev/github.com/domino14/macondo%40v0.13.9/rangefinder .


## M531: Macondo v0.13.9 inference-bot feasibility and inventory audit (2026-11-13)

Frozen Macondo source tag `v0.13.9` / commit `8a2a24b89445e52162b37ff850e2c1f944fca797` confirms `SIMMING_INFER_BOT` is a simming+inference configuration. The local inventory already includes it. In `BotConfig`, inference defaults are leaf budget 0 and time 0; `elite.go` maps time 0 to 20s and constructs the inference context from `context.Background()`. The helper sets MinSimPlies=5 and SimThreads=1 but does not forward inference budget/tau/iteration controls. A fixed 3s outer decision setting therefore does not provide a proven inference-stage hard cap.

The single preregistered fixed public state (M530 seed 20269678, game0 turn5; three prior Mitsake plays; bag65) returned SIMMING_BOT `B6 FLED` in 1.210s and SIMMING_INFER_BOT `B6 CLEF` in 1.193s. This only confirms code-path feasibility at one point. `FAST_ML_BOT` returned the ONNX loader error: model requested API 29, runtime 1.17.1 exposed API 17. `SIMMING_WITH_ML_EVAL_BOT` returned `B6 CLEF` in 0.059s, but `HasSimming` excludes it and `BestPlay` does not route it through `eliteBestPlay`; do not treat it as a simming rung. No policy ranking or strength inference.

M531 freeze audited 48 inputs and includes both the tracked helper source and actual `.tools/macondo-cgp-bot-v0.13.9` source/module files. This exposed an M530/M527 provenance gap: the helper executable hash was frozen and matched, but only the other tracked helper source tree had been hashed; the exact `.tools` build tree copy was omitted. Since the exact executable is pinned, game observations remain tied to that binary, but rebuilding from the original freeze alone is not established. M530 integrity audit now records this explicitly. Future helper experiments must freeze the actual build tree, module source/version, and executable.

Next M532: add opt-in environment controls for Macondo inference leaf budget, tau, and mini-sim iterations to an isolated v0.13.9 helper build; verify defaults/parity, fixed-seed repeatability, elapsed compute and outer deadline on a pre-registered fixed-state curve. Only then compare EX-182 on fresh matched seeds against the strongest runnable configuration. No seed block reserved; next fresh seed remains 20269698.


## M532-M533 - Macondo inference budget feasibility (2026-11-13)

M532 exposed Macondo v0.13.9 inference leaf budget, tau, and mini-sim iteration options in an isolated helper. Parser checks passed. CGO-disabled fixed-position calls exceeded 3s for every tested budgeted call. Installed MSYS2 UCRT64 GCC and built the same isolated helper with CGO enabled; M533 repeated the exact state/seed/settings. Its nine budgeted calls again exceeded 3s, medians 3.093-3.101s, despite repeat agreement in all groups. The stale reporter cgo flag was audited and corrected in the report; frozen sources match. Interpretation: cgo mode alone does not explain the overshoot at this fixture. Next measure in-helper decision duration/context and distinguish subprocess/setup overhead from inference/search cost; no strength evidence.


## M534-M535 - Internal decision timing and posterior support (2026-11-13)

M534 instrumented helper around BestPlay. On the fixed M532 state, median process vs internal time by budget 50/100/200 was 3.131/3.055s, 3.065/2.992s, 3.081/3.014s; all contexts expired. BestPlay is the main cost, not process startup. LastInferenceCount was zero in every call. M535 moved to the first preregistered later state with five search-seat moves and a five-tile preceding play; still 0/9 nonzero posterior calls, failing its feasibility gate. The inference mechanism itself remains unobserved. Next experiment should instrument Macondo v0.13.9 RangeFinder PrepareFinder/Infer errors, elapsed, SimCount, and posterior length; only then reformulate the budget test. No strength or promotion inference.


## M536-M539 - Macondo history reconstruction and posterior utility (2026-11-13)

M536 direct telemetry showed M532-M535 CGP-only snapshots failed RangeFinder preparation with `no events`; zero inference calls occurred. Those experiments are not evidence about inference latency or posterior utility. M537 showed GCG `game.NewFromHistory` can exactly reconstruct the public state when hidden rack is returned to the unseen pool and opponent-rack analysis is disabled. M538 exposed invalid GCG word geometry on 3/5 states. M539 fixed geometry by extending through existing cells in the chosen main-word axis; all five exact parity checks passed. Across 15 calls (budgets 1/5/10), inference ran and posterior enumeration completed. Budget10 LiftBits were +0.915,+1.331,+1.267,-0.071,-0.517, passing the small preregistered 3/5 directional gate. Yet all 15 calls report the 3s context deadline exceeded; inference budget10 median 5.52s. This supports a working but deadline-mismatched mechanism, not strength. Next: diagnose deadline/scheduling behavior and run a truly fresh unopened cohort with a bounded policy.


## M540 - Deadline propagation in Macondo inference (2026-11-13)

The pinned positive-budget branch creates inference context from Background, detaching it from the BestPlay deadline. An isolated source copy changed only that parent to the existing decision ctx. On the same exact-parity state, cap 3s yielded 5/10 mini-sims and wall 3.24s; caps 6 and 12s yielded 10/10. Inference is now canceled by the decision deadline; the overall call still uses its available clock for subsequent simming. Same-state move/LiftBits varied with total search compute, so no strength effect can be inferred. Next measure five opened states at fixed cap3 to characterize bounded posterior utility.


## M541 - Five-state deadline-bound inference screen (2026-11-13)

On five M539 reused opened states, context-bound budget10 inference attempted successfully and matched exact parity. It stopped after 4-7/10 mini-sims, but process wall exceeded the 3.5s preregistered gate on 1/5 calls. LiftBits positive 2/5. Conclusion: decision context now reaches inference, but a fixed 10-leaf budget plus 3s clock is not reliably feasible and partial posterior utility varies. M539 comparison is same cohort and not confirmation. Next collect fresh histories under a new seed block and test adaptive compute/clock scheduling with frozen gates.


## M542 - Fresh history collection aborted (2026-11-13)

Collection did not produce an eligible cohort. The freeze command referenced nonexistent `m518_seeded_macondo_helper.py`; command sequencing incorrectly launched panel anyway. First seed 20269698 produced 7 partial turns then helper exit 3221225794. No complete game; all five reserved seeds retired. Helper binary hash equals the successful M530 binary, but M542 was not pre-frozen. Preserve raw files; diagnose only with a non-seed fixture and correct freeze gate before another fresh reservation.


## M543 - Direct Macondo helper repeatability (2026-11-13)

Five independent calls on a fixed opened M539 CGP using the exact M530 helper all succeeded and returned `13F CENTRA.S`; median wall 3.09s. The M542 helper exit is likely state-specific or transient but remains unexplained because the failing request was not persisted. M543 raw JSON was written before a summary-only TypeError (bool/string aggregation); no helper calls rerun. Next collect fresh history with state capture on any error and validated freeze-before-launch guard.


## M544 - Fresh public history cohort (2026-11-13)

After M542 aborted and M543 direct helper calls passed, M544 collected five new games on seeds 20269703-20269707 using fixed M530 settings. Strict same-process freeze/hash verification succeeded before launch. All five terminal games completed in 234.3s; exact replay passed all 120 turns and terminal states; zero truncation, decision overrun, or helper failure. The 3-2 result is incidental and is not strength evidence. Next: preregister first qualifying public state per fresh game for history-aware posterior diagnostic. Seeds spent; next 20269708.


## M545 - Fresh-history bounded inference (2026-11-13)

Frozen first-eligible-per-game selector applied to M544 fresh seeds and produced five exact GCG histories. One context-bound Macondo call per state (budget10, 3s) passed parity/inference 5/5, no process timeout. LiftBits were +0.214,+0.657,+0.289,+2.035,+0.460 (5/5 positive); 4-7 mini-sims completed. All parent contexts expired and only 2/5 process wall <=3.5s. This is evidence that the posterior contains information on a small fresh sample; operational clock behavior and move-strength value remain unproven. Next independently replicate and test action-level value at equal compute.


## M546 - Independent cohort collection gate failure (2026-11-13)

Frozen 10-game collection on seeds 20269708-20269717 passed input hashes. After four terminal games, Macondo v0.13.9 `endGameBest` hit `context deadline exceeded` and panicked at an empty move list in a partial fifth game. No aggregate panel was produced; preregistered collection gate failed. Retire full seed block and do not inspect/select partial states. Evidence identifies an opponent endgame deadline/fallback bug, separate from inference. Next M547 changes Macondo decision allowance to 6s on new seeds only, all else frozen.


## M547 - Six-second Macondo collection robustness (2026-11-13)

Following M546 endgame timeout panic at 3s, preregistered changing only Macondo decision allowance to 6s. Ten fresh games completed in 764.2s on seeds 20269718-20269727. Full exact replay passed 227 turns, zero truncation, helper failure, or Mitsake deadline overrun. The six-second collection setting avoids the prior failure in this block; no strength comparison. Next independently replicate M545 posterior diagnostic on these fresh games.


## M548 - Independent posterior replication (2026-11-13)

On M547 separate ten-game cohort, M548 selected nine first-eligible states under unchanged M545 rule; game index9 had no eligible state and was skipped without replacement (selection amendment only repaired error handling). Exact parity/inference 9/9, no process timeout. LiftBits were mixed: 5/9 positive, failing preregistered >=70% replication gate; contexts expired all nine and simulation counts were 2-6/10. M545 5/5 result is not robustly replicated. Treat posterior informativeness as state-dependent/uncertain. Do not tune against these data or infer strength. Next describe variability and design a new falsifiable, held-out mechanism test.


## M549 - Descriptive state-dependence review (2026-11-13)

All 14 M545/M548 states included; no exclusions. Positive lifts 10/14 overall, but independent M548 gate remains failed. Spearman rho of LiftBits vs sim count +0.525; vs inference elapsed -0.029; bag count +0.067; posterior rack support log +? (computed -0.152). No p-values/cutpoint search; sample is tiny and confounded. Next M550 paired same-state 3s/6s context comparison, fixed budget/seed, mechanism only.


## M550 - Paired inference deadline diagnostic (2026-11-13)

Same nine M548 states, fixed leaf budget10/seed/helper, parent deadline3s versus6s. Corrected retry1 had exact parity/inference 9/9, zero process timeouts. 6s increased simulations 9/9 (median +4), but LiftBits increased only5/9, failing the preregistered7/9 paired gate; positive count rose from5/9 to8/9, but individual deltas mixed. Parent contexts still expired. More compute makes the posterior change and may increase aggregate positive count, but does not uniformly improve truth probability on each state. No strength or production implication.


## M551 - Posterior ensemble stability (2026-11-13)

Repeated five independent deterministic seeds per each of nine opened M548 states (45 calls). Exact parity45/45, zero process timeouts. Ensemble posterior LiftBits positive7/9 but exceeded the frozen M548 one-run LiftBits only5/9, failing the two-part gate. Per-state sign was unstable across seeds in most positions; within-state SD varied widely. Evidence of stochastic estimate noise, not evidence the expensive five-run ensemble improves strategic decisions. Next design an uncertainty-aware allocation test with action-level outcomes and held-out positions.


## 2026-11-13 - M552 exact-rack reply-value diagnostic

Nine paired opened states, all exact history parity. Context-bound posterior-guided choices had a higher `own score - best exact-rack immediate reply` proxy than uniform control in 2/9; mean treatment-control difference -17.67, failing the 6/9 gate. This exposes a disconnect between true-leave posterior scoring and this immediate tactical proxy, without showing which is better for full-game value. Preserve as a counterexample. See M552 preregistration/results/audit. Next use fresh held-out histories and separately report own score and reply exposure.


## External mechanism note for M552/M553 (2026-11-13)

Richards & Amir, [Opponent Modeling in Scrabble (IJCAI 2007)](https://ijcai.org/proceedings/2007/239), infer posterior opponent leaves from observed plays and bias simulated opponent racks toward likely leaves; their evaluation is Quackle-based and reports game-strength comparisons in that setting. Macondo's author describes `SIMMING_INFER_BOT` as Bayesian rack inference before each simulation pass ([implementation overview](https://www.cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/)). Neither source establishes performance in the current NWL23/Macondo v0.13.9 conditions. Transferable point: assess action value, not posterior accuracy alone. No source code was copied. M552's fresh action-level test failed its narrow one-reply proxy; M553 will independently replicate the action tradeoff before any algorithm change.


## 2026-11-13 - M553 fresh action-value replication

Ten fresh games on seeds 20269728-20269737 completed in 773.7s; exact replay 237 turns, zero truncations/overruns. Nine frozen first-eligible states; treatment/control exact parity 9/9. Inference treatment beat uniform control on the exact-rack one-reply proxy in 2/9 (70% preregistered gate), mean delta -25.78. Own score delta -19.44 and opponent reply score delta +6.33. Independent replication of M552 failure; no full-strength inference. Next inspect Mitsake's belief model, uncertainty representation, candidate ranking, and search hooks before designing a distinct intervention.


## M553 relation to prior Mitsake posterior-value studies

The fresh Macondo move-policy comparison is a new cohort and distinct treatment, but its one-reply endpoint overlaps the already rejected M478 one-reply posterior decision-value hypothesis. It should be read as external-policy replication, not as the next Mitsake algorithm discovery. M481 also found no broad common-world regret benefit; M484 found the posterior-selected action averaged -0.153 points/state under a deeper independent depth-2 reference (2/5 game means positive). Therefore do not launch another generic one-reply or common-world rack-belief test. M554 must diverge from the inference-only family and inspect an independently evidenced weakness on the frozen EX-182 ladder.


## 2026-11-13 - M554 mixed-strategy signaling source reproduction

Ballard & Chow's 2025 primary source gives a crafted NWL2023 pre-endgame where a move signals a latent rack type. M554 replayed the included GCG transcript through Mitsake's NWL23 parser (27/27 recorded scores), verified the two DITZ placements and JELL replies with movegen, and solved the paper's 2x2 continuation matrix to 2/3 probabilities, -1/3 value, and <2e-16 equilibrium gap. This is source-mechanism evidence only; the paper assumes prize equity and ignores spread. It is not evidence for Mitsake strength. The existing exact solver explicitly requires an empty bag (`endgame.py`); EX-241 generic MCCFR lost badly and remains rejected. Next test a bounded, specialized information-set solution on ordinary low-bag states with Mitsake's spread utility, using fresh held-out games. Source versions and transfer limits are in M554 preregistration/results; no source code copied.

## 2026-11-13 - M555 exact matrix subgame solver

M555 implemented independent row-maximin and column-minimax LPs and passed five analytic fixtures plus 100 seeded rectangular integer games; maximum primal/dual gap was 4.44e-15. Support enumeration cross-check matched 46 small nondegenerate/equal-support cases. This closes only the matrix-game primitive; compiling Scrabble actions, chance, information sets, and score-spread leaves remains unverified. EX-241 generic MCCFR, EX-242 ISMCTS, and EX-246 one-bag continuation remain rejected unchanged. No engine/default/champion/seeds changed. Next falsifier: compile a tiny real Scrabble signaling tree into an extensive-form representation and compare against independently enumerated legal policies; reject if source payoffs must be imported or information sets cannot be preserved.

## 2026-11-13 - M556 Scrabble signaling information-set prefix

Source audit of Ballard & Chow (August 2025) clarified that the reported policy is conditional on 12 possible rack types; M554's reduced 2x2 matrix was not a full extensive-form reconstruction. M556 rebuilt the board from the 27-ply transcript (27/27 score checks), derived all 12 rack/bag worlds by subtracting Mitsake's standard physical tile bag, and used live `Game.apply` transitions for both DITZ placements, each bag draw, and JELL N2/14B. All 11 frozen inputs matched after execution. Opponent nodes for each observed DITZ share one information set across hidden root draws and rack types; root private continuation keys retain draw and reply. No payoff matrix was used. This is only a game-tree prefix.

Cross-domain source: Koller, Megiddo & von Stengel, [Generating and Solving Imperfect Information Games (IJCAI 1995)](https://ijcai.org/proceedings/1995/153). The paper represents player behavior with realization weights on action sequences, weights chance outcomes in the payoff matrix, and requires perfect recall so a player does not forget their own actions/information. Transfer candidate: compile Mitsake game transitions into a small perfect-recall sequence form, but first derive true spread-valued terminal leaves and compare with independent legal policy enumeration. No code copied.

## 2026-11-13 - M557 exact spread-tail budget failure

Eight legal post-JELL states had 12 rack tiles and an empty bag. Native bounded exact search completed 0/8 under both the original 2,000ms cap and one preregistered 6,000ms retry; the latter expanded 104,127-163,127 nodes/state. No Python oracle comparison was possible. All input hashes matched. The exact leaf route is infeasible under the available exploration clock for this state. This does not falsify minimax or sequence form; it falsifies this exact-tail budget assumption. Keep EX-246 separate: its one-bag staged search had a crushed panel and zero refinement worlds. No strength/default/champion changes.

## 2026-11-13 - M558 exact terminal spread leaves

M558 exhaustively generated all legal whole-rack plays after 12 rack-type ? 2 DITZ ? 2 draw ? 2 JELL states and settled each through Mitsake `Game.apply`. All 96 prefixes were legal. Exactly 24 states had an immediate go-out: M-racks yielded spread +54 for 8K/14B and 0 for H11/14B; D-racks yielded 0 for 8K/N2 and +54 for H11/N2 (six rack variants per pattern). The other 72 states had no immediate go-out and remain strategically unresolved; do not infer they are losses. No published payoff values were used. This provides an exact partial spread table, not an equilibrium or strength claim. Next construct a bounded interval/sensitivity analysis over the unknown leaves; determine whether any policy claim survives without substituting the paper's win/tie/loss utility.

## 2026-11-13 - M559 bounded partial-payoff sensitivity

Mapped all 96 M558 branches to M556 transition records and verified 12 rack tiles/empty bag in every state. Derived the loose per-state interval using at most 12 future scoring plays, each bounded by a 15-tile main word, seven cross-words, max tile values/multipliers, bingo, and final rack transfer. The common lower/mid/upper completions were -130,593, -151.5, and +130,290. All 4096x4 LPs passed; max gap 1.46e-11. Across all scenarios and rack worlds, H11 equilibrium marginal ranges were [0,1]; cross-scenario separation was zero. This misses the material sensitivity gate and demonstrates underidentification only within this reduced model. It does not establish robustness, a full-game policy, or strength. Frozen input hashes 5/5 matched. Artifacts: M-559 preregistration, freeze, runner, JSON, integrity audit, and report. Close the constructed-position line; next audit current baseline and recent broad engine failures.

## 2026-11-13 - M560 current baseline gap audit

Read-only reconciliation of active constraints, EX-182 spec, runtime constructor/CLI defaults, capability map, latest EX-182/Macondo screens, and M-215 reply calibration. Rung 13 remains blocked and EX-182 is the official frozen promotion court; the dated 2026-10-16 champion registry describes an older ENABLE default and is not sufficient to identify the current NWL23 court. Latest evidence is uncertain or confounded: EX-182 10-game mean +15.3 (95% CI [-58.7,+89.3]); M500 vs v0.13.9 FAST_ML_BOT mean -7.73 ([-20.71,+5.25]); EX-277 vs simming paired -50.8 ([-193.33,+91.73]) but treatment compute was 27.28% lower. M-215 exact reply-move agreement was 0% for max-score and 0% held-out for max-equity on only four held-out rows. Selected next diagnostic: fresh reply-value/score-regret audit, because exact identity alone may exaggerate the model mismatch. Primary source transfer recorded from Richards & Amir IJCAI 2007. No seeds, code, or defaults changed.


## 2026-11-13 - M561 fresh reply score-regret diagnostic
Analyzed 17 complete games/215 Macondo replies after excluding the partial seed 20269755 game. Median max-score regret 9; mean 13.33; fraction >=15 points 36.3%, game-cluster 95% CI [26.7%,45.7%]. Material mismatch rule supported; adequate-proxy rule failed. Secondary static-equity rank median 98.3rd percentile and top-decile rate 81.4%; discovery signal for prospective M562 only. The first replay failure was a telemetry serializer mismatch; frozen transition-based replay then validated all 200 plays, 15 exchanges, tile conservation, and terminal playout score settlement. No strength inference or production change. See M-561 results and amendment2.


## 2026-11-13 - M563 rank replication and M564 probabilistic choice model
M563 completed 20/20 at Macondo v0.13.9 SIMMING_BOT 12s context: 255 replies, 239 legal plays, 16 exchanges, all transitions conserved/replayed. Static-equity minus score percentile +0.0463, game-cluster 95% CI [+0.0321,+0.0620], below the registered +0.05 lower-bound gate. M564 used fixed game-index modulo-5 outer folds; a softmax over static equity improved held-out action log likelihood by +0.490 nats/play (cluster CI [+0.290,+0.693]); lambda=1 selected in all five folds, temperature 4 in four. Exploratory only: M563 motivated the family and outer folds share training data. Freeze fixed equity/4 vs score/8 on fresh M565 seeds before any confirmation. No strength inference.


## 2026-11-13 - M565 prospective softmax confirmation
Fresh seeds 20269798-20269817; 20/20 terminal at 12s. All 28 frozen files matched; 237 plays and 17 exchanges replayed; no rack leakage. Fixed softmax(static_equity/4) exceeded softmax(score/8) by +0.483 nats per play, game-cluster 95% CI [+0.301,+0.655], in 17/20 positive game clusters. Confirms action-choice fit only. Next test whether applying calibrated tau4 to the existing normalized rack posterior improves hidden-rack composition Brier (M566); M530's weak Brier result makes this a nontrivial falsifiable step.

## 2026-11-13 - M567 shrinkage replication
M567 exact replay passed for 20 terminal games/495 turns and 20 eligible states. The fixed 50:50 T4/uniform mixture improved mean Brier over raw T4 by 0.00007190, but bootstrap CI [-0.00020742,+0.00004705] crossed zero; registered support not established. Blend also beat uniform descriptively in this cohort, while M566 had uniform slightly better than T4. Interpret as cohort-sensitive and uncertain, not a confirmed universal posterior gain. Next independently evaluate the unchanged blend on 40 fresh states/games; no tuning or pooling into the primary metric.

## 2026-11-13 - M568 independent shrinkage confirmation
40/40 games and 1,023 turn rows replayed; 39 states met the preregistered minimum. Fixed half-T4/half-uniform composition improved Brier vs raw T4 by 0.00025412 (95% game bootstrap raw delta [-0.00033817,-0.00017342]), confirming the M567 direction. Uniform remained better than blend by 0.00011476. Thus shrinkage reliably repairs part of the posterior error, but action-conditioned composition does not yet beat the prior. M569 tests blend vs uniform directly on 40 fresh games. No strength/default/champion change.

## 2026-11-13 - M569 blend versus prior
40 games replayed exactly (1,013 turn rows), 40 eligible states. Blend minus uniform Brier -0.00005800, cluster bootstrap 95% CI [-0.00019670,+0.00005468], inconclusive. Mean T4 Brier was higher than both blend and uniform; blend mean was lower than uniform, but all are descriptive without supported separation. M568 independently confirms blend beats T4. Combined evidence suggests shrinkage removes some overconfidence, while whether action history helps beyond the prior remains unresolved and state-dependent. Next explore information-level heterogeneity with fresh data, not more global weight tuning.

## 2026-11-13 - M570 top-K policy support
On 476 reconstructed legal Macondo plays from M569 development traces, all-legal equity-softmax T4 probability mass in top K=4/8/16/32 was 0.610/0.709/0.796/0.869, while actual-action coverage was 44.9/55.2/65.7/77.1%. Thus top-K sampling has substantial support truncation; EX-215's K4 model does not reproduce Macondo's action distribution. No strength inference. Next consider a head-tail response sampler only after fresh replication and direct tail-value diagnostics.

## 2026-11-13 - M571 Macondo panic
M571 stopped after six terminal games plus 19 turns of seed 20269944. The empty-bag transition occurred immediately after a recorded Mitsake play with six tiles left; the next Macondo request entered the v0.13.9 endgame dispatch, where the helper panicked. 30/30 implementation hashes match, but the registered 30-game/400-play minimum was not met. No action-support metric or replacement data. Next M572: source-level audit of the exact pinned endgame panic and helper request, then decide whether a separately versioned recovery preserves SIMMING_BOT policy.


## M600 completed; M601 relative confirmation frozen - 2026-11-14
M600 full pytest passed (665 passed, 1 skipped); union-root cap-fill preserved exact roots/order in Python/Rust focused checks. All 10 games passed integrity on seeds 20270303-20270307 with 53/53 frozen files. Treatment had 390.26 vs 113.28 full depth-2 trials/decision, +24.6% rollout time, and median visit range 1. Paired five-game delta -18.4 (3 positive/2 negative) remains descriptive; no obvious-harm trigger. Actual max native/full decision times and endgame solver work are recorded in M600 report. M601 is preregistered/frozen on 20 fresh pairs (20270308-20270327), exact EX-182, with paired t95 df19 and mean>=8/lower>0 criterion; no pooling or default change. Next execute `mitsake/.venv/Scripts/python.exe mitsake/scripts/run_m601_union_capfill.py` and analyze only after completion/integrity.

## M602 completed; reply-policy harm stop - 2026-11-14
M602 full pytest passed before panel (668 passed, 1 skipped); native extension rebuilt and 75-file freeze verified. Five fresh paired EX-182 seeds passed integrity. All pair differences were negative (-86,-14,-30,-58,-44), mean -46.4, meeting the preregistered harmfulness stop. Treatment averaged 68.49 vs 113.89 full depth-2 trials/decision, 1822.6 vs 910.0ms rollout time/decision, and maximum full-decision wall 20.67 vs 2.28s. Exact-endgame treatment work was 749,488 nodes/23.64s vs 23,860 nodes/1.29s. This is a descriptive policy stop, not a general strength inference. Retire unchanged policy; separate hypothetical-state model calibration from full-support cost with controlled fixtures. Results and reproduction are in the M602 experiment report.

## M603 completed; runtime criterion missed - 2026-11-14
Preregistered online weighted-reservoir full-support sampler is correct: 100,000-draw TV <=0.02, deterministic seed behavior, legal support/count parity, and no-play fallback passed. On 12 fixed M602-derived board/rack states (127?4,211 replies), all median timings favored streaming and reply storage fell from N to one. Frozen harness median-of-position-ratios = 0.7765 (22.35% faster), missing threshold 0.75. Pooled median reduction 25.05% is secondary only. No competitive panel. Full Python suite's only failure was the active route key format, fixed to M-603 and targeted test passed. Full Rust suite passed all 84 tests after setting `PYTHONHOME` to the venv interpreter `sys.base_prefix`; the first run lacked this setting and could not import `encodings`. M604 will evaluate public-history hidden-rack predictive likelihood offline.

## M604 completed; hidden-rack action support insufficient - 2026-11-14
M604 replayed the 40-game M569 cohort and froze 40 next-action rack predictions before scoring target labels. Thirty-eight target plays were eligible. Posterior minus uniform action log likelihood was -1.136 nats/play, game-cluster CI [-108.096,+90.517], inconclusive. Both 64-rack mixtures covered 42.1% of target actions; posterior updated 86.8%, mean ESS 21.54, mean inference 345.8ms. Registered positive support gate failed; negative gate also failed. This indicates inadequate particle/action support, not supported harm to the model. Do not retune reused cohort or launch a game panel. M605: controlled proposal-diversity and particle-support study.


## 2026-11-22 - M832 adaptive contrast-strata synthetic transfer

All frozen checks passed and the synthetic gate passed in 3,000 replicates per family at 64 worlds/arm (75.93 seconds). Adaptive allocation reduced aligned best-v-runner contrast MSE by 31.01% and improved regret by 0.01641 points vs fixed, with paired 95% gain interval [+0.01359,+0.01915]. Null penalty was +0.00243; common-mode penalty +0.00080 and allocation-share TV 0.08327; maximum absolute bias 0.00329. This is not evidence about reachable Scrabble roots or match strength. Next compare diverse mechanisms and preregister the separately authorized fresh-root transfer diagnostic with a held-out value set. See experiments/M-832_disposition.md and the checksummed manifest.


## 2026-11-22 - M833/M834 adaptive blank-strata transfer failure

M833 tested the frozen M832 allocator on six fresh low-bag roots: aggregate held-out centered contrast-MSE reduction 0.239%, improvement on 1/6, no worse reference regret. Four roots had one active blank stratum and none retained both blanks. M834 then tested eight first-turn roots with all three strata active. Adaptive MSE was 0.668% worse, improvement on 3/8, and reference regret was not worse on any root; root-cluster interval for fixed-minus-adaptive MSE was [-0.254,+0.248]. Close this allocator for M736 depth-two; synthetic effect did not transfer in either phase. No strength claim. M834's secondary within-stratum dispersion summary was omitted; do not rerun on these worlds. See both dispositions and frozen manifests.

2026-11-22 / M835-T1: Selected exchange-action rack inference after a three-family slate (belief state, opponent choice policy, endgame search). The M676 public adapter only accepts plays; M565/M566 also excluded observed exchanges. Implemented a research-only exact posterior under a normalized uniform-over-distinct-legal-exchanges prior. Five miniature tile pools, every feasible action, and an independent physical-instance oracle agreed exactly; 6 focused checks passed in 5.15s. The mechanism is mathematically correct under its prior but real exchange policy is unmodeled. Next preregister cheap synthetic robustness against policy mismatch. No Macondo, NWL23 file, seed, strength inference, production integration, or default change. See `experiments/M-835_disposition.md` and frozen source/results.

2026-11-22 / M836: Quarantine the synthetic exchange robustness run. The corrected source-freeze command failed from the mitsake/ working directory, but a semicolon allowed the runner to execute. The result file is preserved; preregistered gates are not adjudicated. Exploratory equal-pool Brier changes were +0.98% reduction for matched uniform, +1.67% for target-vowel, and 1.41% worse for duplicate-removal. No NWL23, game, seed, or Macondo. See `experiments/M-836_disposition.md`.

2026-11-22 / M837: After retiring attempt 01 on a pre-value JSON identity-type error, the corrected v03 source freeze and fresh attempt-02 frame completed. On six local low-branch roots, lower-tail support differed from top16 but selected the same action on all six; held-out delta and regret reduction were zero. Integrity passed; 56.65s. Close this exact support overlay/budget. No Macondo strength evidence or production change. See `experiments/M-837_disposition.md` and manifest.

2026-11-22 / M838: Selected shared information-set MCTS after comparing it with opponent action modeling and exchange-belief inference. The synthetic balanced witness separated ISMCTS (EXIT 32/32) from perfect-information determinization (fused CONTINUE 32/32); skewed and revealed controls each passed 32/32. All runs used 10,000 simulations and total runtime 5.20s. The raw runner's determinization gate mapped to the shared-optimal count rather than the preregistered fused-action count; a source-frozen audit corrected only this output mapping without rerunning algorithms or changing criteria. This validates the witness mechanism only. Next preregister a local, bounded Scrabble feasibility test. See `experiments/M-838_disposition.md` and manifest.

2026-11-22 / M839 preregistration: Audited prior M683/M688/M694/M742 evidence and selected a transition-level ISMCTS feasibility test over a three-family slate. The gap is second-own-decision sharing after a legal Scrabble move, replenishment, and visible opponent action; M683's root-only key checks and M688's full candidate screen do not answer it. Registered exact physical-index versus duplicate-token grouped enumeration, all-action legality/value checks, hidden-world key merging, and 60s local caps. No position frame or output values collected yet. Next freeze implementation/lexicon sources, run seed-free preflight, then scan only seeds 8391001-8391010. See experiments/M-839_research_slate.md and preregistration.

2026-11-22 / M839 disposition: The one-shot local fixture acquisition stayed live past its 60s cap because the script only checked time between full turns and could not interrupt synchronous move generation. Parent interruption occurred after >90s. No state/progress/value was persisted; retire the whole source frame 8391001-8391010. This is a protocol/resource failure, not an ISMCTS result. Source freeze v02 hashes and seed-free preflight passed; no official seed/Macondo. Next slate selects Belief-family persistent latent exchange-policy inference, with a new synthetic sequence and exact joint-posterior oracle. See experiments/M-839_disposition.md.

2026-11-22 / M840 preregistration: After M839's Search-family resource stop, selected a distinct Belief-family hypothesis from three candidates. M840 carries one latent exchange-policy type across two observed exchanges and jointly infers that type and the current rack; its reset-type control redraws the type each action. A one-exchange null control must be identical. The new types (retained-face diversity vs pair retention with exact 1/4 lapse), three new ten-tile pools, and 144 new synthetic episode seeds are frozen; no M836 scenario values or M839 seeds are used. Primary-source transfer: Richards & Amir IJCAI-2007 Bayesian hidden-rack inference; Hoang & Low IJCAI-2013 persistent parametric behavior posterior. No code copied. Next implement exact Fraction filtering and an independent physical-index oracle, then freeze before synthetic episode generation.

2026-11-22 / M840 disposition: The exact persistent and reset posteriors matched an independent physical-index oracle on 194 unique pool/evidence/model cases; one-observation null passed. All 144 preregistered synthetic episodes completed in 22.46s. Pooled Brier reduction was only 0.0435% (0.971583 vs 0.972006), failing the 5% gate though persistent was better in 2/3 pools. Mean true-type posterior 0.5176. Post-run structural audit: policy-preference disagreement mass by pool was 2/15, 29/120, 0. The frozen policy pair is weakly identifiable in these pools; this explains but does not rescue the failed gate. Do not retune/reuse. No NWL23/Macondo/strength data. The M839 process-cap failure suggests parent-enforced deadlines and durable progress should be validated next. See M840 results/disposition/manifest.

2026-11-22 / M841 preregistration: Three-family slate selected Runtime/measurement infrastructure after M840's 0.0435% synthetic Brier reduction and M839's unenforced cooperative cap. M841 tests a parent watchdog with flushed stdout/stderr and lifecycle JSONL against one fast child and one 10s sleeper under a 250ms deadline; require kill/reap, retained start marker, timeout event, and <2s wall. No Scrabble data or seeds. Infrastructure only; M839's retired frame stays closed. Next focused-test, freeze, and run the controls once. See M841 slate/preregistration.

2026-11-22 / M841 disposition: All eight synthetic parent-watchdog gates passed. Fast child exit/log capture passed in 0.235s; blocked child terminated/reaped at 1.010s with flushed marker and terminal event. Amendment 01 raised the pre-freeze timeout to 1s after the 150ms startup-marker test; total cap stayed <=2s. Direct-child only; no process-tree claim or strength evidence.

2026-11-22 / M842 disposition: Local fixture found at 8421001/ply 34 under parent watchdog; the exact 720-world audit exceeded 120.004s, after which the child was reaped. No public state or action value persisted. Retire 8421001-8421010. Resource failure, not algorithm falsification.

2026-11-22 / M843 exploratory finding: On the preregistered four-state toy, exact VOI was 0 for an irrelevant perfect one-bit signal and 5/2 for a lower-entropy relevant signal; independent joint-mass calculations matched. Formal execution occurred before source freeze, so mark protocol-invalid and preserve outputs as exploratory only. No Scrabble strength inference. Source snapshot records hashes after the run; it is not a freeze.

2026-11-22 / M844 disposition: 4 focused tests and six seed-free preflight gates passed. Frozen code, local lexicon, board/move/rule sources matched hashes before and after run. The 30s parent deadline fired at 30.005s; direct child reaped. Stdout/stderr empty, no child result, no rack posterior/Brier values. Exact bottleneck stage unknown. This is a resource stop, not strategy falsification. Do not rerun this board/pool/likelihood or extend cap. Next select a three-family paradigm-shift slate emphasizing action-support constraints, compressed move generation, or a distinct algorithm family, with stage-level durable progress.

2026-11-22 / M845 slate: audited M844 novelty against source and registry; candidate duplicated EX-222/M528/EX-230 and is closed as a selection-audit failure alongside its independent resource stop. Sequentially compared canonical state symmetry, QD whole-game policy synthesis, and shared-information search. Selected restricted main-diagonal canonical TT feasibility only. External source: Schadd & Winands, AAAI 2011, https://ojs.aaai.org/index.php/AAAI/article/download/7649/7510; transfer is the automorphism criterion and symmetric TT lookup, not code. Preregister M846 Tier 1 before code/data; no Macondo or official seeds.

2026-11-22 / M846: Exploratory test-only transposition key passed one focused Rust test. Three synthetic boards in both orientations matched main-diagonal premium cells, mapped legal action sets, canonical keys and exact values. Symmetric fixture nodes 8446 -> 5736 (-32.086%); asymmetric fixture no node change. No CPU speed or competitive inference. Attempt 01 Python embed startup failure; attempt 02 one-tile axis identity harness defect; attempt 03 passed after disclosed amendments. Full results/artifacts in M-846_results and children. Next M847 tests transfer on eight fresh reachable local bagless roots.
2026-11-22 / M847: Main-diagonal canonical value-TT key did not transfer to eight fresh reachable bag-empty states (<=6 rack tiles): exact value/action parity 8/8, but 0/8 >=10% node reduction and all eight boards asymmetric. Synthetic M846 node savings relied on a symmetry absent from this cohort. Process-CPU readings were quantized at 15.625ms with one 0.0s call; worker ratio 0.0302 is not credible speed evidence. Keep only as a failed local transfer diagnostic; no strength claim. See M-847_results.md/.json and raw child artifacts.
2026-11-22 / M848 slate selected an exact low-bag utility diagnostic: determine when spread-maximizing and win/loss-maximizing action choices differ under exact completion. This avoids repeating M780 noisy empirical-WDL screening and answers whether objective disagreement is present before integration. External source: Quackle win-probability lookup keyed by score differential and tiles remaining, averaged across simulated futures; self-play calibration limits transfer. See M-848_research_slate.md.
2026-11-22 / M849 protocol/resource stop: no spread-vs-win objective result. The exhaustive Rust oracle exceeded 60s and the fixture reused M846; do not repeat. M850 selected a different architecture: sampled information-set search, motivated by the M838 toy strategy-fusion witness and M839/M842 full-world enumeration caps. Transfer mechanism from Cowling et al. ISMCTS; Scrabble legality/information-state correctness remain to test. Sources and comparison in M-850_research_slate.md.
2026-11-22 / M851 verified only a necessary ISMCTS primitive: observable-state identity, split-blind node sharing, rack/bag conservation, deterministic sampling, and shared UCB statistics (12 synthetic cases). Next M853 tests whether shared nodes recur in actual legal Scrabble two-decision rollouts under sampled hidden racks. External mechanism is ISMCTS information-set aggregation; current evidence is toy/primitives only.
2026-11-22 / M853 did not test ISMCTS transfer. Capture eligibility used player ID as ply and therefore yielded zero roots; retire 8530101-8530132, no retry/rollout. This is an implementation defect. Correct the predicate only under documented policy exception with a fresh seed frame.
2026-11-22 / M854 captured invalid provenance: worker seed constant remained at retired 8530101-8530132 despite M854 reservation 8540101-8540132. Quarantine roots and retire both frames; no algorithm evidence. The capture-predicate unit repair itself passed, but seed/reservation binding was absent. Next repair must be tested against the manifest before any Game.new.
2026-11-22 / M855 observed no reusable future own-decision states across 16 hidden-rack samples/root in a fixed one-reply Greedy rollout (0/8 roots, singleton keys 128/128). The board/rack observation after the sampled opponent move uniquely identified each continuation in this cohort. M851 key primitive remains correct; the transfer assumption about near-horizon node collisions is unsupported here. No deeper budget or threshold retune on these roots.

2026-11-22 / M856 slate selected fixed-tail CVaR of continuation spread for a seed-free Tier-1 test after comparing Evaluation, Belief, and root-QD families. External transfer is the finite lower-tail objective from risk-sensitive RL; no Scrabble benefit is assumed. M857 must freeze one tail fraction and exact independent oracle before implementation. No data/seeds or strength evidence. See experiments/M-856_three-family_slate.md.

2026-11-22 / M857 preregistered score-conditioned tail utility: lower-tail quartile while tied/ahead, upper-tail quartile while behind. Five finite fixtures include hand-checkable lead/trail reversals, common-shift null, fractional-tail mass, and duplicate/tie case. Must implement isolated pure-Python scorer and independent threshold-form oracle, freeze hashes, then run once under 30s. No game data/seeds.

2026-11-22 / M857 Tier-1 mechanism pass: frozen sources unchanged; 20 focused cases passed in 1.475s under the 30s cap. The independent threshold-form oracle agreed on all finite cases, including lead/trail action selections, fractional tail mass, common translation, and duplicates/ties. This does not estimate prevalence or value in Scrabble. No game data/seeds or production integration. Next preregister a fresh local equal-scenario transfer diagnostic. See M857 results/checkpoint.

2026-11-22 / M857 selection correction: source search found the candidate duplicates native margin_cvar25 and M630/M631. The standalone test is an arithmetic check only, not novel algorithm evidence. M631's 5-pair screen was descriptive (+17.6, 95% CI [-158.43,+193.63]); confirmation failed before first game due wrong interpreter. Do not run M858 transfer/tune. New three-family slate must audit current symbols and archived hypotheses before selection. See M857 correction.
2026-11-22 / M858 three-family selection completed: Compute (exact two-query contingent VOI), Belief (joint rack/style posterior), and Evaluation (late-game spread vs win/loss utility) were compared. Audited M412/M691/M843 and M840/M634/M844/M849. Selected a seed-free exact complementarity toy for M859; amendment fixes conditional query independence. External sources: Sezener & Dayan UAI 2020 (dynamic computation value in MCTS), Russell & Wefald 1991 (decision-theoretic computational actions). No results/data reused; Tier 1 only.
2026-11-22 / M859 Tier 1 finite-mechanism result: after a transparent v01 test-fixture failure and pre-rerun amendment02, v02 passed four focused tests and the exhaustive runner in 1.622s; all hashes matched. All 12 contingent policies matched independent exact joint-mass evaluation; dynamic value 1, myopic and static controls 3/4, null 1/2. Synthetic complementarity only, no Scrabble transfer/strength. Next select M860 from a fresh three-family slate; see result/disposition and freezes.

2026-11-22 / M860 slate and preregistration: Search/OOS, Belief/POMCP, and Evaluation/win-probability utility were compared; OOS selected after source/history audit. Preregistered a fresh parameterized nonlocality witness, exact equilibrium/exploitability oracle, target-biased vs untargeted MCCFR, fixed streams/budgets, and stop gates before implementation. External sources: AAMAS 2015 OOS paper; OpenSpiel OOS inspected at HEAD 4956843d7375e29a4c986425c66f897d7ac15340; Cowling et al. ISMCTS; Silver & Veness POMCP. No external code copied and no Scrabble data/seeds used.

2026-11-22 / M860 source freeze v01 prepared before executing any experiment fixtures. Frozen isolated OOS/MCCFR prototype, exact oracle/runner, targeted estimator tests, preregistration and slate hashes; Python 3.13.14; one combined 30s run, no retries. Implementation reports maximum importance weight. No Scrabble data, production path, or strength claim. See source_freeze_v01.

2026-11-22 / M860 disposition: frozen runner 13.960s; four focused tests passed. Exact toy oracle/local exploitability gates passed; OOS exploitability <=.05 in 16/16 streams at 16k (mean .02353, median .02254), median p1 error .00908. At 4k OOS-control paired reduction +.01621, one-sided 95% bootstrap lower +.00378; statistical direction positive but required practical effect >=.05 failed. Post-run audit: terminal proposal probabilities were not independently enumerated and no separate full-tree CFR reference was implemented; protocol coverage incomplete. Exploratory only, no Scrabble inference; do not replay/tune same streams. Rotate away from Search.

2026-11-22 / M861 Belief-family selection and preregistration: three-state hidden type, noisy action-contingent observation, and later guess. Selected POMCP history-tree particles after comparing Compute allocation and terminal win utility. M838 lacked stochastic observations; M840 tested posterior calibration, not decision-time particle search; M839/M842 exact world enumeration resource stops remain. Exact Bayesian oracle, three observation controls, 16 paired seeds, and fixed 20k trajectory budget preregistered. Implementation and source freeze pending. No Scrabble data/seeds.

2026-11-22 / M861 source freeze v01 prepared before executing fixtures. Isolated POMCP history-only tree and leaked-state control; exact rational Bayesian oracle independently specifies channels and values. Python 3.13.14; 16 paired toy streams x three channels x 20k trajectories; one combined 30s run. No Scrabble resources or production code.

2026-11-22 / M861 v01 preflight stopped correctly: focused tests 3/4; exact rational 1/3 compared to float 1/3 caused assertion mismatch; runner not started. Amendment 01 records float tolerance 1e-15, retires smoke-touched label 8610001, reserves fresh 8611001-8611016, and keeps all gates/budget fixed. Freeze v02 hashes captured before any corrected execution.

2026-11-22 / M861 v02 stopped before algorithm work: four tests passed, but runner NameError in channel integrity expression occurred before all seed/scenario loops. No trajectories consumed. Per amendment02 retire labels 8611001-8611016, reserve 8612001-8612016, bind index, and freeze v03. No gates or budgets changed.

2026-11-22 / M861 v03 Tier-1 mechanism pass. Four focused tests and 16x3x2 fixed-budget runner passed in 18.712s; all hashes matched. POMCP exact root actions 16/16 in all channels; leaked-hidden determinization chose SAMPLE 16/16 noisy. Independent rational values matched. Anomaly: noisy SAMPLE estimate .65136 vs exact .70, with 768-4,770 root visits/20k; root under-exploration/value bias deserves next slate. No Scrabble/strength evidence or product change. v01/v02 pre-run failures and retired labels retained.

2026-11-22 / M862 source-level transfer: inspected Li, Nguyen & Jun, arXiv:2605.11324v1 (11 May 2026), Algorithm 2 and Appendix G experiments. SR-MCTS uses phase-based Successive Rejects with gaps reflecting cross-subtree and within-subtree uncertainty; its special whole-subtree elimination preserves minimax minima. Theory assumes independent 1-sub-Gaussian leaves; paper tests K=L=10 synthetic trees, budgets 2k-10k, 1,000 trials vs uniform/bottom-up SAR/SAR+Compare. M862 slate selects a new common-world paired-return adaptation; theory will not be claimed for correlated leaves. No source code copied. Exact preregistration pending.

2026-11-22 / M862 preregistered paired-world SR-MCTS. Primary comparison uses fresh 4x4 max-min tree and aligned common shocks; null and heterogeneous loadings are controls. Paired/independent SR-MCTS and paired/independent uniform are capped at 2,048 leaf calls. 128 discovery and 128 held-out confirmation streams; paired bootstrap on confirm only. Freeze v01 hashes captured before execution. No Scrabble data or source-code copy.

2026-11-22 / M862 pre-run source audit found incomplete automated checking of paired/independent reward marginals. Amendment01 adds exact rational support enumeration and a frozen gate/test; no algorithms, seeds, budget, thresholds, or statistics changed. Freeze v01 was never executed; v02 hashes captured before all tests/runner.

2026-11-22 / M862 v02 focused tests: 3 passed / 1 failed, implementation attempted a diagnostic minimum on a subtree whose leaves had all been eliminated. Runner did not start; no registered seeds consumed. Amendment02 preserves failure, changes diagnostic reporting only, retires unused stream block, reserves fresh 86210001-86210256, and freezes v03.

2026-11-22 / M862 stopped before runner after v03 suite 4/5. Failing assertion expected exact float 0.2 but accumulated report was 0.2000000000000001; independent action/count/elimination reference matched. No paired-world runner, no registered seeds, and no algorithm evidence. Preserve v01-v03 and two amendments; do not retry. Rotate to M863 Evaluation slate.

2026-11-22 / EX-286 disposition: all 20 valid local policy-reference states completed and both frozen manifests verified. Expected root work 0.9761 and CPU 0.9890 passed, but realized work was 4,690/5,696 (0.8234), failing the preregistered completed-work gate. Treatment/reference agreement 7/20 vs control 5/20; 10-cluster 95% interval [0,+25] points. The +3-state threshold and positive lower-bound rule failed. Treatment did trade total root trials for a greater full-depth fraction, but no equal-work or strength conclusion follows. Retire 2860101-2860110. Close adaptive wide-root screen; owner routing prohibits further discovery and returns to established integration-efficiency work. See EX-286 disposition/checkpoint.