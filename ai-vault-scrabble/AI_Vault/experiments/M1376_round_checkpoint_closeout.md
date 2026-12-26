# M1376 closeout — depth-2 round checkpoints

## Correctness

Added opt-in `equity_score_union_checkpoint` and `equity_score_union_capfill_checkpoint`. A checkpoint captures selection sums, squared sums, empirical sample lengths, equity sums, and per-root selection visits before a round. The selection state is restored when the round does not complete with a full depth-2 value for every root. RNG state and actual full/fallback work counters are never restored. Actual per-root visits remain cumulative telemetry. With no suffix, existing controls keep their prior selection behavior.

Focused Rust tests passed (3/3 `uniform_union_deadline_tests`), including partial-round rollback and depth-1 fallback exclusion. The affected Python depth-2 regression file passed. Release native extension rebuilt. Broad pytest collection is blocked by missing unrelated `scipy`/`psutil` dependencies; no new dependency was added. `cargo fmt --check` reports pre-existing formatting differences across unrelated Rust files, so no repository-wide formatting was applied.

## Outcome-blind screen

On 16 fresh public roots, 12 candidates, eight trials, and 1,200 ms internal rollout cap:

- Uniform union: 6/16 checkpointed roots had at least one complete round followed by partial work; checkpoint changed 2 of those actions. Whole-decision p95 was 1,291.5 ms control and 1,237.3 ms checkpoint.
- Capfill: 16/16 activated; checkpoint changed 1 action. Whole-decision p95 was 1,299.8 ms control and 1,301.2 ms checkpoint.
- Pooled across both families: 22 activated roots, 3 action changes. No terminal outcomes were opened.

This establishes that the checkpoint can retain a prior complete ranking and alter decisions, but action changes are infrequent and no value or strength is established. Whole-decision p95 exceeded the 1,200 ms rollout cap by about 37–101 ms; report decision overhead separately in any follow-up. The next evidence should be a separately registered fresh-world terminal screen, with union and capfill kept separate; no default change follows.

## Artifacts

`M1376_round_checkpoint_preregistration.md`, `M1376_source_freeze.json`, `M1376_run.ps1`, `mitsake/scripts/m1376_round_checkpoint_screen.py`, `M1376_smoke.json`, and `M1376_pilot.json`.
