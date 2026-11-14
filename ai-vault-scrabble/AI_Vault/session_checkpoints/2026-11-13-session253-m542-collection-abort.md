# Session 253 - M542 collection abort

M541: five exact parity/inference calls passed but only 1/5 met the <=3.5s feasibility wall; true-leave LiftBits positive 2/5.

M542 reserved 20269698-20269702. Precollection freeze generation failed because it referenced nonexistent `mitsake/scripts/m518_seeded_macondo_helper.py`; the shell mistakenly continued to launch the collector. The helper exited with Windows status 3221225794 during the first game after 7 partial turn records. No terminal game or panel aggregate exists. The helper binary hash is identical to the successful M530 frozen binary, but M542 itself had no valid pre-run freeze. Partial JSONL/log are preserved. The entire seed block is retired without replacement per preregistration; next seed 20269703.

Exact next step: diagnose helper exit with a non-seed fixture, repair/freeze orchestration with strict fail-fast sequencing, and only then preregister/reserve a new cohort. Never reuse M542 seeds or treat this as algorithm evidence. No production/default/champion changes.
