# M826 disposition: positive-stuck bagless diagnostic feasibility stop

**Outcome: preregistered capture target not met; no arm evaluation or algorithmic-strength conclusion.**

## Integrity and result

- The post-M825 deadline-guard correction passed the focused release Rust test `m825_supplied_cross_masks_preserve_rack_legal_actions`; the extension was rebuilt with release maturin. Ten focused Python bagless tests passed and M826 preflight passed with zero search or Macondo calls.
- The frozen collector examined all 100 preregistered seeds (`8260101-8260200`) and 103 eligible bagless states in the 7-10 combined-rack-tile band over 216.874 seconds. It found five qualifying positive-root-stuck states, below the required eight: 8260122 (turn 34, stuck 4/8), 8260128 (turn 32, stuck 4/9), 8260132 (turn 33, stuck 10/11), 8260145 (turn 33, stuck 10/13), 8260182 (turn 32, stuck 4/5).
- Root stuck scores among the five were 4, 4, 10, 10, and 4 face points. The source freeze and artifact manifest are present. The collector independently replays and verifies the positive stuck score before any search arm; this guard was added before the run and is included in the frozen source hash `1b726027f1d13a80c85876fac0bd98f3c8680973b45067d50162547974aa512d`.
- Registered outcome is `FEASIBILITY_SHORTFALL`; `evaluation_started=false`. No Mitsake comparison arm or Macondo call ran, no action outcomes were inspected, and no seed extension/replacement is allowed under M826. The result does not falsify the conservation-value hypothesis. It shows the preregistered greedy depletion sampler's qualifying rate was too low for its 100-seed cap.

## Interpretation and next step

Close M826 as a sampling-feasibility failure, not a negative algorithm result. Preserve the five states as archived diagnostic data only; do not retrofit them into M826 or relax its eight-position criterion. The next substantive experiment must change the algorithmic question rather than silently expand this frozen cohort. Candidate slate and selection rationale are recorded in checkpoint `session_checkpoints/2026-11-22-M826-feasibility-stop.md`.

**Research-diversity classification:** primary family is *Evaluation, utility, and learned value models* (conservation-aware leaf value); secondary families are *Search structure and endgame solving* and *Runtime, correctness, and measurement infrastructure*. The preregistration predates loading the diversity policy into this cycle and did not carry these tags; this disposition records the classification without altering the frozen preregistration or its hash. The next-cycle slate uses three distinct primary families as recorded in the checkpoint.

No promotion, strength claim, champion/default change, official-seed use, or cloud transfer. Existing M796 host and M815 rights boundaries remain. Reproduction: from `mitsake/`, run `scripts/m826_positive_stuck_bagless_diagnostic.py --preflight`; the one-shot capture was `scripts/m826_positive_stuck_bagless_diagnostic.py`. Artifacts: `external_runs/M826/`.
