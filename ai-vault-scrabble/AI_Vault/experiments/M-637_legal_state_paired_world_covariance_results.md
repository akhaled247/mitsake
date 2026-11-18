# M637 result: legal-state paired-world covariance cohort infeasible

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (streak 2). **Disposition:** cohort infeasible before return evaluation; M636 transfer hypothesis untested on Scrabble states.

## Frozen attempt

M637 froze a local NWL23 self-play generator over seeds 63710001-63710032, with the M621 four-policy rotation, first eligible high/low bag state per game, at least eight prior turns, a seven-tile root rack, and 4-12 legal plays. A cohort needed at least 12 states across at least eight games and at least five states in each bag phase before any native diagnostic call. State artifacts were public-only. No Macondo or M635 data were inputs.

All 32 registered games completed in 61.08 seconds (end reasons `playout` or `six_zeros`), but the frozen selector retained **zero states**: 0 high, 0 low, 0 games. The cohort is `COHORT_INFEASIBLE`. No root move set was frozen, no cohort freeze was created, and no rack sampling or native return-value call was made. The experiment therefore says nothing about actual Scrabble root covariance or the M636 sampling mechanism.

The most restrictive conjunction is the 4-12 legal-play root requirement during nonempty-bag phases. This is a plausible state-support bottleneck, but the current cohort artifact did not record per-turn rejection reasons, so the precise cause is not identified. Do not loosen the selector and reuse these games; the entire state-generation seed block is retired.

## Integrity and disposition

- Implementation freeze: `M-637_implementation_freeze.json`, SHA-256 `46d2eaa0b52c1c10c9f54fb9b17e892209d586b0d4dba6d32e79b919ec2315e7` (13 source/runtime/input hashes).
- Preserved public-only cohort: `M-637_public_state_cohort.json`, SHA-256 `350244ba3dca0936b07c468f6838340f60dff30804cae6f264f029019ceae850`.
- Feasibility/integrity audit: `M-637_feasibility_integrity_audit.json` (5/5 checks pass).
- No `M-637_cohort_freeze.json`, value stream, collection manifest, or analysis exists; the audit confirms these were not produced.
- Excluded API smoke on seed 63709999 verified two legal roots and bitwise deterministic replay; it is outside the registered state-generation block and is not result evidence.

Retire self-play seeds 63710001-63710032. Diagnostic rack/evaluator seed ranges rooted at 63720001/63740001 and bootstrap seed 63750001 were never used and are retired with this preregistration; do not reassign them. No official Macondo/game seed was consumed; next fresh Macondo seed remains 20270923. No strength, production, default, champion, or EX-182 status changes. Compute-allocation family streak is 2; the next new substantive hypothesis must use a different family.

## Reproduction

From repository root, the frozen collection command was:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m637_legal_world_covariance.py collect
```

Do not rerun or replace the block. A future state-generation design must be separately preregistered with fresh seeds and explicit rejection-reason accounting before any new collection.
