# M1259 closeout: common-world adaptive root allocation

## Result

**No advance.** On 12 outcome-blind M1126 development positions, the adaptive common-world treatment changed 59 of 192 paired selections (30.7%). Its mean independent depth-2 reference value was +0.530 points/view relative to independent 6x4 sampling. The registered hierarchical position/choice/world bootstrap 95% interval was [-0.365, +1.624], so the lower-bound gate failed.

All 192 paired choices completed the planned 24 control and 27 treatment root-world evaluations. Selected actions remained inside the six-root legal pool. The treatment/control geometric-mean full-decision wall-time ratio was 0.928; mean time across 384 decisions was 61.2 ms, p95 146.3 ms, and maximum 508.2 ms. There were no decisions above the 2,000 ms limit. The surprisingly lower treatment wall time is observed runtime noise/behavior, not evidence of better efficiency at equal work.

## Interpretation and limits

Pairing four opponent-rack samples across roots and allocating one extra shared sample to the top three did not establish better decisions. The positive point estimate is too uncertain to justify an external strength panel. This was a frozen-position development screen, not a game-strength comparison. It cannot support a strength, champion, or default-change claim. The result does not establish that common random numbers are ineffective in other allocations or search policies.

## Reproducibility

- Preregistration: `M1259_common_world_adaptive_root_screen_preregistration.md`
- Runner: `../../../mitsake/scripts/m1259_common_world_adaptive_root_screen.py`
- Full per-position/replicate evidence and trace SHA-256 values: `M1259_common_world_adaptive_root_screen.json`
- Focused correctness check: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_m1250_selective_common_world.py -q` (4 passed)
- No official seeds or games were used. M1250's reserved official seed block was untouched.
