# M676 preregistration: exact low-bag action-conditioned rack belief

**Date:** 2026-11-16. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 1 after M675 Search structure). **Status:** preregistered; no collection seeds reserved and no labels accessed.

## Claim and mechanism

For public NWL23 states after an opponent play where the bag contains 1–3 tiles, exhaustively enumerating the finite rack/bag support and weighting each old-rack hypothesis by the frozen T6 normalized static-equity likelihood will predict the opponent's current rack composition more accurately than the existing 64-particle T6/gamma=1 posterior. The mechanism is removal of finite-particle integration noise when the hidden support is small. This predicts a diagnostic improvement, not stronger play.

M642's high-bag gamma=1.25-vs-1 posterior comparison was inconclusive and failed its uniform safeguard. M676 holds the M642 control likelihood fixed (T6, gamma=1) and changes only finite-support integration at bag 1–3. It does not tune or reuse M642 labels. The treatment and particle control use the same public transition and action likelihood; the particle proposal uses a prospectively fixed seed. Uniform unseen-tile composition is a prespecified safety reference.

## Cohort and split

- After Tier 1 correctness and Tier 2 latency pass, reserve **80 fresh complete games** against pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, one helper thread and 12-second helper context. Expected next seed range is 20296238–20296317, subject to seed-ledger verification and reservation only after the source/runtime freeze.
- First 40 games are development; last 40 are heldout. No model fitting or threshold changes are performed on either split. Development may diagnose integrity and descriptor coverage only; heldout is scored once after prediction/source freezes.
- Select at most the first eligible state per game using public replay only: after an opponent **play**, current bag count is 1–3, the hidden opponent rack is nonempty, and all public transition fields needed by the frozen updater are valid. No rack label, panel outcome, or hidden tile order may influence selection.
- Use existing M642 collection/replay conventions, but distinct M676 scripts, artifacts, source freeze, and game seeds. Collection cap is 7,200 seconds, one attempt. Any helper timeout/panic, incomplete game, seed-coverage error, or integrity failure retires the entire reserved block; no retry, replacement, or pooling.
- Require at least 30 selected distinct games in heldout. If support is lower, stop before label scoring and classify cohort infeasible; do not extend the cohort.

## Frozen arms and scoring

- **Control:** existing `update_rack_posterior` with 64 particles, T6, gamma=1, normalized full-support softmax, 500ms cap, deterministic proposal seed `game_seed*1009 + turn_index`.
- **Treatment:** exact physical multiset enumeration under the same T6/gamma=1 action likelihood. Enumerate every possible residual old rack, weight by its hypergeometric prior and legal-action probability, then enumerate the without-replacement refill and aggregate posterior mass by current rack. Do not discard any rack with positive likelihood. Exact update cap: 1,200ms per state; timeout yields a declared uniform fallback and counts as a treatment failure, never a partial posterior.
- **Reference:** uniform current unseen-tile composition at the observed rack size.
- For each arm, predict the normalized 27-type rack composition. Primary outcome is per-state normalized composition Brier score on Macondo's actual opponent rack after the observed play. Primary contrast is exact minus particle, equally weighted by selected heldout game. Score once after the label-blind predictions and their hashes are frozen.
- Report game-cluster bootstrap 95% percentile interval with 20,000 resamples and fixed bootstrap seed 67650001, mean/median latency, p95/max latency, enumeration support size, exact posterior ESS, control update/fallback rate, and treatment fallback rate.

## Gates and falsification

Tier 1 must show exact multiset probabilities sum to one, match an independent physical-tile-subset oracle on small cases, preserve tile/rack sizes through refill, reject invalid counts and zero-evidence actions, and agree with a high-particle Monte Carlo expectation within a preregistered numerical tolerance on deterministic fixtures. No Macondo seeds are reserved before these checks pass.

Tier 2 uses at least 20 locally generated legal NWL23 states with bag 1–3 and no hidden-rack labels passed to the predictor. At least 75% of exact updates must finish within 1,200ms and no call may exceed the 2,000ms hard watchdog. Failure stops M676 before external collection and retires only local feasibility seeds. Freeze the measured candidate source/runtime before seed reservation.

Heldout advancement requires all of: at least 30 selected game groups; full replay, legality, tile-conservation, rack-isolation, and hash integrity; exact update completes within 1,200ms on at least 75% of selected states; treatment fallback rate no greater than 10%; exact-minus-particle Brier mean at most **-0.00001** with 95% game-cluster interval upper endpoint **below 0**; and exact-minus-uniform Brier mean no greater than **+0.00010**. The performance gate is predictive only. If the primary interval's lower endpoint is above zero, classify evidence against this exact-integration treatment on the registered domain. Other misses are inconclusive or infeasible according to the failed gate. No tuning on heldout data and no competitive-strength, production, default, champion, EX-182, or ladder inference.

## Resource, integrity, and promotion boundaries

The exact arm is not compute-matched to 64 particles; this is a rack-prediction experiment and latency is an explicit gate, not a strength comparison. Use the repository's pinned interpreter/native extension and freeze every executable, script, lexicon, runtime, opponent, seed, and analysis input before collection. Predictions must be label-blind and immutable before scoring. Never persist actual hidden racks or bag order in public cohort artifacts. No promotion or production integration is authorized. A later playing-strength test requires a separate preregistered compute-matched experiment and the official ladder gate.

## Independent mechanism perspectives

- **First principles:** finite posterior prediction is a Rao–Blackwellized expectation over all hidden rack/refill branches; the treatment removes sampling variance but cannot correct a misspecified action likelihood. Therefore the strongest causal prediction is lower Brier than a finite particle estimate, not necessarily improved calibrated inference under Macondo's true policy.
- **Adversarial critic:** Macondo's action policy may not match T6 static-equity softmax; exactness can make a misspecified likelihood confidently wrong. Rack composition is a lossy score target, and many bag-1–3 states may never occur. The uniform safeguard, game-heldout split, fallback accounting, and no-strength boundary address these risks.
- **Cross-domain transfer:** Richards & Amir formulate Scrabble rack inference by Bayes reweighting a hypergeometric rack prior with observed-action likelihood. POMCP (Silver & Veness) uses particle beliefs when support is large; M676 tests the complementary exact-enumeration regime where the late-bag support is small. These sources motivate mechanisms only; their reported results do not establish M676's claim.
- **Divergent alternative:** abandon action likelihood and solve support as a constraint problem using only whether the played word can be formed. This is more robust to policy misspecification but discards choice information. It remains archived as a follow-up hypothesis if T6 exact inference fails calibration for model-mismatch reasons; do not add it to this treatment.

Primary sources: Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007, https://ijcai.org/proceedings/2007/239; Silver & Veness, *Monte-Carlo Planning in Large POMDPs*, NeurIPS 2010, https://papers.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf; Macondo v0.13.9 implementation overview, https://domino14.github.io/macondo/howitworks.html. The sources motivate Bayes-conditioned rack inference, particle approximation, and GADDAG move generation; their original domains do not validate M676. No external code is copied.

## Reproduction sequence

1. Implement a standalone exact multiset belief utility and independent physical-subset tests; run Tier 1.
2. Build a label-blind public-state feasibility harness and run Tier 2 on fresh local seeds 6760001–6760020; retire these seeds after one attempt.
3. Freeze source/runtime, verify the current seed ledger, then reserve the 80-game block and append the reservation to `docs/plan/benchmark-seeds.md`.
4. Run the frozen collector once; validate all public replay and label-isolation invariants before prediction.
5. Freeze predictions before opening rack labels; score once on heldout and archive disposition.
