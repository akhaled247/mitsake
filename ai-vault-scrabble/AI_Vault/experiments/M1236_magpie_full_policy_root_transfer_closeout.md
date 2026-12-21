# M1236 full-action MAGPIE policy root-transfer screen

**Registered root-transfer gate failed; no engine source/default change.** M1235's fold-excluded full-action model changed the discovery-selected root on **4/12** frozen positions. On the 64 held-out worlds per root, candidate-minus-control one-reply utility under the learned MAGPIE policy was **-0.02604 points/root**, cluster-bootstrap 95% CI **[-0.79557,+0.54297]**. The preregistered strictly-positive mean and lower-bound gate failed. Under max-score replies, the difference was **-0.49219**, CI **[-1.35807,0.00000]**. Early was -0.05208 (CI [-1.59115,+1.06771]); middle was zero on these six roots.

The M1235 conditional choice model predicted MAGPIE's held-out logged move substantially better than score-only, but that prediction gain did not transfer to a better Mitsake root choice under this local utility proxy. M1234's bingo-only policy transfer also failed. Stop this MAGPIE policy-model line here: NLL improvements alone do not justify further root-policy complexity or production integration.

Integrity: all 12 root supports had exact native/Python legal-play parity; all selected models excluded the evaluated root's entire seed cluster; each root has four discovery action means and 64 paired held-out values under both policies. Independent replay reproduced per-world differences, means, hashes and both 20,000-replicate cluster-bootstrap intervals. Runtime was **6,877.821 s** total (**6,857.435 s** position evaluation). The diagnostic is retrospective, uses a one-reply utility, and is not a playing-strength comparison.

Artifacts: M1236 preregistration, runner, progress JSONL, and results JSON; policy input evidence is M1235. M1089 trace and model-input hashes are in the result.
