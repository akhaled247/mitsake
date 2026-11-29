# M860 results: targeted OOS on the nonlocality witness

**Disposition:** No Tier-1 pass. The frozen runner returned `FAIL` because the preregistered minimum paired improvement at 4,096 trajectories was not met. A post-run source audit also found that two preregistered integrity checks were not independently implemented (independent terminal-mixture enumeration and a separate full-tree CFR reference). Treat the efficacy measurements as exploratory diagnostic evidence only; do not claim the complete preregistered mechanism validation.

## Execution and integrity

- Frozen source hashes matched before execution. Python 3.13.14; focused tests: **4 passed**. One combined execution took **13.960 s**, under the 30 s cap. Runner exit code was 2 because a gate failed; no retry was made.
- Full captured runner output is in `children/M-860/tier1_runner.json` (PowerShell UTF-16 redirection); canonical UTF-8 copy is `M-860_results.json`. Test stdout, stderr, runner stderr, execution metadata, and empty error stream are preserved under `children/M-860/`.
- The exact-value and counterfactual-regret tests passed, and the runner computes exploitability from an independent exact payoff formula. However, test `test_target_mixture_has_positive_normalized_mass_on_every_terminal` compares the mixture against `full` and `target` probabilities emitted by the treatment helper itself; it does not independently enumerate those proposal probabilities. Nor is there an independent full-tree CFR implementation as the preregistration requested. Thus those integrity clauses remain unverified. Do not repair the frozen source and rerun on the same streams.

## Frozen gates and observations

The analytic oracle returned `p0(L)=1/2`, `p1(l)=1/6`, and value `5/6`; the local-only policy had exploitability `1/3`. At 16,384 trajectories OOS reached exploitability `<=.05` in **16/16** streams (mean **0.0235**, median **0.0225**, max **0.0492**); median target-policy error was **0.00908**. These registered numerical gates passed.

At 4,096 trajectories, mean exploitability was **0.04376** for OOS and **0.05997** for untargeted outcome-sampling MCCFR. The paired mean reduction was **0.01621**, with frozen one-sided 95% bootstrap lower bound **0.00378** (20,000 resamples; seed 86008600). The lower-bound gate passed, but the required reduction `>=0.05` failed. At 16,384 the control mean was **0.02744** (median 0.03129), so OOS was not uniformly better at higher budget. Maximum reported importance weight was **9.8522**; targeted share ranged **0.4942-0.5100**.

The outcome is consistent with targeted sampling improving finite-budget convergence on this particular toy, but the minimum practical-effect threshold failed and the preregistered integrity coverage was incomplete. The registered claim is therefore **not confirmed**. No Scrabble-transfer or competitive-strength evidence exists.

## Failure interpretation and next action

- Not evidence that OOS is ineffective in general: this is one tiny perfect-recall game with one target information set and 16 synthetic streams.
- The numerical effect was positive and bootstrap-supported but below the preregistered practical threshold. Do not lower the threshold or rerun those streams.
- The test implementation fell short of two frozen protocol checks. Archive this as an implementation/verification coverage defect, not as a failure of OOS's mathematical hypothesis.
- Keep the prototype isolated. Do not integrate it or alter the champion/defaults. The next cycle should move to a substantively different family from the slate and ensure independent-oracle/integrity requirements are concretely implemented before freezing.

## Reproduction

From `C:\GitHub\scrabble\mitsake`, using `.venv\Scripts\python.exe`:

```powershell
.venv\Scripts\python.exe -m pytest tests/test_m860_oos.py -q
.venv\Scripts\python.exe scripts/m860_oos.py
```

The source freeze and hashes are at `M-860_oos_source_freeze_v01.md`. These commands reproduce the one-shot program outputs but rerunning the registered streams is not authorized for inference.
