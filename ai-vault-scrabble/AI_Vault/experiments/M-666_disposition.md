# M666 disposition: paired strength panel exceeded the frozen wall budget

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (substantive streak 2).  
**Status:** incomplete, seed block retired; no comparative strength inference.

## Execution evidence

The corrected retry1 source/runtime freeze verified and the one-shot runner launched control then treatment. The control arm completed 40/40 seat-swapped games. The treatment arm started, but the registered 7,200-second combined wall cap expired after 14.5 minutes of treatment execution; its panel did not complete. The runner killed the treatment process tree and recorded `INCOMPLETE_SEED_BLOCK_RETIRED`. No M666 outcomes were read or compared. Preserve the full control artifact and partial treatment output as execution evidence only.

The 20-seed-group comparison is invalid without both complete arms. Do not analyze the control panel alone, infer a treatment effect, restart treatment, replace seeds, or pool any partial games. Retire seeds **20296028-20296047** in full. This establishes a practical feasibility failure for the preregistered 40-games-per-arm design under the 7,200-second budget on this host, not evidence for or against threshold eight. The threshold-strength hypothesis remains unadjudicated.

## Artifacts

- Preregistration and three-family selection: `M-666_threshold8_compute_matched_strength_preregistration.md`, `M-665_post_disposition_three_family_slate.md`
- Final active source/runtime freeze: `M-666_implementation_freeze_retry1.json`; earlier freezes preserved and superseded by their correction amendments
- Execution status: `M-666_execution.json`
- Complete control: `bench-external/M-666_control_20296028_40games.json`, `.stdout.log`, `_turns.jsonl`
- Partial treatment: `bench-external/M-666_treatment_20296028_40games.stdout.log`, `_turns.jsonl`; no complete panel JSON
- Analyzer and focused tests: `mitsake/scripts/m666_analyze.py`, `mitsake/tests/test_m666_analyze.py`

SHA256: execution manifest `60F2FF708C27E668FE68BFEC37D6EA1B8080C7F1B28D1EAB1ED0611ACF8A99E0`; control panel `4AE5F952873C0D230662D10EC4949D0B8432740F64A6E902787B637FA2599663`; control stdout `035CE16EB9B6AF9B6E99D44BFA8011931744D3EFE44D116FB71692F61C16C1C8`; control turns `B6B175556930487A1F8F22925CE2BF9F9CA46552F29897263ED517ADF90BC172`; partial treatment stdout `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`; partial treatment turns `2743192141DB2A1901C8AB455DC6AF5CC8787647ACD515D823D7335639CE8E8A`.

No official EX-182, production default, champion, or ladder status changed.
