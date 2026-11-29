# M871 v02 disposition: seed-binding protocol failure

**Status: INVALID_PROTOCOL_SEED_BINDING. No algorithm outcome.** Preserve the run artifacts in quarantine and do not use them for hypothesis selection, coverage comparisons, tuning, strength claims, or promotion.

The pretest-corrected suite passed 7/7 in 6.55s. All 21 v02 frozen source hashes were verified from repository root before launch. The fresh reservation and amendment specified bootstrap 8712001-8712064, offspring/control 8712065-8712096, and held-out 8712097-8712160. However, the frozen runner constants remained hardcoded to v01's retired 8711001-8711064, 8711065-8711096, and 8711097-8711160. The runner therefore reused the already retired M871-v01 labels. This is a seed-binding implementation/protocol failure, not a valid experiment result.

A provenance-only audit found 256 complete event rows with the expected stage counts (64 bootstrap, 32 offspring, 32 offspring-control, 64 held-out, 64 held-out-control), but the observed seed ranges were the retired v01 ranges. No statistical or descriptor outcome is reported here. The raw event and result files remain at `children/M-871/`; mark them quarantined and do not inspect or analyze their candidate-performance fields. Their SHA-256 digests are in `M-871_seed_retirement_v02.json`.

Retire all labels 8711001-8711160 (already retired under v01; this run is an unauthorized reuse) and the unused registered v02 block 8712001-8712160. Do not rerun M871, repair this runner under the M871 labels, or use the archived rows. A future seed-binding mechanism must bind the executable schedule to the reservation and fail before `Game.new` if any stage seed differs; this is infrastructure follow-up, not an M871 hypothesis result.

M871 does not satisfy its research hypothesis and provides no valid evidence for or against Greedy-seeded QD. The Root-family discovery streak remains at the two substantive Root experiments M869/M871; route M872 to another primary family under the three-family slate rule. Champion `champion-guarded-legacy-depth1`, production defaults, and strength baseline remain unchanged.


## Post-run artifact note

The v02 preregistration's pre-run frozen digest matched before tests/runner. After the stop, an administrative note was appended to the preregistration by mistake and removed. The restored text retains the amendment and registered criteria, but its current byte-level digest no longer matches the frozen v02 digest because the original line-ending/whitespace byte sequence could not be recovered. This post-run documentation handling does not change the seed-binding failure or make any output admissible. Preserve the v02 freeze as evidence of the actual pre-run content and do not use the current preregistration file as a replacement freeze.


## Output exposure and quarantine

The runner printed `source_result.json` on exit. Its result payload and coverage-gate status were visible before the seed-range audit found that it had reused retired labels. No statistics from that payload are used in this disposition, later hypothesis selection, or any candidate tuning; the result is contaminated by both invalid seed provenance and prior exposure. The result file remains preserved only for forensic provenance. Do not inspect it further or cite its candidate metrics.
