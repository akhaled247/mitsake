# M778 disposition: parallel empirical W/D/L utility is feasible

**Status:** implementation feasibility passed on the narrowly registered configuration. No game-strength claim and no production-default change.

## Finding

The M777 rejection reflected a real data-path gap, not a mathematical incompatibility: the fixed legacy parallel worker path computed completed raw rollout returns and aggregated means, but did not retain per-candidate returns for empirical W/D/L ranking. M778 adds a restricted opt-in path that records only complete raw returns and sends them through the existing empirical W/D/L rate and spread tie-break. It remains unavailable with non-legacy parallel root policies, alternative allocators, board-bingo stratification in parallel mode, or rack-point control variates. Capped/incomplete trials are not recorded, matching serial semantics.

## Verification

- Focused Rust helper test passed: completed returns are recorded identically through the shared serial/parallel recorder; incomplete returns are excluded; win/draw/loss and spread tie-break behavior match the existing selector.
- Native release wheel built into a temporary install target, leaving the repository venv's frozen M777 binary unchanged.
- Focused Python/Rust integration test passed: a fixed playable state completed parallel 12-candidate, 8-trial empirical-W/D/L search and produced a legal play; incompatible CV, root policy, and board-bingo configurations were rejected.
- Related parallel worker-count and rack-CV regression checks also passed. Overall: 4 passed, 72 deselected.
- A full Rust unit run was started but interrupted after an unrelated softmax full-support test exceeded 60 seconds. The focused Rust test passed; the full suite is not claimed as passed.

The release wheel under the session temp directory is a local verification artifact only; no Macondo match, official seed, or strength result was produced. Existing production default remains `spread`.

## Next experiment

M779 may now preregister a fresh empirical-W/D/L versus spread panel using the same M752 parallel package. It must use a new official seed block beginning at 20297364, a fresh source freeze that includes the newly built native binary actually loaded by the runner, and the existing strength/time gates. M777 seeds remain retired. A M779 pass is only development evidence and requires independent confirmation.
