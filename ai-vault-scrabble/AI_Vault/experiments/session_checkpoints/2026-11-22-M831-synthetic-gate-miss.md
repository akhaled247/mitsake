# M831 synthetic gate-miss checkpoint

## Research state

- Mission remains open: discover and validate general Scrabble strength improvements. Do not mark complete on diagnostic progress.
- Champion remains `champion-guarded-legacy-depth1`; production defaults/promotion gates unchanged.
- M827-M830 outcomes and dispositions are recorded in their experiment folders. Their exact routes are closed; no data/cohort reuse.
- M831 blank-count stratification is complete, synthetic only. Its preregistered 15% centered contrast-MSE gate missed at 13.3336%. The paired simple-regret gain was +0.014386 with 95% interval [+0.010436,+0.017970]. Null penalty was +0.002368 [0.000378,0.004524], misspecified response improved regret, and max absolute treatment bias was 0.00739. Deterministic replay and finite-bag/conditional sampler checks passed. Runtime was 298.708 of 300 seconds.
- M831 status is **gate missed**, not a Scrabble result. Do not retune seed 83101, alter the threshold, or proceed directly to fresh-root integration.
- M796 competitive-panel host limitation and M815 NWL23 cloud-rights limitation remain. No Macondo or official benchmark seed was used in M827-M831.

## Active next experiment: M832

The selected new mechanism is adaptive allocation across exact blank-count strata, targeting within-stratum action-contrast dispersion. M831's proportional allocation showed modest signal; Neyman allocation suggests more samples for strata with high conditional variance. The primary transfer source is Carpentier & Munos, *Finite Time Analysis of Stratified Sampling for Monte Carlo*, NeurIPS 2011; its exact MC-UCB index, assumptions, and Scrabble transfer boundary are documented in `experiments/M-832_research_slate.md`.

### Continuation steps

1. Write M832 preregistration before outcomes. Specify a bounded heteroscedastic synthetic generator; IID and M831 fixed proportional controls; the adaptive index and confidence/range constant; exact world budget; primary centered-action-contrast error/regret metrics; robustness and bias thresholds; and one seed.
2. Use a decision-focused scalar proxy: per-world RMS of action values after subtracting the across-action mean, with within-stratum sample variance estimated after removing each action's stratum sample mean. Explicitly audit common-mode noise, which should not draw adaptive samples because it cancels from action contrasts.
3. Retain exactly 64 evaluated worlds per arm and minimum initial coverage per active stratum. Report adaptive stratum counts and compare against an oracle Neyman allocation only as a labeled upper bound. Do not claim the paper's theoretical guarantee applies to this vector/move-choice adaptation.
4. Implement an incremental sampler and buffered progress writer. M831 spent 298.708 seconds; its runner reopens the progress file per replicate and replays the full seed, but the contribution of each cost was not isolated. Avoid those avoidable operations where possible and keep M832 within its 300-second cap.
5. Freeze code/preregistration hashes, run the small-bag exact probability and allocator invariants, then execute the one synthetic seed. A pass authorizes only a separately preregistered fresh-root diagnostic.

## M831 reproduction and artifacts

Runner: `experiments/m831_blank_stratified_sampling.py` (write-once; do not rerun). Final source freeze: `M-831_source_freeze_v02.json`; freeze v01 records the pre-import-fix attempt. `M-831_manifest.json` covers both freezes, amendments, source, progress, results, telemetry, slate, and disposition. The result payload reports all three families and registered gate decisions. No Git commit was made.
