# M-370: repeated-look Macondo stopping-rule audit - results

## Disposition

The preregistered audit concern was **not supported** under the independent Bernoulli model. At every tested arm count and mean profile, the repeated UCB/LCB rule's false-prune Wilson 95% upper endpoint was below the registered 5% delta (maximum 0.665%). This does not validate the confidence claim for Macondo's actual simulator, whose arm outcomes may be correlated and include additional rules not represented here.

The 2025 BestBot article describes a Welch t-test cutoff, while the pinned Macondo master implementation uses UCB/LCB pruning with an active-arm Bonferroni factor. This is a version/description difference; the source commit, not the older summary, is the reproducible implementation reference.

## Results

Repeated-look false pruning among equal-mean optimal arms:

- K=8: 22/5000 = 0.4400%; Wilson 95% CI [0.2908%, 0.6653%].
- K=12: 14/5000 = 0.2800%; Wilson 95% CI [0.1669%, 0.4695%].
- K=50: 20/5000 = 0.4000%; Wilson 95% CI [0.2591%, 0.6171%].

For the unique-best profiles (best mean 0.53 or 0.51 versus 0.50), the repeated-look method falsely pruned the unique best zero times in all tested arm counts. With a one-point gap (0.51 vs 0.50), optimal-finalist rates were 54.00% (K=8), 45.98% (K=12), and 24.08% (K=50); the single-final and alpha-spending controls had identical rates in this simulation. At a three-point gap, finalist rates were 98.90%, 98.96%, and 96.72% respectively. Under these assumptions, the confidence rule rarely prunes and does not improve the simple-regret selection rate over the controls; high K plus small gaps remain difficult.

All 27 method/profile/K cells used 5,000 replicates, fixed seed `3700001`, 40 checkpoints, and a five-ply/5,125-iteration cap. The alpha-spending comparator used `delta_j=delta/[j(j+1)]` and is only an audit control.

## Limits and follow-up

This simulation reproduces only the visible formula with independent Bernoulli arms and equal 128-sample increments. It omits common random numbers, shared opponent-rack draws, unequal sample counts, unignorable/similar-play rules, and any surrounding Macondo control flow. It therefore cannot establish the actual false-prune rate of Macondo or whether the source's stated confidence guarantee holds in all settings. The lower finalist rate for a 1-point gap indicates a compute/identification limit, not a false-positive failure.

Do not implement the copied rule. Keep a fresh Scrabble stopping-rule experiment parked until a stronger method accounts for correlated rollout streams and demonstrates calibrated familywise error on a held-out synthetic audit first. This result does not change EX-260/272 dispositions, M-369, the champion, or any production defaults.

## Reproduction and provenance

- Preregistration: [M-370 preregistration](M-370_macondo_stopping_rule_audit_preregistration.md)
- Pinned implementation inspected: https://github.com/domino14/macondo/blob/f262fef01f93d89715c506e082bde5278f3ed306/montecarlo/stopping_condition.go
- Script: `mitsake/scripts/m370_macondo_stopping_rule_audit.py`
- Raw output SHA-256: `21ac230c49f02f75108eed3ce04ccab69e03e6f76a240456f32481ab51345e09`
- Script SHA-256: `f1d76885d64cc738c63bc0bcfebe55c808dba448220186405ca630ba27d5e74b`
- Run: `..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m370_macondo_stopping_rule_audit.py`
