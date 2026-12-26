# Rolling operational summary

Generated (UTC): 2026-12-26T22:25:03.183519+00:00  
Window: last 7 days; ticks recorded: 428; observed span: 7.07 h

## Current state

- State: `ACTIVE_RESEARCH` — session_running
- Session: `ses_d4ffcf811ffexxDHtXQbn6hjwu`; active: running; inbox pending: 0; jobs: 0
- Goal: {"status": "paused", "reason": "Nothing ran for 30 minutes while the goal waited on background work", "rounds": 0, "maxRounds": 50, "stalls": null, "updatedAt": 1798312562007}
- Checkpoint: {"exists": true, "path": "C:\\GitHub\\scrabble\\docs\\research\\SESSION_CHECKPOINT.md", "mtime_ms": 1798322273464, "mtime_iso": "2026-12-26T21:57:53.464000+00:00", "active_experiment": null, "next_action": "preregister and run an independent fresh-seed **confirmation** (suggested 60 clusters / 120 games per arm, new seed block after checking `docs/plan/benchmark-seeds.md`, fresh smoke) with same M1451 implementation/freeze scope, confirmation gate same as M1418 pattern: both audits pass, paired MP delta >= +0.03, 95% CI lower > 0, mean spread delta >0; no default/adoption without separate champion pr"}
- User control: {"status": "active"}

## Observed state durations (supervisor sample intervals, gaps >5m excluded)

- WAITING_FOR_COMPUTATION: 5.73 h
- ACTIVE_RESEARCH: 1.32 h
- RECOVERING: 0.02 h

## Recovery / continuation

- Auto continuations (state counter): 1
- Recoveries attempted/succeeded: 1 / 75
- Duplicate suppressions: 0; circuit breaker opens: 0
- Failed recovery actions in window: 0
- Recovery latency samples (s): [59.9]; median=59.9
- Unexpected non-active transitions observed: 1
  - 2026-12-26T16:41:02.122000+00:00: -> RECOVERING (goal_resume_command_sent)

## Native goal / quota / context / allowance

- Goal lifecycle events: 8
  - 2026-12-26T15:21:01.865000+00:00: status=active rounds=1/50 reason=None
  - 2026-12-26T15:55:01.786000+00:00: status=paused rounds=1/50 reason=Nothing ran for 30 minutes while the goal waited on background work
  - 2026-12-26T16:42:02.054000+00:00: status=active rounds=1/50 reason=None
  - 2026-12-26T16:48:02.141000+00:00: status=active rounds=2/50 reason=The 55% Macondo milestone is not achieved: the retained M1372 champion scored only 49.35% (CI 44.81-54.11) over 462 games, and later screens failed or did not replicate (M1418 null, M1420 -0.0208 MP, M1451 screen passed but M1460 confirmation regressed -0.02917 MP). M1462's canonical unseen-order fix is only opt-in and unscored, so no demonstrated improvement supports adoption.
  - 2026-12-26T17:19:02.432000+00:00: status=active rounds=3/50 reason=The 55% Macondo milestone is not met: the retained M1372 champion scored 49.35% match points (95% CI 44.81-54.11) over 462 games, and recent candidates did not produce validated gains—M1418 top-12 confirmation was null, M1420 rackout override -0.0208 MP, M1451 screen passed but M1460 confirmation failed at -0.02917 MP, and M1463 canonical-unseen ordering screen failed at -0.0250 MP. No default adoption is supported.
  - 2026-12-26T18:06:01.783000+00:00: status=active rounds=4/50 reason=The objective is not met: the retained M1372 champion remains at 49.35% MP (95% CI 44.81–54.11) vs Macondo, below the 55% milestone, and the latest M1465 6x16 screen failed (-0.0375 MP, CI [-0.2375,+0.1625]) with no default/adoption change. M1464 only produced retrospective diagnostic evidence, not demonstrated playing-strength progress.
  - 2026-12-26T18:46:02.059000+00:00: status=active rounds=0/50 reason=None
  - 2026-12-26T19:16:02.233000+00:00: status=paused rounds=0/50 reason=Nothing ran for 30 minutes while the goal waited on background work
- Quota-wait ticks: 0; provider-wait ticks: 0
- Allowance: rolling=2% (start 4%, limited=False, reset=2026-12-26T23:35:29+00:00); weekly=6% (start 4%, limited=False, reset=2026-12-28T00:00:00+00:00); monthly=3% (start 2%, limited=False, reset=2027-01-26T01:33:33+00:00)
- Context compactions: seen 3; latest: {"measured": 615517, "estimated": 618209, "limit": 1000000, "compaction_count": 3, "compacted": true}
- Latest weighted session cache hit (context telemetry): 99.5494%

## Research / human / experiment telemetry

- Human user messages in OpenCode DB window: 48
- Experiments recorded in docs/research/EXPERIMENTS.jsonl window: 13; accepted/validated records: 0
- Validated playing-strength improvements: not automatically inferable from these records; use canonical vault closeouts/registry (none asserted here).
- Duplicate experiments: supervisor suppresses duplicate prompts while jobs/inbox active; direct experiment-duplication telemetry is unavailable locally (no duplicate launch observed by supervisor).

## Transitions (recent)

- 2026-12-26T16:42:02.054000+00:00: RECOVERING -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T16:54:02.130000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T17:18:02.375000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T17:37:02.544000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T18:04:01.839000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T18:11:01.813000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T18:36:01.982000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T18:40:02.049000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T19:41:03.023000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T19:44:02.786000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T21:01:02.040000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T21:18:02.281000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T21:46:02.489000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
- 2026-12-26T21:58:01.640000+00:00: ACTIVE_RESEARCH -> WAITING_FOR_COMPUTATION (running_local_jobs_1; action=none)
- 2026-12-26T22:25:02.028000+00:00: WAITING_FOR_COMPUTATION -> ACTIVE_RESEARCH (session_running; action=none)
