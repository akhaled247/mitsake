# M1390 closeout — Macondo choice likelihood hurt retained-rack inference

## Result

Closed with no advance. On 20 M1372 clusters and 131 ordinary Macondo plays, LEVEL5's mean 27-tile marginal Brier score was **0.3552**, worse than the physical conditional prior (**0.3180**) and normalized T=3 softmax (**0.3355**). Cluster-equal LEVEL5 Brier improvement (baseline minus LEVEL5) was **−0.03518** versus uniform (95% cluster bootstrap CI **[−0.04751, −0.02318]**) and **−0.01781** versus T=3 (**[−0.02926, −0.00714]**). Thus both comparisons credibly favor the simpler likelihood-free prior.

LEVEL5 median importance ESS was **13.72**, below the registered 16 floor; T=3 ESS was 12.41. Actual rack multiset probability was zero for all arms at 128 proposals, so that sparse-support metric was uninformative. Mean absolute tile-count error was 0.3142 / 0.3076 / 0.3078 for uniform / T=3 / LEVEL5; this secondary metric does not reverse the registered Brier result.

Full inference p95 was **0.922 s** for T=3 and **3.266 s** for LEVEL5 (3.54×). The registered 2× clock limit also failed. Across all 131 actions, full inference wall totaled 69.18 s / 202.64 s. This includes the same physical proposal and refill work for both estimates.

## Integrity and interpretation

Outcome-blind, one hash-selected transcript per cluster; M1386 smoke and 48 validation clusters excluded. Exact replay checks passed for **20 games, 246 SearchAgent public snapshots, and 496 uniquely resolved moves**. The cohort source hash is `c181dbfd736458bf6eb6cf67ebbd384f90fc161390d9f15104685cb9e1de101c`; frozen cohort hash is in `M1390_posterior_screen_results.json`. No outcome, external match, or hidden rack was serialized or passed to an engine decision. Cluster bootstrap seed: `1390001`.

This rejects the current fixed LEVEL5 and T=3 action-likelihood reweighting for this retained-rack posterior use. It does not show that Macondo's action model is generally inaccurate: M1386's heldout action-choice log-loss gain remains intact. It shows that the action likelihood did not transfer into better rack-marginal calibration under this physical proposal and transition model. No production behavior or champion default changed.

## Next route

Proceed to the distinct M1391 direction from idea batch 08: quantify how often static/mixed bagless suffixes produce wrong terminal labels before fitting any new model. Preserve unresolved proofs as unknown and use fresh self-play seeds. Do not revisit posterior weights or tune the M1390 cohort.

## Workflow note

The cleared OpenCode manager brief returned no response because the free usage quota was exhausted, including its fallback model. Luna completed the work locally. The requested legacy worktree paths were absent; none were removed.
