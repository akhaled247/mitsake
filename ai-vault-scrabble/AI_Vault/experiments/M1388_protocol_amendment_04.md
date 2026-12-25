# M1388 protocol amendment 04 - terminal helper injection fix (pre-outcome)

Attempt 03 completed the frozen action stage and wrote a valid lock: `clock_gate_passed=true`, `level5_mix` p95 741.4 ms / max 757.5 ms, `parity_queries=192` with 192 exact top-three passes, and `action_changes=2/8` roots. The terminal stage then stopped on the first world inside `m1381.terminal.finish -> m1378_depth1_marginal_terminal.static_pick` with `NameError: native_topk_static_equity` before producing any score or progress row (progress file 0 bytes). M1383 normally binds that symbol into the M1378 terminal module before continuation; M1387/M1388 omitted that binding. No terminal outcome was completed or observed.

Corrections: the runner now imports `native_topk_static_equity` and binds it onto `m81.terminal` immediately after lexicon load, exactly matching the M1383 continuation harness. No engine code, policy, actions, roots, criteria, mixture weights, world assignments, or seed ranges change. The partial attempt-03 lock/log/zero-row progress are retained as `M1388_attempt03_*` and excluded. Source freeze refreshed to the corrected runner hash before rerunning the deterministic action stage and terminal continuation.

Prior runner SHA-256: 0454b98ce19ee5c209a2b4c85da1cb3c33db98d5d0e51b5055155d49c90ab3a6
Corrected runner SHA-256: d033b11479d871fe8623ea4fdbcad4fdab24a8f2512a7e6c54df8ca8135aa47b
Unchanged agents.py SHA-256: cca8b8eedcec3abf751ea0b011a34c07024c963ca034cdda5f61cc9929096c10
