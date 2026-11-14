# Session 223 ? M-389 candidate-support result (2026-11-09)

M-389 completed its frozen 12-versus-48 paired-sequential comparison on 32/40 M-386 public roots; 8 roots hit the 120-second cap, no retries/replacements, no parity/integrity errors. Both arms used exactly 96 discovery calls/root, then all 48 candidates were scored on 64 separate shared holdout worlds/root. Summed root analysis 1,966.2s.

Primary wide48 minus narrow12 regret: +1.451 points, root-bootstrap 95% CI [?0.618, +3.730], 10k resamples, seed 3890001. Registered improvement gate failed. Mean regrets: narrow 2.919; wide 4.371. The noisy 48-candidate holdout oracle was outside the narrow 12 on 9.4% of roots. No game outcomes/hidden racks were inputs. This does not establish that widening is generally harmful; it indicates no benefit under the tested fixed budget/schedule. M-388 remains an execution-feasibility failure with no estimate.

Next M-390: test protected-incumbent challenger allocation on public states as mechanism development. Identify the best of 12 core moves, preserve it, and spend a bounded scout budget on predeclared challengers outside the shortlist. Do not repeat 48-way sequential halving unchanged. A positive diagnostic requires fresh-position confirmation before any competitive screen. M-380 remains stopped; champion/default/EX-182 unchanged.

Artifacts: `experiments/M-389_candidate_support_results.json/.md`, progress journal, analysis/hash manifest, preregistration/freeze, runner/tests. No seeds.
