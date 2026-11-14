# M517 result: paired-world racing Macondo screen

**Disposition: invalid paired inference; no confirmation.** The treatment exceeded the registered 1,200 ms decision deadline once. Its observed paired mean was negative, so the registered continuation rule also failed.

## Integrity

- All five common seeds (20269633-20269637) completed in both arms: 10/10 terminal games, no truncations or helper failures; combined wall time 462.49s of 7,200s.
- All 41 frozen source/binary/config/seed-ledger hashes and 20 Macondo data hashes matched.
- Control had zero decision-deadline overruns. Treatment had one, at seed 20269637, treatment game 4 turn 8: **1,244.497 ms**. This violates the frozen integrity rule and invalidates paired inference.

## Recorded outcomes (descriptive only)

- Paired treatment-minus-control spread differences: **[+38, -266, -20, -212, +180]**.
- Descriptive paired mean: **-56.0 points**; nominal paired t 95% interval (df=4): **-283.5 to +171.5**; 2 positive / 3 negative / 0 ties.
- Control: mean spread **+113.8**, 5-0-0 W-D-L. Racing treatment: **+57.8**, 3-0-2.
- Full depth-2 trials: **6,241 control vs 1,338 treatment**; median search decision times 933.0ms and 934.0ms. Treatment cap hits: 54. The observed trial count is about 79% lower in treatment, with similar median wall time.

Do not interpret these outcomes as a valid compute-matched strength estimate. No pooling with M513-M516 and no confirmation, promotion, or default change.

## What the diagnostic revealed

M516's racing procedure passed its registered gates against fixed K8: it used 42.97% fewer candidate-world evaluations than K8 while matching the 512-world reply on all 16 states. However, its mean candidate-world work (13.69) exceeded fixed K4's 12, and its projected kernel time (32.67ms) exceeded fixed K4's 23.62ms. Comparing only against K8 overstated its expected compute advantage for full search. M517's lower trial throughput is consistent with the mode remaining expensive; the invalid screen cannot quantify its strength effect.

Close this racing integration as a strength candidate. Keep it opt-in for research only; do not repeat it unchanged. The next research direction should target the actual bottleneck: allocating expensive information-set rollouts across root actions so that the search preserves broad cheap coverage and spends costly response work only on close root decisions. Preregister a fresh public-state mechanism diagnostic before coding/evaluating that candidate.

## Artifacts

- Preregistration/freeze: `M-517_paired-world-racing_macondo_screen_preregistration.md`, `M-517_implementation_freeze.json`.
- Frozen runner/analyzer: `mitsake/scripts/m517_racing_macondo_screen.py`, `mitsake/scripts/m517_analyze.py`.
- Panels/traces/logs, supervisor, paired analysis and integrity audit are retained alongside this report.
