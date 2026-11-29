# M764 disposition: block-aggregated late-state timing

## Result

Twenty-three of 24 preregistered ply-20 states were captured; one trajectory ended before the target and was not replaced. All 23 captured states passed every work/root/worker check in both reversed-order blocks. Each arm completed 368 decision calls (23 states x 2 blocks x 8 decisions).

Across pooled blocks, paired/uniform wall time was **1.102** (31.56 vs 28.64 seconds) and process CPU was **1.117** (139.66 vs 125.05 CPU seconds). Across state-level geometric means, ratios were **1.062 wall** and **1.049 CPU**; medians were 1.049 and 1.024. Paired was slower in 16/23 states by wall and 13/23 by CPU. Both arm-order strata had ratios above 1: wall 1.045 and 1.080; CPU 1.062 and 1.035. Aggregated blocks resolve the single-call CPU clock quantization observed in M763 and show an average late-state paired cost.

The preregistered consistency gate required both ratios above 1 and at least 60% of states to favor uniform. Wall met that share (69.6%); CPU did not (56.5%). Therefore the strict support criterion was **not fully met**. The repeated block measurements provide suggestive evidence of a late-position average cost, with material state variation. They do not establish why M760's whole-game time rose or show a competitive strength effect.

## Research consequence

The cost signal is now large enough to justify a per-root workload diagnosis before another allocator variant. A follow-up should record high-resolution evaluator time by root and relate per-root cost to the paired visit allocation. If a few retained roots account for the excess, test a cost-aware schedule that preserves decision quality under a fixed elapsed-time budget. Keep production settings unchanged.

## Integrity and reproduction

For all 23 states, both eight-decision blocks used the same ordered 12 roots across arms and repetitions, exactly 96 full evaluations per decision, no cap/fallback, the registered visit schedules, and 16 worker counters summing to 96. Raw calls, block timings, seed availability, and hashes are in `M-764_measurements.json` and `M-764_source_freeze.json`.

Run: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m764_late_block_timing.py --out ai-vault-scrabble/AI_Vault/experiments/M-764_measurements.json`.
