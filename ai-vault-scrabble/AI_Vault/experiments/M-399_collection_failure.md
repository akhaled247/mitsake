# M-399 collection invalid ? native runtime mismatch

The 40-game collector started on the preregistered seed block `20266980-20267019`, but no game completed and the public trace remained empty. The first game reached Mitsake's first move and failed because the imported global `scrabble_native` extension lacked `last_depth2_root_movegen_ms`, which the current frozen Python bridge calls. The process exited and was reaped.

No M-310 audit, root extraction, evaluator analysis, or algorithm result exists. This is an environment/collection failure, not evidence for or against the M-399 hypothesis. Retire the whole seed block; do not retry or substitute seeds.

The root cause was that the collector used global Python 3.13 and imported a stale site-packages extension while the repository release DLL contained the Rust export. `mitsake/.venv` had not existed. After the failure, the project workflow was followed: create `.venv` with system site packages and run `python -m maturin develop --release`. The venv now imports the extension with the required export, and the four M-399 focused tests pass under it. The next collection must use the venv interpreter and a new seed block.

Artifacts: M-399 preregistration and implementation freeze, failed watchdog progress log, empty/zero-row trace, and `M-399_collection_failure.json`. No retry, M-310 audit, analysis, or strength inference.
