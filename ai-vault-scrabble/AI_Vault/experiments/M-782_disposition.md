# M782 disposition: higher uniform budget did not qualify

**Status:** completed as preregistered development screen; no candidate selected; no confirmation or promotion.

## Frozen execution and integrity

M782 compared the frozen M752 profile at 8 versus 16 uniform depth-2 trials per candidate against pinned Macondo v0.13.9 SIMMING_BOT. Preregistration, reservation, scripts, source freeze, and seedless preflight were completed before invocation. The 196-entry source freeze passed in the collector. All eight fresh paired clusters, seeds 20297428-20297435, passed arm telemetry, legal-panel, rack/bag pairing, helper CPU coverage, and Mitsake CPU coverage. There were 32 games, zero invalid clusters, zero depth-2 cap hits, and zero depth-1 fallbacks. The single registered aggregate was produced after collection completed; do not rerun `m782_aggregate.py` or change its output.

## Registered outcomes

The 16-trial arm's paired mean spread gain over 8 trials was **+5.8125 points/game**, with cluster t95 interval **[-51.5870, +63.2120]**. This is inconclusive and below the +8 advancement point threshold. Absolute mean spread for 16 trials was **-19.9375** (t95 **[-68.3708, +28.4958]**), W/D/L **4-0-12**; it failed the +10 absolute-strength gate. The 8-trial arm was also below the absolute gate: mean **-25.75** (t95 **[-62.2406, +10.7406]**), W/D/L **7-0-9**. No budget cleared the frozen development selection rule; `selected_budget` is null.

Both arms retained a strong decision-wall advantage against this opponent: geometric Mitsake/Macondo ratios were **0.02660** for 8 and **0.04293** for 16, with one-sided 95% log-ratio upper bounds below zero. This is not compute matching: mean Mitsake process CPU was 53.56 versus 80.73 seconds per cluster, while Macondo helper CPU was 5089.16 versus 4407.18 seconds per cluster. Equal worker counts did not equalize computation. Mean per-cluster game wall was 435.86 seconds at 8 and 370.93 at 16, which includes highly variable opponent time and is not a Mitsake-only cost measure.

The observed +5.81 paired mean is compatible with both harm and substantial benefit; it neither validates nor falsifies the general idea that more simulations help. It rejects advancement of this 16-trial package under the frozen gates. The 8-to-16 budget change alone did not address the large absolute-strength deficit, and the 16-trial arm spent more Mitsake CPU while worsening the relative decision-wall ratio. Do not extend this uniform budget curve to 32 unchanged; M781's 32-trial arm exceeded its watchdog.

## Decision and next research action

Return to the source-to-Mitsake gap matrix. The M782 package samples opponent racks uniformly, while the pinned Macondo source contains a RangeFinder-based rack posterior; Mitsake's belief code has several opt-in posterior models, but the tested M752 package does not use them. M782's comparator was `SIMMING_BOT`, not `SIMMING_INFER_BOT`, so RangeFinder was not active in that benchmark; this is a transfer target, not an explanation of the measured loss. M739's failed cross-fitted action-choice model and M629's infeasible one-tile-leave cohort do not test the same full-rack posterior mechanism and do not rule out rack inference. The next candidate should therefore be a fresh, preregistered diagnostic of a full-rack action-conditioned posterior versus the uniform prior, with full-game cluster separation, posterior calibration, inference cost, and a decision-value bridge. Inspect actual pinned v0.13.9 source and Mitsake model code first; translate behavior with attribution, do not copy GPL source. Predictive improvement alone will not justify production integration or strength claims.

M782 seeds 20297428-20297435 are consumed. Next fresh official seed is 20297436. Champion, production defaults, and promotion rules remain unchanged.

## Artifacts and reproduction

- Preregistration: `M-782_two_budget_development_preregistration.md`
- Reservation: `M-782_seed_reservation.json`
- Freeze: `M-782_source_freeze.json` (196 hashes)
- Seedless preflight stdout/stderr: `M-782_seedless_preflight.stdout.log`, `M-782_seedless_preflight.stderr.log`
- Collection integrity journal and full data: `M-782_collection_progress.jsonl`, `M-782_data/`, `M-782_startup_logs/`
- One-shot aggregate: `M-782_aggregate.json`

From `mitsake/`, the collector command was `& .\.venv\Scripts\python.exe .\scripts\m782_run_all.py --execute`. The authorized single aggregate command was `& .\.venv\Scripts\python.exe .\scripts\m782_aggregate.py` after the collector reported 8/8 valid clusters. Do not rerun it.
