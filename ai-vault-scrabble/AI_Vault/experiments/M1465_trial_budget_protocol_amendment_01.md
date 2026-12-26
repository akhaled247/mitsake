# M1465 protocol amendment 01 - invalid smoke launch and replacement smoke seed

This amendment is recorded before any valid M1465 smoke audit or main-block
invocation. No outcome or strength analysis was performed.

The initial M1465 smoke arm pair launched with a local launcher typo:
the candidate positional argument intended to override `--search-trials 16`
was written at the wrong argument index, so the candidate smoke panel recorded
`trials=4` and `siu_model="16"` instead of `trials=16` and
`siu_model="macondo-tf"`. Both smoke processes exited 0, but the candidate
configuration was invalid. The control smoke panel metadata was correct. The
invalid smoke files are preserved under
`M1465_invalid_smoke_20304103_*`; no outcomes were read or analyzed.

Per the seed discipline, seed `20304103` is retained as `INVOKED_RETIRED` and
is not reused. A fresh replacement smoke seed `20304104` is registered as
`RESERVED_NOT_INVOKED` for the corrected smoke pair (control `--search-trials 4`,
candidate `--search-trials 16`, both with `--siu-model macondo-tf`). The main
block `20304083-20304102` and all preregistered endpoints, gates, clocks, and
analysis rules are unchanged. The M1465 source freeze is regenerated to pin the
amended `m1465_panel_tools.py` (smoke constant 20304104) and this amendment; the
superseded freeze is preserved as
`M1465_source_freeze_pre_amendment01.json`. No M1465 main seed was invoked.
