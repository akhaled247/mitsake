# M646 paired shortlist diagnostic results

**Integrity passed; primary mechanism gate failed and the registered interpretation is inconclusive.** No playing-strength claim or engine promotion follows.

The public-state cohort passed with 64 eligible states from 64 distinct games. All candidate, protected-core, legal-action, shared-world, and deterministic cancellation checks passed. The 64 treatment/control unions contained 6,392 distinct action/world reply evaluations (average union 12.48 actions), completed in 292.21 seconds. This is a 98.76% reduction from the 516,016 full-action evaluations implied by M643 while preserving its paired regret-difference endpoint exactly.

Observed treatment-minus-control regret difference was **0.0 points in all 64 states**. The game-cluster 95% bootstrap interval was **[0.0, 0.0]**. The preregistered >=1-point improvement and upper-bound-below-zero gates failed; the comparative harm guardrails passed. Under the preregistered rule, the interval includes zero, so classify the candidate mechanism as **inconclusive with no observed paired value change in this cohort**, not as a verified improvement. Do not retune the Pareto descriptors/core width on these states. The full-action optimum and absolute regrets were not evaluated or reported.

M646 tests only one-reply utility conditional on eight sampled opponent racks. It is not a full-game or competitive-strength result. No Macondo seeds, production defaults, champion settings, rung status, or EX-182 evidence changed. The root-candidate family streak is now 2; the next substantive experiment must use another family.

## Reproduction

From `mitsake`, run the frozen stages in order:

```powershell
.\.venv\Scripts\python.exe scripts\m646_paired_shortlist_regret.py collect
.\.venv\Scripts\python.exe scripts\m646_paired_shortlist_regret.py freeze
.\.venv\Scripts\python.exe scripts\m646_paired_shortlist_regret.py oracle
.\.venv\Scripts\python.exe scripts\m646_paired_shortlist_regret.py analyze
```

Do not rerun or tune on M646 seeds. The cohort, freeze, outcomes, and analysis are adjacent. SHA-256: cohort `a9a209f806c7accfcec3ef29ad83fd8a27a88425649ae6bee0b5777e0138b6bf`; freeze `decea31ce4cb0e9f939c87e04a48908c74b7ff845ea3f66ee70a40145daf29fb`; outcomes `40f76b2bdb44a7d1d3dd7711b97d5c64a90a1dc9895c2c44e2b0da91b92204a6`; analysis `865cd7f425c85801de99deec1139ee432eec7ee72583a4f07d3c516eaf4de1b4`.
