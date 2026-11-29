# M857 results: score-conditioned tail utility

**Tier-1 mechanism gates passed; no Scrabble strength inference.** The isolated score-conditioned CVaR prototype matched the independent threshold-form oracle and selected the preregistered actions on all finite fixtures. Twenty focused tests passed; the child finished in 1.475 seconds under the 30-second parent cap. All frozen implementation, test, and preregistration hashes still matched after execution.

- Lead fixture: expected spread chose volatile (20 vs 19.5); lower-quartile CVaR chose safe (18 vs -10).
- Trailing fixture: upper-quartile CVaR chose comeback (120 vs -38); expected spread also chose comeback (5 vs -38.5).
- Adding seven points to every outcome preserved action ranking and added seven to utility.
- Fractional tail mass at tau=.30 yielded lower CVaR -6 and upper CVaR 8, using 1.5 outcome-mass units.
- Duplicate/tied case had equal means and lower CVaR 0 for both actions; stable input order selected A.

This confirms the finite utility implementation only. The lead/trail fixtures were constructed, not sampled from Scrabble. The test does not establish that the policy improves game outcomes, that score margin alone determines risk preference, or that sampled rollout tails can be estimated reliably. No game data, seeds, Macondo, NWL23 corpus, production integration, default change, or champion promotion occurred.

Reproduction: see `M-857_source_freeze.json`; command and raw output are frozen there and in `M-857_children/tier1_stdout.txt`. Source hashes: `M-857_source_freeze.json`. Full preregistration: `M-857_score_conditioned_tail_utility_preregistration.md`.

**Next:** preregister a fresh local mechanism-transfer diagnostic before generating positions or scenarios. It must use paired equal-compute continuation worlds, a fixed tau, independent held-out worlds, and report both expected-spread and win/loss outcomes. M794 remains the latest valid competitive screen; no strength or promotion result was produced here.
## Selection correction

Post-run source and registry audit found the same score-state-conditioned lower/upper tail mechanism already implemented in native margin_cvar25 and previously studied by M630/M631. The test pass above is accurate as an isolated finite-CVaR arithmetic check, but it is **redundant mechanism validation**, not a novel algorithm or Scrabble transfer authorization. Do not integrate, tune, or proceed to an M858 transfer for this candidate. See M-857_selection_correction01.md for prior-work details and the corrected next action.
