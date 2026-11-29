# M761 preregistration: same-position allocator latency diagnostic

**Status:** preregistered before benchmark implementation and measurement. No Macondo seeds are consumed; this is a controlled mechanism diagnostic, not a strength test.

## Question and hypothesis

M760 passed its fixed-root/equal-work audit but the paired allocator had 4.7% higher decision wall per active decision and 8.6% more total Mitsake CPU. Since whole games followed different paths, those aggregates do not isolate allocator cost. M761 repeats both decision procedures on identical NWL23 opening positions, isolating per-decision cost under matched state, root support, and scheduled evaluations.

Hypothesis: `parallel_paired_sequential_halving` is intrinsically slower than `parallel_uniform_fixed12` on the same decision because staged root reallocation adds coordination overhead. Predict paired/uniform wall and CPU ratios greater than 1. The hypothesis is weakened if paired is no slower in this blocked comparison; M760's game-level time difference would then more likely reflect position/trajectory variation. This experiment does not test which chosen move is stronger.

## Frozen procedure

Use 40 deterministic initial NWL23 positions from `Game.new(seed=910000..910039)`. For each position, run both allocators on independently reconstructed but identical game states and racks. Alternate order by position index (uniform first on even indexes, paired first on odd indexes). Use the same search seed for both arms within a pair. No state is excluded based on timing or action; if either arm fails the fixed-work integrity gates, mark that pair invalid and retain its record. Require at least 24 valid pairs for a usable mechanism result; otherwise classify feasibility as inconclusive. Do not add seeds after looking at measurements.

Both agents use 16 workers, the same first 12 ranked `equity_score_union` roots, 96 full depth-2 evaluations (uniform 8/root; paired frozen staged schedule), score/max-score legacy rollout, spread objective, and a 6000 ms per-decision cap. Lexicon is NWL23. Warm native/runtime code with two separate non-study seeds before collecting outcomes.

Primary measurements: per-pair treatment/control decision wall ratio and paired wall difference. Report geometric mean and median ratios, plus all 40 per-seed measurements. Secondary: process CPU ratio/difference, action agreement, active/invalid counts, root IDs, root visits, full/fallback counts, all 16 worker counters, and cap events. Report only descriptive uncertainty; no significance claim or strength inference.

## Integrity and falsification

For every valid pair require identical ordered root IDs (exactly 12), exactly 96 scheduled and completed full evaluations per arm, zero fallback/cap, visits matching each allocator schedule, 16 worker counters summing to 96, and legal returned moves. Search settings and source hashes must match the freeze. If root support or work differs, invalidate that pair. If fewer than 24 valid pairs remain, stop without replacing positions.

If paired wall and CPU both exceed uniform on matched positions, support intrinsic allocator overhead and investigate a lower-barrier allocation design before another whole-game test. If paired does not cost more, treat the M760 time difference as unresolved trajectory/position variation; do not claim an efficiency gain. No production changes, promotion, default changes, or strength claims follow from M761.

## Reproduction

Run after freezing: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m761_allocator_latency.py --out ai-vault-scrabble/AI_Vault/experiments/M-761_measurements.json`. Freeze script, runner dependencies, lexicon/native hashes and host in `M-761_source_freeze.json`; preserve full per-position results.
