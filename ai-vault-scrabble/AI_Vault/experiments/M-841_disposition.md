# M841 disposition: direct-child watchdog validated

M841's parent-owned supervisor passed both preregistered controls. The fast child returned exit code 0 with exact stdout/stderr and lifecycle logs. The blocked child flushed its start marker, was terminated at the amended 1s deadline, was reaped, and produced a terminal timeout event in 1.010s total. Focused tests passed 2/2; frozen source hashes were verified. No child remained live after the calls.

This closes the infrastructure question for a **direct child process** on this Windows host. The initial 150ms focused test did not capture the start marker; before freeze or formal controls, amendment 01 raised the child allowance to 1s while preserving the <=2s total wall bound. The frozen preregistration and amendment preserve that history.

Limit: this helper does not establish process-tree containment. Any future fixture worker must not spawn untracked descendants or must add a separate process-tree mechanism. M841 itself used no Scrabble state, NWL23 file, game/official seed, Macondo, or external code.

M839 remains closed and unadjudicated because its complete seed frame 8391001-8391010 is retired. A watchdog pass does not reopen those seeds. The next candidate slate selects a **fresh, preregistered local feasibility attempt for M838's second-decision ISMCTS seam**, supervised by the verified parent watchdog and using an entirely new source frame. This is feasibility only; no strength claim, champion/default change, or promotion.

Reproduction: from `mitsake/`, `.venv/Scripts/python.exe -m pytest tests/test_m841_process_watchdog.py -q` (2 passed), then `.venv/Scripts/python.exe scripts/m841_process_watchdog.py --preflight` (all eight registered controls pass). Artifacts and hashes: `M-841_manifest.json`.
