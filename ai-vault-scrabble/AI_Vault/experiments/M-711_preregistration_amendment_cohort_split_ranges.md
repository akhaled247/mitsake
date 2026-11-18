# M711 preregistration amendment: cohort split range correction

**Date:** 2026-11-17. No selection rule, hypothesis, metric, threshold, or outcome access changes.

The one-root/game-corrected collector completed all 40 fresh games on 7110301-7110340 and wrote a public-only cohort with SHA-256 `fd9a59bc7110be0ed69fc3792b3a832490ab4812d2ba6270971a7b117577bb00`. The first selection-freeze attempt stopped before writing a cohort freeze because its split constants still referenced the retired 7110201-7110240 frame, yielding zero eligible development rows. No policy values, labels, or outcomes were opened.

Correct the selector to the preregistered v2 split: development 7110301-7110320, heldout 7110321-7110340. Preserve the existing v1 and v2 source freezes and add versioned source/analysis freeze v3, verifying it before selection or policy evaluation. The already collected public cohort is unchanged; do not rerun collection or replace seeds.
