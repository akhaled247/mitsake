# M800 preregistration: shared-PEG-TT environment-corrected recovery

**Status:** registered before source freeze and any M800 search call. Local mechanism diagnostic only; not a strength experiment.

## Reason for a separate run

M799's sustained legal generator successfully froze eight one-bag states. Its first control search reached the depth-2 bridge but raised `AttributeError` while reading `last_depth2_root_movegen_ms`, because the command had selected the global Python installation whose `scrabble_native` extension lacked that accessor. No M799 arm result was persisted. To avoid repeating that possibly executed evaluation, M800 excludes position index 0 (seed 7990001) and uses the remaining seven already-frozen states. This is a technical recovery, not a replacement or extension of M799; no state is selected using move scores or outcomes.

## Hypothesis and paired arms

**H-M800 (Search structure / endgame mechanism):** on the seven unattempted frozen one-bag states, cross-world reuse of exact depth-qualified PEG transposition entries will preserve the selected root action while reducing repeated work and wall time relative to the identical PEG search with sharing disabled.

Control and treatment use the exact M797 helper and settings: Rust depth-2, 12 candidates, 64 trials, `equity_score_union`, 6,000 ms cap, PEG iterative TT on; cross-world sharing off/on. Both arms use the same per-position arm seed, alternate order, and run under `mitsake/.venv/Scripts/python.exe`. Each call's full completion and artifacts are recorded before moving on.

## Frozen diagnostic gates

Run seven pairs (14 search decisions maximum). Mechanism evidence is eligible only if both arms complete all four finalists across all unseen-tile draws in at least six positions, at least four treatment positions show cross-world hits, selected actions match on every complete pair, and median treatment/control PEG-node ratio is at most 0.75 with median decision-wall ratio at most 0.85. Any legality, tile-conservation, accounting, source-integrity, or runtime-environment defect stops the run. A pass only supports a separately registered competitive development screen; it makes no playing-strength claim.

No official match seeds, Macondo, replacements, reruns, score analysis, or production/default changes. M799's frozen source, position file, and failed one-shot run remain immutable. The seven-state source cohort is diagnostic and policy-biased; no result generalizes to ordinary play without independent testing.

## Reproduction

From repository root: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m800_shared_tt_environment_recovery.py --preflight`, then (only after preflight) `mitsake/.venv/Scripts/python.exe mitsake/scripts/m800_shared_tt_environment_recovery.py`.
