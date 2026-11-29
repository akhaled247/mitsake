# M762 preregistration: phase-stratified same-state allocator latency

**Status:** preregistered before implementation and measurement. Mechanism/performance diagnostic only; no Macondo match and no strength claim.

## Question and hypothesis

M760's whole-game paired allocator cost was +4.7% decision wall per active decision and +8.6% Mitsake CPU. M761 then measured identical opening positions and found paired faster (geometric wall ratio 0.934, CPU 0.903), so an across-the-board intrinsic overhead explanation is falsified. M762 tests the narrower alternative that relative cost changes with board/game phase or candidate/search state.

Hypothesis: paired sequential halving is faster on opening positions but becomes slower in later positions where board complexity and move-generation/reply costs change the allocator's task mix or synchronization behavior. Estimate this separately for opening, midgame, and late-game states. If the same direction and similar ratios hold across all phases, phase does not explain M760's whole-game slowdown; report the conflict as unresolved rather than inventing a cause.

## Frozen procedure

Generate 40 deterministic NWL23 self-play trajectories from `Game.new(seed=920000..920039)` using a frozen legal policy: each side selects the legal move with maximum immediate score, breaking ties by stable candidate ID. Capture states at ply 0 (opening), ply 10 (midgame), and ply 20 (late game), if the trajectory remains active. Deep-copy each exact full state; run both allocators on that same board, racks, bag, score, and side-to-move. Alternate arm order by `(seed_index + phase_index) % 2`. The search agents use the same seed within a state pair. Do not replace failed/missing phase states.

Both arms use NWL23, 16 workers, first 12 ranked `equity_score_union` roots, 96 full depth-2 evaluations, depth 2, score/max-score legacy transition, spread, and a 6000 ms cap. Warm runtime using separate non-study states. Require at least 16 valid matched pairs in each phase; otherwise mark that phase infeasible and do not expand the seed block.

Primary per-phase outcomes: paired/uniform geometric mean and median decision wall ratio. Secondary: CPU ratios, paired faster count, action agreement, root/work/cap integrity, active position count, and 40-seed distribution. Report phase-specific descriptive results and between-phase contrasts without confirmatory p-values.

## Validity, falsification, and use

For each pair require identical ordered 12-root support, exactly 96 full evaluations per arm, no fallback or cap, correct visit schedules, all 16 worker counts totaling 96, and legal moves. Preserve invalid/missing states and reasons. If one phase has fewer than 16 valid pairs, its latency result is inconclusive. The hypothesis is supported only if the opening ratio is below 1 and late-game ratio above 1; otherwise revise/reject the phase-cost explanation.

M762 cannot establish competitive strength or whole-game efficiency. Its result may guide a future allocator design/measurement; it does not authorize tuning from Macondo outcomes, promotion, or changing defaults.

## Reproduction

Freeze the source and run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m762_phase_latency.py --out ai-vault-scrabble/AI_Vault/experiments/M-762_measurements.json`. Store all state-generation and arm-level measurements with the source/native/lexicon freeze.
