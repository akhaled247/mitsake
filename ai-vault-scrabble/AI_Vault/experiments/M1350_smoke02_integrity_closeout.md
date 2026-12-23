# M1350 smoke02 integrity closeout

The replacement smoke on seed 20303084 completed both seat-swapped games per arm. Independent outcome-excluding audits passed both arms: exact schedule/deal pairing, legal replay, pinned configuration, and all decision clocks within 2,050 ms. The smoke supports main-panel feasibility only.

Protocol deviation: while checking process progress, the supervising agent opened a completed control-game progress record containing score fields. No smoke result was aggregated or used to choose arms, clocks, seeds, or gates. The smoke has no strength-inference role, and the main block is disjoint. Preserve this access note alongside the runner's `outcomes_read: false` field, which means the runner itself did not open or analyze outcome fields.

The initial smoke seed 20303051 remains `INVOKED_RETIRED` after a failed shell/SIU handshake. It is not pooled or reused.
