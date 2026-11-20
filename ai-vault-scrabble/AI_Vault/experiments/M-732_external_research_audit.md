# M732 external source audit and transfer note

**Reviewed:** 2026-11-19. Collection ended INCOMPLETE; no game scores/spreads or treatment contrasts were inspected. No external code was copied.

## Macondo source/version check

- **Primary source:** [Macondo releases](https://github.com/domino14/macondo/releases), page viewed 2026-11-19. It lists v0.13.9 at signed commit `8a2a24b`, released 2026-10-19. Release notes include Transformer value-net work, reporting `macondo-tf` at 57.65% versus HastyBot in its own test, plus endgame and inference changes. This is a project-reported result in Macondo's own benchmark; it does not compare Mitsake and cannot be transferred as a strength estimate.
- **Pinned-binary provenance:** local `go version -m .tools/macondo-v0.13.9/macondo.exe` reports module v0.13.9, `vcs.revision=8a2a24b89445e52162b37ff850e2c1f944fca797`, matching the signed release commit, and `vcs.modified=false`. The executable SHA-256 remains the stronger artifact identity in the M732 freeze.
- **Transfer:** M732's exact binary hash and label are frozen at v0.13.9. The repository's general ladder sheet still names v0.13.8; that baseline/version policy is not changed during a frozen M732 run. Any ladder upgrade should be a separate, version-pinned benchmark decision, because v0.13.9 changes the opponent itself and may change the strength ordering.

## Scrabble opponent modeling

- **Primary paper:** Mark Richards and Eyal Amir, [Opponent Modeling in Scrabble](https://ijcai.org/proceedings/2007/239), IJCAI-07, 2007, pp. 1482-1486. Full text reviewed 2026-11-19.
- **Mechanism:** Their simulation separates (1) a Bayesian posterior over possible opponent rack leaves, using a hypergeometric unseen-tile prior and a play-likelihood model, from (2) the opponent's reply choice. They approximate the reply choice as the highest static score-plus-leave move and use that deterministic likelihood to condition racks. In 630 games against Quackle 0.91, their inference player averaged 5.2 more points/game and won 18 more games; reported permutation-test p<0.045. Their perfect-rack information experiment averaged +37 points over 127 games. These are historical results on a different engine/version and setting.
- **M732 relation:** M732 isolates the reply-choice distribution while keeping the existing rack draw and root search fixed. Its softmax reply arm tests whether stochastic profile-conditioned replies help at matched root support and compute; it does not test rack inference or a joint rack-and-policy posterior. A positive M732 result would support only this downstream reply component against the two pinned profiles, not the full Bayesian mechanism or general strength.
- **Cross-domain caveat:** The paper's deterministic `P(play|rack)` can eliminate racks harshly. A possible later high-upside direction is a joint posterior over rack and policy style, with calibrated soft action likelihoods, rather than multiplying an unconditioned rack draw by a fixed policy map. This requires a distinct fresh-data experiment and must not be tuned on M732 outcomes.

## Quackle simulation architecture

- **Primary documentation:** Jason Katz-Brown and John O'Laughlin, [How Quackle Plays Scrabble](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html), viewed 2026-11-19.
- **Mechanism:** Quackle's documented pipeline generates all plays with a GADDAG, ranks them by score plus leave, keeps a top candidate list, and simulates candidate play -> random opponent rack and top static reply -> own replenishment and reply; a score-and-tiles-left table estimates win probability. The document reports about 300 iterations/candidate for its described version, not a current cross-engine budget.
- **Transfer:** It grounds the choice of max-static-reply control and shallow stochastic reply simulation. M732's same-clock comparison asks whether profile-conditioned stochastic replies improve that approximation. Quackle's old iteration count, implementation, and benchmark results are not used as a target.

## Falsifiable follow-on hypotheses

1. If M732 improves HASTY but not SIMMING, the result supports profile-specific policy response but not a shared map. A held-out third policy is needed before claiming broad opponent transfer.
2. If M732 fails despite the M704 action-likelihood result, predictive calibration may not translate into decision value, or uniform rack draws may mask the action-model gain. A subsequent experiment should first separate those mechanisms with fresh games and equal compute.
3. If profile-conditioned replies help only in volatile/high-bag states, phase-conditional compute allocation or a joint rack-policy posterior could offer more value than a whole-game fixed map. Any such hypothesis requires preregistration and a new diversity slate after M732 disposition.


## Source-verified Macondo timeout failure path

- **Source:** official Go module `github.com/domino14/macondo@v0.13.9`, VCS revision `8a2a24b89445e52162b37ff850e2c1f944fca797`, verified unmodified. `endgame/negamax/solver.go`, `Solver.Solve` lines 2173-2179, suppresses `context.Canceled` and `context.DeadlineExceeded` and returns `bestSeq` even if empty. `ai/bot/elite.go`, `endGameBest` lines 158-165, returns only on non-nil error then evaluates `seq[0]` without an empty-sequence guard. The failed helper log's deadline followed by this panic is therefore explained by an identified source path. This does not prove which position or internal search state caused the empty PV. M732 game-level data remains quarantined and was not read.
- **License/provenance:** the Go module's `LICENSE.md` identifies GPL-3.0. Source was inspected from the official module cache at the pinned release revision; no source was copied or modified in Mitsake. Any future code transfer would require a separate license review.
- **Operational implication:** a larger helper deadline may change the opponent's computational budget and is not an automatic fix. Before another Macondo strength panel, freeze a fair helper-time policy and verify the exact pinned binary/configuration on seed-free fixtures.
