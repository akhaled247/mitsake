# M626 source and protocol audit

**Recorded before the implementation freeze and collection.**

## Runtime-setting discrepancy

The M616 and M623 preregistrations specify a 12-second Macondo helper timeout, but their collection scripts set `MACONDO_CGP_BOT_TIMEOUT_SIM=24`. The timeout is read by `scrabble_engine.macondo_opponents.cgp_bot_timeout_seconds` and passed into `MacondoMatch`; it is part of the opponent runtime court. M626's preregistration also explicitly specifies 12 seconds. Its collector therefore pins 12 seconds and freezes both the collector and the timeout implementation. This follows M626's registered setting and does not inspect or retune on M626 outcomes.

Because the earlier runner copies used 24 seconds, M626 is an independent objective replication under the explicitly registered 12-second helper cap, not an exact runtime reproduction of the executed M616/M623 binaries. M616 and M623 remain unpooled; their outcomes remain historical design context only. No M626 seed, arm, endpoint, threshold, or budget is changed by this note.

## Implementation checks

- The collector runs both arms sequentially with one shared four-hour monotonic deadline, captures each child process's combined stdout/stderr to a distinct log, and prints only stage/status messages before completion.
- Each arm differs only in `search_depth2_objective`; seed range and game count are identical.
- The analyzer refuses to run before a complete two-arm manifest, verifies frozen inputs and all panel/turn/log hashes before reading panel outcomes, then checks exact seed and terminal-game coverage before computing the preregistered paired intervals.
- Seed range 20270573-20270672 is reserved in `docs/plan/benchmark-seeds.md` and does not overlap the prior blocks.
- This is a one-opponent relative-strength experiment. A positive result is not a general-strength or champion-promotion claim.
