# M-1004 closeout — depth-2 antithetic opponent-rack pairs (12×64)

**Verdict:** **NO ADVANCE / GATES_FAILED.** Scoped revert of M-1004 antithetic **64-trial court eligibility** hunks in `agents.py` and `search.rs`. Runner, tests, and profile artifacts retained.

## Evidence

- Prereg: `M-1004_depth2_antithetic_rack_pairs_local_screen_preregistration.md`
- Profile: `M-1004_profile.json` / `M-1004_profile.md`
- Runner: `mitsake/scripts/m1004_depth2_antithetic_rack_pairs_local_screen.py`

## Correctness

- Focused M-1004 pytest nodes passed pre-execute (profile-integrity node skipped until profile existed); validate-only `integrity_ready: true`.
- All root moves legal; repeatability pass on all 12 positions.
- Fixed completed work: `simulations == 768` every arm; `depth2_trials_fallback_depth1 == 0`; `depth2_cap_hit == false`.

## Effect (held-out spread regret proxy)

- Action change **3/12** (gate ≥3 **pass**).
- Mean held-out spread regret reduction (control − treatment) **−2.35** points (gate ≥0.25 **fail**). Treatment **increased** regret on net; not a quality gain.

## Cost

- Root wall geometric-mean ratio **0.9813** (gate ≤1.35 **pass**); worst position **1.0755** (gate ≤2.0 **pass**).
- Root CPU geometric-mean ratio **0.9786** (informational; not a preregistered gate).

## Limitations

- Held-out evaluation uses 32 shared racks per position and native `diagnostic_depth2_trial_value`; not Macondo strength or whole-game spread.
- Antithetic pairing on 12×64 was evaluated only on this fresh midbag cohort; negative regret does not prove harm in match play.

## Next

Select a **distinct** source-backed mechanism with a completed-trial-budget proxy (not M-1001–M-1004 closed knobs on these fixture families). Do not retune **100410xxx** for antithetic extension.
## Execution and restored runtime

The first runner attempt was stopped after near-zero CPU progress and produced no profile; it is excluded. The preregistered completed-work field was corrected to the runner's `simulations == 768` telemetry before the result-bearing invocation (no gate threshold changed). The complete `--execute --overwrite` run produced the profile at 00:17 local on 2026-12-13.

After scoped source revert, the native extension was rebuilt from current source (SHA-256 `E74D670227C717E532BB0FFC655B5BFF4DE68AF5AC10DBADF56DB99CF912A382`). Focused post-revert M-1004 pytest: **5 passed**. The profile retains the treatment binary hash separately.
