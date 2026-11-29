# M761 disposition: same-position allocator latency diagnostic

## Result

The frozen diagnostic completed on 40 NWL23 opening positions. Thirty-nine pairs met every work/root integrity gate. Position seed 910036 produced four roots in each arm, so both correctly used symmetric zero-work behavior; it was classified invalid under the preregistered active-work criteria, retained, and not replaced.

On the 39 valid identical-position pairs, paired/uniform wall-time ratios had mean **0.957**, median **0.933**, and geometric mean **0.934**. Paired allocation was faster in 24/39 positions. Process-CPU ratios had mean **0.936**, median **0.899**, and geometric mean **0.903**. Eleven of 39 pairs chose the same move. Paired-first and uniform-first order strata both had geometric wall ratios below 1 (0.917 and 0.953), so the observed opening-position advantage was not explained by a simple uniform-first cache effect.

This falsifies the proposed *opening-position* intrinsic-overhead explanation for M760's time increase. It does not establish general efficiency: the whole-game M760 comparison was slower for paired, and M761 samples only opening states. The conflict suggests decision cost depends on board/game phase, selected moves, or later-position search behavior. M761 has no strength claim.

## Integrity and scope

The 39 valid pairs used identical deterministic game states, identical ordered 12-root lists, 96 full evaluations per allocator, zero fallbacks/cap hits, the frozen visit schedules, and 16 worker counters. Arm order alternated as preregistered. Full measurements and environment hashes are in `M-761_measurements.json`; source freeze and preflight are alongside it. The 40 deterministic position seeds are local microbenchmark inputs and do not consume the Macondo official seed ledger.

## Next experiment

Run M762 as a phase-stratified same-state latency diagnostic. Generate matched reachable positions using a frozen deterministic legal-move policy, then measure both allocators on identical states in opening, midgame, and late pre-endgame strata. Keep identical root/work gates and report each phase separately. This tests whether M761's opening speed advantage reverses later and can explain the M760 whole-game cost. Do not run another strength panel or change production defaults until the phase pattern is understood.

## Reproduction

- Preregistration: `M-761_controlled_allocator_latency_preregistration.md`
- Run: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m761_allocator_latency.py --out ai-vault-scrabble/AI_Vault/experiments/M-761_measurements.json`
- Results: `M-761_measurements.json`, `M-761_source_freeze.json`, `M-761_sampler_preflight.json`
