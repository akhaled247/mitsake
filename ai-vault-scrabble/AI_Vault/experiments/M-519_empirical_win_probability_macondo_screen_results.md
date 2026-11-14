# M519 results: empirical win/loss objective screen

**Disposition:** Valid exploratory screen; preregistered positive-mean continuation condition failed. No confirmation, pooling, promotion, or default change.

The paired empirical-win-probability-minus-spread differences on seeds 20269643-20269647 were **[-76, -62, +100, +2, -164]**. Mean was **-40.0 points**, paired t 95% CI (df=4) **[-161.85, +81.85]**, with 2 positive and 3 negative pairs. Control and treatment were each 3-0-2 W-D-L. The interval is wide and does not establish harm or equivalence.

All ten games completed legally. There were no truncations, helper failures, or Mitsake deadline overruns. The post-run SHA-256 audit matched all **41 frozen files** and **20 Macondo data files**. Control/treatment completed 7,135/6,315 full depth-2 trials; median Mitsake decision times were 925.6/929.2 ms. The treatment therefore used fewer completed trials at essentially the same median latency, with no observed strategic advantage.

This screen does not support the claim that replacing the normal-CDF estimate with eight-trial empirical terminal W/L improves general play. Because this is only five pairs, the wide interval leaves substantial uncertainty. Do not tune or repeat the unchanged objective on these or pooled seeds. Keep the option experimental and defaults/champion/EX-182 unchanged.

## Reproduction and artifacts

- Frozen run: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m519_empirical_win_probability_macondo_screen.py`
- Reanalysis: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m519_analyze.py`
- Integrity audit: `M-519_integrity_audit.json`; result: `M-519_paired_analysis.json`
- Raw panels/traces and supervisor: `M-519_control.*`, `M-519_treatment.*`, `M-519_supervisor.json`
- Preregistration and implementation freeze: adjacent `M-519_*` files.

**Next:** pursue an exact, small information-set counterexample for the depth-2 reply model, keeping separate the opponent's private rack (which the opponent may condition on) and the root's hypothetical refill (which the opponent may not observe). First inspect the frozen M507/M511 semantics and construct an exhaustive toy-oracle fixture. Do not start another Macondo strength panel until the mechanism and parity gates pass and a fresh preregistration is recorded.
