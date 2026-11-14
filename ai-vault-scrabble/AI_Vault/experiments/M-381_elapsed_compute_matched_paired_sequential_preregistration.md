# M-381 — elapsed-compute-matched paired sequential allocation

## Question and hypothesis

M-380 verified exact fixed-work parity but failed its five-pair spread continuation screen (treatment minus control −57.6, against required `> -40`). Its registered 96 candidate-world calls were not elapsed-compute matched: treatment mean search plus root-generation time was 1,302.123 ms/decision versus 1,752.964 ms for control. This experiment tests whether spending paired sequential halving's measured call-time savings on more paired worlds restores competitive value under a matched elapsed-compute budget.

**H1:** With the same stable 12-root pool and common game settings, paired sequential halving at 144 candidate-world calls/eligible decision will use approximately the same elapsed search compute as `uniform_fixed12` at 96 calls, and will improve fresh paired match spread against M-357 `macondo-simming`.

The M-380 outcome cohort is not reused or used to adjust move values. The 144-call treatment budget is set from the pre-registered M-380 runtime summaries only: predicted compute ratio `(12-trial paired rollout time + paired root generation)/(8-trial control rollout time + control root generation) = 0.935`. M-380's game spreads do not enter this calculation.

## Divergent successor hypotheses retained

These mechanisms are not combined in M-381:

1. **M-381A, selected:** spend paired sampling's lower per-call cost on 50% more worlds. This most directly separates “bad selection at fixed work” from “too little work per elapsed CPU second.”
2. **M-382B, retained:** allocate paired worlds by uncertainty of candidate-return differences, using measured paired-difference variance and score gaps instead of deterministic halving. This tests OCBA/racing allocation, but needs a separate mechanism-isolation study and its own protocol.
3. **M-383C, retained:** protect a preregistered strong incumbent (static equity or max-score leader) from early elimination, then allow sampled challengers to replace it only under a robust criterion. This is a safety-constrained selection idea, not part of M-381.

### Sequential independent perspectives

- **First-principles:** the relevant cost is expected error in the selected move per unit decision compute, with game spread as the final utility. Equal world-call counts are only a proxy when evaluating a shared world costs less than an independent world.
- **Adversarial critic:** M-380 has only five pairs, all deltas happened to be negative, and the two policies followed different game paths. Exact-endgame solve counts also differed (5 versus 1); that is descriptive, not causal. The screen is a stop gate, not a population harm estimate.
- **Cross-domain transfer:** common-random-number bandit work motivates using paired differences; finite-budget ranking-and-selection work warns allocation should depend on actual budget size. Neither source establishes Scrabble strength or a guarantee for this non-Gaussian, state-changing game.
- **Algorithm inventor:** a 12-trial paired schedule yields four equal 36-call stages, with 12, 6, 3, then 2 active roots. Cumulative visit counts are 3 for six eliminated roots, 9 for three, 21 for one, and 39 for two finalists (144 total). It gives the existing selector 50% more evidence while targeting control-like CPU time.
- **Experimental scientist:** hold the root pool and game configuration fixed, change only paired-work count from 96 to 144, preregister an independent elapsed-time parity gate, and stop before confirm if that gate or the spread screen fails.
- **Performance engineer:** M-380 measured mean search time 1,037.834 vs 673.850 ms/decision and mean root generation 715.130 vs 628.273 ms. The combined metric predicts a 0.935 treatment/control ratio at 144 calls; real panels must verify it.

## Source-level transfer and provenance

- Liu and Bubeck, COLT 2014, [Most Correlated Arms Identification](https://www.microsoft.com/en-us/research/wp-content/uploads/2017/01/LB14.pdf), version dated 2014-04-23. Their mechanism adaptively samples subsets of a shared observation vector and uses a difference-based correlation estimate `1 - mean((X_i-X_j)^2)/2`; the estimator becomes more accurate as correlation approaches one. Their model assumes iid Gaussian vectors, unit marginal variances, and nonnegative correlations. Mitsake's candidate returns share rack/draw worlds, but their distribution is discrete, position-dependent, and non-Gaussian, so the paper supplies a mechanism idea only, not a transferable theorem. A later M-382 diagnostic may estimate candidate-pair difference variance directly.
- Cao et al., EJOR 2025, arXiv [2304.02377v4](https://arxiv.org/html/2304.02377v4), revised 2025-04-11. Their budget-adaptive OCBA rule adjusts allocation ratios for finite total budget and develops FAA/DAA. The paper explicitly assumes independent design observations and normal sampling for its analysis; it does not model common random numbers. Transfer here is the falsifiable point that a finite budget's size changes the allocation decision, not its allocation formula. M-381 directly tests a larger call allocation at matched measured cost.
- Yang, Tan, and Jin, JMLR 27(86), 2026, [Best Arm Identification with Minimal Regret](https://www.jmlr.org/beta/papers/v27/24-1612.html). They formalize a tension between identifying the best arm and regret incurred before stopping, and propose Double KL-UCB for single-parameter exponential families. The online Scrabble analogy is limited because search-world evaluations do not change the real board, while playing the selected move does; this motivates the future M-383 incumbent-protection family, not M-381 code.
- No source code is copied. All three papers are used for mechanism provenance only; their assumptions and evaluation domains differ from Mitsake.

## Treatment, control, and settings

| Arm | Allocator | Trials | Eligible calls | Schedule |
|---|---|---:|---:|---|
| Control | `uniform_fixed12` | 8 | 96 | 8 independent worlds for each of 12 stable roots |
| Treatment | `paired_sequential_halving` | 12 | 144 | Active counts `[12,6,3,2]`; added shared-world rounds `[3,6,12,18]` |

Both use the same stable top-12 `equity_score_union` list per legal state, NWL23, M-357 `macondo-simming`, depth 2, 6,000 ms cap, legacy transition/utility, uniform rack model, max-score reply, spread objective, exact-endgame threshold 6, serial rollouts, and no other search options. Existing M-380 8-trial behavior and production defaults remain unchanged. The only engine change is to admit the mathematically valid 12-trial case for the named paired allocator.

## Cohorts, gates, and analysis

- Fresh screen pairs: seeds `20266794-20266798`, five games per arm, control then treatment, same seat by seed, no retries/replacements, two-hour total cap.
- Before treatment, M-310 must pass the complete control panel and every eligible control record must show 12 unique roots, exactly 96 completed calls, `[8]*12` visits, no fallback/cap.
- Both M-310 audits must pass, both panels must be complete, paired seats must match, and all eligible treatment records must show 12 unique roots, exactly 144 completed calls, visit multiset `[3]*6 + [9]*3 + [21] + [39]*2`, no fallback/cap.
- **Elapsed-compute parity gate:** compare panel `mean_search_ms_per_decision + mean_root_gen_ms_per_decision` between arms. Treatment/control must be in `[0.90, 1.10]`. If outside, the equal-compute strength comparison is inconclusive and conditional confirm is not run.
- **Screen continuation:** all correctness, M-310, and elapsed-compute gates pass; cap-hit fraction gap at most 0.05; paired mean spread delta treatment minus control `> -40`. Otherwise stop and retire confirm seeds.
- Conditional confirm: fresh paired seeds `20266799-20266818`, 20 games per arm, treatment first then control, four-hour cap. Screen games are excluded.
- Primary confirm: paired final spread delta, 20 pairs; 10,000 paired bootstrap resamples, seed `3810001`. Signal requires mean `>= +8`, 95% lower endpoint `> 0`, all exact-root/call/time/cap gates, and M-310 both arms. Harm is mean `<= -8` or upper endpoint `< 0`; otherwise inconclusive.
- Next fresh seed after the registered blocks: `20266819`.
- Any outcome is exploration evidence only. No champion, default, EX-182, M-301, or promotion changes.

## Correctness and falsification

Before collection, validate the 12-trial Rust schedule (`[3,6,12,18]` rounds; 144 completed evaluations), same-state root identity parity, control's unchanged 96-call behavior, panel schema, analyzer screen/confirm and elapsed-time gates, M-310 paths, seed validity, and output paths. Run release build, Rust tests, focused tests, and the full quality floor. Freeze all source, native extension, analyzer/test, Macondo, and CGP helper hashes before control collection.

H1's screen prediction is falsified at this configuration if the clean, elapsed-time-matched screen has mean delta `<= -40`. A failure of elapsed-time parity is an evaluator/design failure for the strength contrast, not evidence that the selection mechanism is stronger or weaker. A screen pass only permits the independent confirm; it is not itself a strength claim.

## Implementation freeze before collection

The preregistered 12-trial Rust schedule and Python court are implemented. The release wheel built successfully; 75 Rust library tests passed; `cargo fmt --check` passed; 13 focused M-381/M-378/M-379 tests passed; the full Python suite reached 100% with no failures observed (one skip). Native tests confirmed the 144-call visit multiset and same-state 12-root identity; synthetic merged-panel tests covered exact schedules, low-root reporting, cap/fallback rejection, elapsed-compute pass/fail, fixed seed blocks, and the deterministic confirm bootstrap. See `M-381_implementation_freeze.json` for SHA-256 hashes of 24 implementation, test, binary, and protocol inputs. No M-381 panel seeds have been run.
