# M-1003 closeout — depth-2 `equity_select`

**Verdict: NO ADVANCE / GATES FAILED.** The opt-in `equity_select` own-response correction was scoped-reverted. This local proxy does not establish Macondo strength.

## Evidence

- Preregistration: `M-1003_depth2_equity_select_local_screen_preregistration.md`
- Profile: `M-1003_profile.json` / `M-1003_profile.md`
- Fixtures: 12 fresh midbag positions, `100310007`–`100310117`; one-worker, 12×64 depth-2 court; matched 6 s per-decision cap.
- Correctness: focused M-1003 and M-220 pytest nodes passed; the profile-dependent node was skipped because the profile had not yet been written. Runner `--validate-only` passed.
- Replayability and legality: repeated actions were stable; all root moves were legal. Each arm completed 768 root simulations per position.
- Action change: **1/12** (gate ≥3).
- Mean static-equity regret reduction: **0.00** points (gate ≥0.25).
- Paired root wall geomean: **0.9894**; worst position **1.1273**.
- Root CPU geomean: **0.9860**.
- Full depth-2 trial parity: **failed**; only 3/12 positions had equal full-trial counts (e.g. 680 vs 696, 450 vs 421). The matched time cap did not produce matched completed work, so this screen cannot support an effect claim.

The preregistered action and regret gates failed, and unequal completed-trial counts weaken the proxy comparison. No strength inference, champion change, or commit follows. The source hunk was reverted; rebuild the local native extension from the reverted source before further engine use.

## Next

Select a distinct source-backed mechanism and a proxy that controls completed search work, or first diagnose why `equity_select` changes trial completion under the fixed cap. Do not retune this cohort or treat its small latency ratios as a strength result.
