# M1353 closeout — complete-round depth-two checkpoint rejected

## Question

Does preserving the latest complete all-root depth-two round improve choices when the 1,200 ms depth-two cap interrupts later work in the M1350 union or capfill profiles?

## Result

The outcome-blind cohort selected 16 cap-hit seed clusters per mode using the registered hash rule. A telemetry amendment replaced unavailable internal budget records with the audited depth-one-fallback marker; M1350 aggregate cap-hit counts exactly matched marked per-turn records (382/382 control, 732/732 treatment).

Checkpointing changed 3/16 union actions and 0/16 capfill actions. Six fresh public-consistent hidden worlds were evaluated for each changed union action under the frozen M1328 Macondo Zig v1.0.8 continuation. All 36 terminal games (18 paired worlds) completed and replayed. The checkpoint lost four paired games, tied 14, and won none. All-root match-point delta was -0.0417 per root (95% seed-cluster bootstrap CI [-0.1042,0.0000]); spread delta was -12.91. The capfill arm's all-root delta was exactly zero because no actions changed.

The registered advance gate failed. This falsifies the tested checkpoint-selection hypothesis on these roots; it does not establish general inferiority on all game states. The opt-in implementation was removed from source after the negative terminal result. No external match, champion/default change, or strength claim follows.

## Validation and integrity

- Native checkpoint helper tests passed during implementation (2/2). After scoped source removal, baseline `uniform_union_deadline_tests` passed (2/2).
- All 18 paired world cells had unique progress records and replay checks passed.
- Independent reconstruction verified 6 worlds per changed root, exact per-world MP/spread arithmetic, 18 unique progress cells, and the bootstrap input values.
- No official match seeds were used. M1350 historical seed disposition is unchanged.
- All sixteen user-listed stale paths were absent and unregistered worktrees when checked; no directories were deleted.

## Evidence

`M1353_screen.json`, `M1353_terminal.json`, `M1353_terminal_progress.jsonl`, `M1353_protocol_amendment_01.md`, `M1353_candidate_implementation.patch`, and `M1353_reproducibility_manifest.json`.
