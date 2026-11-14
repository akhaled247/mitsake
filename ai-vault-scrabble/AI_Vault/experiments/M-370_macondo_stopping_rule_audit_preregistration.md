# M-370: repeated-look Macondo stopping-rule audit - preregistration

## Claim under audit

Pinned Macondo `AutoStopper` at commit `f262fef01f93d89715c506e082bde5278f3ed306` checks every 128 iterations; for K active moves it prunes move i when `mean_i + c*SE_i < mean_leader - c*SE_leader`, with `c = sqrt(2 ln(K/delta))`, `delta=0.05` for Stop95, and at least 128 samples per move. The implementation checks repeatedly until the `2000 + 625*maxPlies` iteration cap. Its comment describes time-uniform confidence, while the visible multiplier has no explicit time-spending term. Audit the repeated-look false-prune rate under a simplified model before considering any transfer.

**H1:** Applying the fixed per-look UCB/LCB multiplier at every 128-sample checkpoint does not keep the probability of pruning any truly optimal arm below the registered 5% delta across the entire bounded run.

This is a source-statistics audit, not a claim about Macondo match strength or an assertion that the actual implementation is invalid. The model below omits Macondo's unignorable/similar-play rules and any dependence between moves.

## Frozen simulation

- Independently reproduce the bound rule; do not copy or execute Macondo source.
- Bernoulli rollout outcomes, i.i.d. across samples and independent across arms; each arm receives 128 additional samples per look while active.
- 5-ply horizon, maximum iterations `2000 + 625*5 = 5125`; checkpoints at n=128,256,...,5120 (40 looks).
- Active-arm counts K in `{8,12,50}`; delta `0.05`; mean profiles: all arms equal at 0.50; unique best at 0.53 versus 0.50; unique best at 0.51 versus 0.50. True-optimal arms are all arms in the equal case, index zero otherwise.
- At each look, recompute leader, active K and source multiplier, then prune all arms whose UCB is strictly below leader LCB. Count a false prune if any truly optimal arm is removed at any look. Ignore near-boundary equity tie-break and unignorable arms.
- Compare repeated checks with (a) only one check at n=5120 and (b) a preregistered alpha-spending variant `delta_j = delta/[j(j+1)]`, using the same empirical standard errors and c formula at look j. The alpha-spending arm is an audit control, not an assumed production algorithm.
- Use 5,000 independent game instances per K/mean-profile, seed `3700001`. Report binomial estimate and Wilson 95% CI for false-prune rate, finalist-retention, and look of first false prune.
- Reject H1 if, across every tested condition, the repeated-look method's 95% CI upper endpoint is at or below 5%. Support the audit concern if any condition's 95% CI lower endpoint exceeds 5%. Otherwise classify as inconclusive. No source-code transfer or Scrabble strength test follows automatically.

## Limits and next step

This tests the visible formula under an idealized independent Bernoulli model. It does not validate the source authors' full confidence claim, whose exact assumptions may include details outside this model. Scrabble rollout arms share board, rack-draw, and opponent-response structure; any future transfer needs a correlated-outcome calibration study. The project has already rejected UCB-V and WU-UCT allocators (EX-260/272); a stopping rule would be a different mechanism, but remains parked pending this audit.

Implementation: `mitsake/scripts/m370_macondo_stopping_rule_audit.py`. Wall cap: ten minutes. No benchmark-game seeds are consumed.
