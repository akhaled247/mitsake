# M-333 preregistration: ESS-triggered sequential rack posterior

**Registered:** 2026-11-07, before implementation and before examining algorithm outcomes. **Amendment 1:** the planned EX-281 trace lacks acting racks, so replace that validation set as specified below; no M-333 algorithm outcomes had been computed. **Lane:** mechanism validation only; no strength seeds or promotion. **Baseline:** fixed 128-particle GADDAG posterior. **Reference control:** fixed 64-particle GADDAG posterior.

## Divergent investigations

1. **First-principles:** The posterior is an importance-weighted estimate over public-consistent opponent racks. More particles reduce Monte Carlo noise but cost legal-move enumeration; decision usefulness, not particle count, is the target. ESS summarizes weight concentration, not estimator bias or root-move confidence.
2. **Adversarial critic:** A high ESS can coexist with a root action that changes after more samples; a low ESS can be harmless when all candidate moves value racks similarly. An ESS stop can fail through proposal misspecification or a rare rack class carrying strategic value. Require held-out root-action comparisons against a fixed high-budget reference.
3. **Cross-domain:** Bayesian best-arm identification uses sequential evidence and stops when the leading option is sufficiently separated, rather than paying a fixed sample count. Direct confidence bounds on Scrabble move values would be preferable, but require search-value samples conditioned on the same rack worlds. This first experiment tests ESS as a cheap proxy; it does not claim a best-arm confidence guarantee. See Shang et al. (2020), [Fixed-Confidence Guarantees for Bayesian Best-Arm Identification](https://proceedings.mlr.press/v108/shang20a.html), and Russo (2016), [Simple Bayesian Algorithms for Best Arm Identification](https://proceedings.mlr.press/v49/russo16.html).
4. **Algorithm inventor:** Start with 64 likelihood-weighted rack proposals; after each 16-world batch, recompute effective sample size over the accumulated, duplicate-merged current-rack posterior. Stop at ESS >=45 or at 128 worlds. Preserve draw order and aggregate all raw likelihood mass, so stopping is a prefix of the fixed-128 estimator.
5. **Experimental scientist:** Calibrate the one threshold on reused M-315 development states only. The separate held-out validation uses the amended local simulation set specified below. Compare adaptive and fixed 64/128 with paired state seeds, common first 64 proposals, same SearchAgent seed, and identical search configuration. Clustered game states limit inference; this is a mechanism screen, not a strength estimate.
6. **Performance engineer:** EX-281 telemetry reports 3,855 ms under `root_gen_seconds`, but source audit later found this timer encloses the whole native depth-2 search call, not just root generation. Adaptive posterior work may save inference time, but no specific native hot stage is yet known. Report posterior time and whole-decision time separately; do not attribute the remainder to root generation.

## Development calibration (not validation)

On the 20 reused M-315 states from M-332, a threshold of 45 stops at 64 for 7 states and routes 13 to 128. It matches the 128-world root action on 20/20 development states. Using the measured fixed-update times as a conservative stand-in, the resulting mean is about 504 ms versus 848 ms for fixed 128 (about 40.6% lower); actual prefix execution should avoid recomputing the first 64. This threshold was selected on reused data and must not be reported as held-out evidence. The calibration script and exact rows will be archived with results.

## Algorithm and implementation

Add a new opt-in model `observed_play_softmax_adaptive_gaddag_posterior`; leave every existing model and default unchanged. It must:

- use the existing public-only normalized softmax likelihood at tau=3;
- evaluate the same seeded proposal sequence as fixed 128, in batches of 16 after the first 64;
- stop at the first batch boundary where merged-posterior ESS >=45, or hard-stop at 128;
- produce identical normalized posterior weights, particles, and diagnostics to fixed 128 when the hard cap is reached with the same RNG stream;
- remain legal, deterministic under its supplied RNG, and bounded to at most 128 proposals.

## Held-out procedure and gates

**Amendment 1 (2026-11-07, before held-out algorithm outcomes):** The EX-281 turn JSONL records boards and rack sizes but intentionally omits Mitsake's acting rack. A first script invocation failed on all 51 candidate rows with `KeyError: acting_rack_before`; no M-333 model was evaluated on those rows. Preserve that failed input audit at `M-333_adaptive_ess_heldout_EX281.json`. Replace the unavailable holdout with a fresh, deterministic local simulation dataset generated under this amendment, before computing any adaptive-vs-fixed outcomes.

Generate 20 NWL23 games using 20 recorded internal simulation seeds beginning at 333000. Player 0 and player 1 both use the same temperature-3 softmax-over-static-equity legal-play policy; when no play is available, use the engine's standard exchange/pass fallback. Capture player 0's rack in turn telemetry. Mechanically retain the first two transitions per game where an opponent legal play is bracketed by player-0 moves, reply turn index is >=8, and bag count before that reply is 20..60 inclusive. The target is 40 state observations across 20 independent game seeds. These are model-matched controlled mechanism states, not competitive or strength evidence and not benchmark strength seeds. EX-281 outcomes and seeds remain retired.

For each state, compare fixed64, adaptive, and fixed128 in alternating order, using common proposal prefixes and the same search RNG/configuration. Report completed states, failures/fallbacks, particles used, ESS, posterior-weight difference when both run 128, inference ms, complete decision ms, the native search-call duration, and root action agreement against fixed128 and fixed64. Preserve per-state rows. **Measurement-source correction after the run:** the existing `root_gen_seconds` field is the whole `search_choose_depth2` FFI call, not pure root generation; the held-out JSON retains the historical field name, while the results use the corrected interpretation.

Pass only if all 40 states complete; no correctness/parity errors or adaptive-only fallbacks occur; adaptive agrees with fixed128 on at least 36/40 roots (>=90%); and mean adaptive likelihood-update time is at least 15% below fixed128. Also report whether adaptive root agreement exceeds fixed64. Do not retune threshold on the held-out simulation set. If the proxy fails, reject this threshold rule and consider direct sequential root-value confidence bounds as a separate experiment. No strength panel or champion change follows from this mechanism screen.

## Falsification

The hypothesis is falsified if ESS<45 fails to identify enough 64-vs-128 root changes, if adaptive agreement is below 36/40, or if staged-batch overhead erases >=15% update-time savings. Passing shows only that this threshold is a useful cost/stability policy on this held-out simulation set; it does not establish competitive strength, unbiased posterior convergence, or a confidence guarantee.

## Reproduction

After implementation: run focused posterior/GADDAG tests, Rust release build, and the preregistered M-333 script with Rust enabled. Save development calibration and held-out validation JSON under `ai-vault-scrabble/AI_Vault/experiments/`. No seed allocation is required. Keep the full EX-182 promotion court and all defaults unchanged.
