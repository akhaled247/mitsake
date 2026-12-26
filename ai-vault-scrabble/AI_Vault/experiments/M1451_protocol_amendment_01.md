# M1451 protocol amendment 01 — scoped freeze/integrity verification

**Created before outcome analysis; no arm, criterion, seed, or clock changes.**

## Trigger

Fresh-context review found that the M1451 source freeze manifest hashed every
`mitsake/scripts/*.py` file, including unrelated concurrent M1446/M1447
scripts, and did not hash the actual compiled native extension (it hashed the
package `__init__.py`). After freeze, another writer changed
`mitsake/scripts/m1446_interrupted_integrity_audit.py` (manifest
`d5e11279...` -> current `818b3b45...`), so blanket `verify()` fails even
though every M1451-owned or executed input is unchanged. Smoke had already
passed both blind audits; the main block was invoked after the operator's
`verify()` passed at 14:31 UTC. No outcome analysis or summary has been
performed.

## Amendment (integrity scope only)

- Verify every frozen manifest entry except the known unrelated concurrent
  writer script `mitsake/scripts/m1446_interrupted_integrity_audit.py`
  (record its before/after hashes). Any mismatch outside that documented
  exclusion fails the audit.
- Record and verify the actual native module hash:
  `mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp315-win_amd64.pyd`
  SHA-256 `465e3613b92a62a40420bf8445b20e2b4716659b4f180d3513bcf065e4247d45`,
  identical
  to the pinned M1446 freeze before M1451 smoke and unchanged through M1451.
- Verify each arm's recorded `search_nwl23_klv2_loaded == true` and
  `search_nwl23_klv2_sha256 == c9526d6e2e4bd7735e9542dc257a337064ee776048c81773625c4bbfb18cb02a`
  (matching the frozen KLV2 file hash).
- Verify additional recorded champion-default configuration fields omitted by
  the original expected-config dict (including
  `search_exact_endgame_keep_completed_action=false`,
  `search_bagless_horizon_endgame=false`, and the other false extension flags).
- Record the lifecycle ordering deviation: smoke row was marked
  `INVOKED_RETIRED` after both smoke audits rather than before the first smoke
  arm; no seed was reused, smoke is excluded from strength inference, and the
  main block transitioned to `INVOKED_RETIRED` before the control arm via the
  guarded `invoke-main` command after freeze/output checks. `invoke-main` did
  not itself enforce `verify()`/output-absence; operator did both before launch.

This amendment changes no experiment configuration, endpoint, acceptance
criterion, or seed; it corrects verification scope and reporting only. The
scoped verifier is `mitsake/scripts/m1451_integrity_audit.py`, whose output is
`M1451_scoped_integrity_audit.json`.
