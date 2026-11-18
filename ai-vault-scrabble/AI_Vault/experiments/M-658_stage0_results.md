# M658 Stage 0: data-generation feasibility result

**Date:** 2026-11-15  
**Primary family:** Evaluation/value models selected; this stage is runtime/data-generation infrastructure only and does not advance the substantive-family streak.  
**Status:** PASS on the one amended retry; both attempted seed blocks retired.

## Question and frozen gates

The pilot tested whether pinned Macondo v0.13.8 can produce reproducible NWL23 HASTY_BOT self-play logs quickly and compactly enough to justify a separately preregistered larger evaluator study. It did not test a model or playing-strength hypothesis. The original gates were retained in the pre-run Windows-path amendment: exact 10,000 seed/game/turn coverage, explicit autoplay acknowledgment and zero exit, at least 100 games/second, no more than 10,000 raw bytes/game, and a 3,600-second hard cap. The collector was restricted to IDs and headers.

## Results

The first attempt on seeds 20273228-20283227 failed before game start because Macondo's paired-log path mishandled an absolute Windows output path. No outcomes were read; the entire block was retired. The amended attempt changed the output directory to `.` and ran with cwd set to the pilot output folder. It used fresh seeds 20283228-20293227 and was not repeated.

The corrected attempt passed every frozen gate:

- 10,000 unique games; exact expected seed ID set.
- 229,165 turn rows covering all 10,000 game IDs.
- Macondo acknowledged autoplay, exited 0, and completed in 17.0446756 seconds.
- Throughput: 586.693477 games/second (gate: >=100).
- Combined raw logs: 23,224,268 bytes, or 2,322.4268 bytes/game (gate: <=10,000).
- `outcomes_read=false`; interpretation is `INFRASTRUCTURE_ONLY_NO_GAME_OUTCOME_ANALYSIS`.

At the measured rate, collecting one million games projects to about 28.4 minutes and 2.32 GB of raw logs. This is a throughput/storage projection from one pilot, not evidence about feature-extraction speed, training feasibility, label quality, prediction, or playing strength.

## Disposition and continuation

Retire both blocks, 20273228-20283227 and 20283228-20293227. The next available external seed is 20293228. The pilot logs may be included only in a future preregistered training split; they are ineligible for validation or test. No more seeds may be reserved until the full study preregisters data splits, packed/streaming features, bounded resumable GPU jobs, loader/memory/compute gates, model adequacy criteria, sealed evaluation, and a direct opt-in Mitsake strength path and court. If adequate scale cannot fit the bounded resource plan, return to a new three-family slate before further data collection.

No trained model, strength result, default, champion, EX-182, or ladder status changed. The substantive Evaluation/value-model streak remains unstarted; the prior Compute streak of 2 remains the last substantive family streak.

## Reproduction and artifacts

The frozen retry runner is `mitsake/scripts/m658_autoplay_feasibility.py`; the recorded artifact set is under `M-658_stage0_retry1_data/`. `pilot_result.json` contains the gate outcomes and output hashes; `implementation_freeze.json` records the frozen inputs, Macondo source commit and binary/data hashes. The original failed attempt remains preserved under `M-658_stage0_data/`. Do not rerun either seed block.
