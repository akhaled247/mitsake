# Macondo v0.13.9 RangeFinder source note

**Audit status:** preliminary source-level transfer note, 2026-11-20. It records the first-pass mechanism for M783 hypothesis selection; it is not a complete parity or strength audit.

## Pin, provenance and license

Source is Go module `github.com/domino14/macondo@v0.13.9`, pinned in the project audit to dependency commit `8a2a24b89445e52162b37ff850e2c1f944fca797`. The local module cache path was `C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9`. The source is GPL-3.0; use for research and reimplement the documented behavior with attribution. No source was copied into Mitsake.

SHA-256 of inspected files:

| File | SHA-256 |
|---|---|
| `rangefinder/inference.go` | `be72db3f039c70bbc911a5d1d4eb68a1f9dbc5a14bdab12a5c200e184b7b667a` |
| `rangefinder/refine.go` | `5479ac097aae3d097fe998f707d4a20362e5a74d021fe13318293344e91986c1` |
| `rangefinder/enumerate.go` | `1c4ad86e2c42d3c2975b1593cf496319f47e6ec920d66b6babf39aa207c9fd01` |
| `rangefinder/imputation.go` | `44604001735e4b22fdff70112f1929c0be18c27016962b33f5effe387ee80758` |
| `ai/bot/elite.go` | `ec89de7d713d91a8320c4cec6e2cddd144f3a492f7c30708d806131e5d459d6f` |

The first-pass reading also covered `rangefinder/inference.md`, `ai/bot/bot_player.go`, and `montecarlo/montecarlo.go`; hash and function-level audit of those files remains outstanding.

## Mechanism observed

Macondo's posterior conditions hidden opponent rack/leave candidates on the opponent's observed action. Candidate leaves receive a multivariate-hypergeometric prior. For a candidate, Macondo generates/ranks plausible replies using mini-simulated win probability and gives the observed play a softmax likelihood over log-odds; the default softmax temperature is 0.05, with configurable bag-size schedules. This is materially different from a scalar leave lookup and from an unconditional uniform rack draw.

The algorithm combines multiple support regimes:

- If the number of distinct leaves is small (default enumeration threshold 750), enumerate the support with exact prior mass and evaluate it.
- Otherwise, use Monte Carlo inference over candidate leaves and mini-simulated responses.
- Refine rounds sample from the current posterior with extra proposal mass for uncertain candidates; importance weights correct the proposal, then the response likelihood is recalibrated. The source comment describes this as a measure-impute-recalibrate loop.
- The resulting posterior is consumed as a complete distribution when complete; otherwise weighted racks are sampled when the support exceeds the simulator's inference limit. Too few inferred racks are skipped by the bot wrapper.
- `elite.go` activates inference only for bot types for which `HasInfer` is true. M782's frozen panel confirms `macondo_bot_code = SIMMING_BOT`, not `SIMMING_INFER_BOT`, so RangeFinder was **not** the Macondo benchmark's active mechanism in M782. It is a transfer target from a stronger Macondo configuration, not an explanation for the observed M782 loss. Verify the opponent code/config for every future study before making that attribution.

Resource warning: the source documents a default paired inference budget of 200 measured leaves and estimates approximately 470 ms per leaf single-threaded at default mini-simulation depth, about 94 seconds for 200 leaves. Wall-time mode can use a 20-second default; a count budget avoids load-sensitive stopping but can be much more expensive. This is orders of magnitude above the M752 package's observed Mitsake CPU per cluster, so a faithful direct port may not satisfy the current efficiency objective without an explicitly bounded approximation.

## Transfer judgment and unresolved work

The broad principle worth testing is **action-conditioned probability over complete hidden racks, with exact prior mass and a calibrated response likelihood**. The least justified part to copy is Macondo's expensive mini-simulation likelihood budget. A useful Mitsake experiment should compare its current `counterfactual_choice_filter` and other full-rack posterior modes against the pinned mechanism's assumptions, then test held-out prediction and inference cost. M739's failed pooled action-choice predictor is related but not identical; M629's one-tile-leave cohort was infeasible. Do not reuse either opened cohort to claim independent predictive validation.

Before preregistration, finish these checks: exact `HasInfer`/bot config for M782's pinned opponent; exact RangeFinder proposal, likelihood and imputation defaults; full inference file hashes; corresponding Mitsake algorithms/constraints and existing experiment results; and whether a cheap calibrated surrogate can be isolated without changing the opponent's observed action semantics. A predictive win would still require a separate fixed-compute decision-value comparison and then fresh competitive strength evidence. No default, candidate registry, or champion changes are authorized by this note.

## Completed route audit (2026-11-20)

The proposed M783 full-rack posterior screen overlaps substantially with earlier direct Macondo RangeFinder studies and should not be preregistered unchanged:

- `bot.HasInfer` returns true only for `SIMMING_INFER_BOT` and `SIMMING_INFER_BOT_NO_EG`; M782 explicitly used `SIMMING_BOT`, so its opponent did not run inference.
- Mitsake's `update_rack_posterior` already reconstructs the observed placement and exact public bag/unseen transition, samples candidate old racks/refills, and weights candidates with static-equity likelihoods. Its normalized likelihood uses the complete legal-play set; its counterfactual filter instead applies a hard top-three/15-point support rule. This is code already present, not an absent feature.
- Macondo's pinned RangeFinder is materially different at the likelihood stage: it restores history, conditions prior samples on the observed play, evaluates candidate racks with ten-ply mini-sims (200 iterations by default), applies a temperature-0.05 softmax to log-odds of win probability, then imputes a complete posterior from measured samples. Refinement uses posterior-focused proposals and importance correction. This is a much more expensive policy likelihood than Mitsake's static-equity likelihood.
- The repository already exercised the exact pinned mechanism with history-aware reconstruction. M539 observed positive true-leave lift in 3/5 opened states at budget 10, but all five calls exceeded the 3-second decision context; M545 had 5/5 positives in a five-game discovery cohort; independent M548 failed its 70% gate at 5/9, with 2-6 of 10 requested simulations completed per state. M550 found that additional inference increased lift in only 5/9 paired states. M551 found high Monte Carlo sign instability (8/9 states changed sign across runs) and failed its ensemble gate. These are not independent evidence for general predictive value.
- M552 and fresh M553 both failed the preregistered exact-rack immediate-reply proxy for RangeFinder-guided decisions (2/9 favorable states in each; mean deltas -17.67 and -25.78 points). These narrow tactical proxies are not full-game strength evidence, but they directly block repeating a predictive-only screen as if it addressed the known decision-value gap.
- Existing Mitsake posterior evidence is also unfavorable or infeasible: M402 failed its compute-match and absolute-strength screen; M528's prospective rack-composition score worsened Brier by 7.12%; M629 had only six eligible one-tile plays; M739's pooled action-choice model failed its held-out log-score gate. These results are different mechanisms, so they do not falsify Bayesian inference as a whole.

**Decision:** close the M783 proposal as a duplicate-route/no-advance decision. Do not reserve fresh seed 20297436, rerun a RangeFinder predictive screen, or interpret this audit as a new negative strength result. A future inference experiment would need a new causal mechanism that addresses the observed instability and lack of decision value, not merely a fresh cohort or a larger mini-simulation budget. Re-rank the remaining source-to-Mitsake integration gaps under the owner directive before selecting another candidate. No seeds were consumed by this audit.

## Pinned source hashes added in this audit

The local module cache files under `github.com/domino14/macondo@v0.13.9` were rechecked against the project pin. SHA-256: `rangefinder/score.go` `45AEF6F21E62CC46567FF00B4181526A6E641E01B3CE4441E827132BA58DEE3D`; `ai/bot/types.go` `57A3819BEEB31AA781521BCD4FD02760484E6AB33976A38083C8B7036E6F0125`. These complete hashes supplement the core inference file hashes above.

Primary references: pinned Macondo source files above; `docs/plan/mitsake-integration-efficiency-gap-matrix.md`; `experiments/M-739_development_results.md`; `experiments/M-629_action_conditioned_rack_posterior_results.md`; and M782 closure artifacts.
