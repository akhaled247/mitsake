# M743 source freeze and collection record

**Updated:** 2026-11-20. **Status:** collection failed before analysis; see `M-743_disposition.md` and `M-743_collection_failure.json`.

## Preregistration and source freeze

M743 tests whether a train-fitted, three-parameter probit probability surface improves held-out prediction of NWL23 Mitsake-vs-Macondo-simming win outcomes from public score margin and tiles unseen. The primary and guardrail gates remain those in `M-743_calibrated_win_probability_preregistration.md`. This is predictive calibration evidence only; it does not authorize engine integration or a strength claim.

The collector, data extractor, model fitter, and one-shot sealed-test scorer were reviewed and frozen before seed use. Freeze: `M-743_implementation_freeze.json`, SHA-256 `bba7fe48e5b19cc4a6dd1323817cd7689f45fd71cfa51b17ad7536c6479c06fa`. It records 148 Python/Rust/config/test source hashes, five runtime/data binary hashes, Python/NumPy/SciPy versions, and the seed split and reservation hashes. Runtime pins Macondo v0.13.8, the existing CGP helper binary, NWL23 word list and Macondo leave table, and the loaded `scrabble_native` extension. Collection uses the registered Rust EX-182 court and does not alter production search behavior.

Focused verification passed 8/8 tests:

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m743_winprob_calibration.py tests/test_m743_calibration_data.py -q
```

The tests cover the current probit surface and terminal boundary, monotonicity, constrained fit, paired cluster scoring/bootstrap, fixed seed/split extraction, hidden-field rejection, output overwrite protection, and panel-versus-terminal-turn score reconciliation. EX043, collector, and freeze scripts also passed CLI/import preflight. The M743 source freeze was then created and verified by `m743_collect.verify_freeze()`.

## Collection execution

The one-shot collector was launched with:

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe scripts/m743_collect.py
```

It invokes EX043 for 200 games as 100 adjacent seat-swap pairs, base seed 20297080, against pinned `macondo-simming` v0.13.8 + NWL23/KWG/CGP. Rust depth 2, 1,200ms rollout cap, 12 candidates, 8 trials, `equity_score_union`, uniform rack/allocation, max-score reply, legacy transition/utility, spread objective, and exact endgame threshold 6 are held to the EX-182 court. The one-shot wall cap is 28,800 seconds. No rack contents or full public-view snapshots are requested in telemetry.

The one-shot panel failed during game index 54. The pinned CGP helper exited with status `3221225794` (`0xC0000142`); the panel JSON was not written. The retained turn trace has 54 complete games (27 full seed clusters) and one incomplete game. No dataset or model was produced. The collector's normal summary was not written before its parent disappeared; recovery records the helper failure and leaves the collector exit code unknown. Seeds 20297080-20297179 are retired without replacement under the preregistered rule.

## Continuation

1. Do not restart the collector or analyze its partial trace. The one-shot block is retired.
2. Treat the failure as Macondo helper/runtime evidence only; `0xC0000142` identifies DLL initialization failure but not its root cause.
3. Continue with the different-family M744 hypothesis in `M-743_post_disposition_three_family_slate.md`; next fresh Macondo seed is 20297180.

## Post-disposition helper smoke check

One bounded CGP helper call with the valid `SIMMING_BOT` code on the checked-in `sample_opening.json` completed in 4.31 seconds and returned one candidate. This was not a Macondo match, used no panel seed, and persisted no move identity. It shows that the original helper failure did not reproduce on one ordinary invocation; it does not identify the intermittent failure's cause. See `M-743_cgp_helper_smoke.json`.
