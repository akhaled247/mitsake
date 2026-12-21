# Development improvement protocol

This file is the repeatable loop. The checklist that starts a session is in `README.md`. Lessons already paid for are in `ENGINEERING_LESSONS.md`. This protocol does not retrain a model. It tells the next session what to read, what to write down, and what not to claim.

## Before editing

1. Follow `README.md` preflight. `git status` is mandatory. Do not reset or clean.
2. For each open bug or lesson that the task touches, name the test that would fail if the bug returned. If that test does not exist, write it before the fix, or say why a test cannot see it.
3. Write one sentence of the form "I expect to observe X. I would abandon the change if I observe Y." Do this before an experiment and before a solver or search change. Correctness work does not share a commit of intent with a strength retune or a speed patch.
4. Prefer a second implementation that does not call the code under test. Comparing a function to itself is not a test. The pass witness uses `Game.apply`. The endgame oracle does not read the production table.
5. Do not **claim** a hotspot or pick an optimization from an untrusted or closed profiler. Closed attribution designs (walk-split, TSC, ETW, Samply) do **not** freeze caches, native paths, or wider search. Source-backed integrations named by the live route or gap matrix may proceed as opt-in candidates; they still need correctness gates and prospective evaluation. Do not add those mechanisms only because an invalid profile "looks slow."

## During a measurement

Record, in the artifact or the results note: backend identity, lexicon name and size, seeds, agent settings, who starts, truncation rule, runtime, and the interval when `n >= 2`. `match_eval` must not overwrite an existing JSON file unless `--overwrite` is passed. Do not edit historical experiment JSON to match a later conclusion.

Label each sentence as one of: source fact (file and symbol), measurement (command and number), assumption, speculation. An inconclusive experiment is not a failed algorithm. A negative result names the bar that was missed.

## When something was wrong

Record the contradiction in the cycle artifact, and in `TASK.md` / `AGENT_CURRENT.md` if routing changed. Update `BUG_LEDGER.md`, `ENGINEERING_LESSONS.md`, or `HYPOTHESES.md` only when that improves a later correctness or evidence check. Do not stall for documentation-only ledger work.

## After the session

Update live route files (`TASK.md`, `AGENT_CURRENT.md`) when routing or a measured verdict changed. Do not require `CURRENT_STATE.md` / `NEXT_ACTIONS.md` / `SESSION_LOG.md` on the task track. Checkpoints only for a meaningful experiment verdict or routing change (`scrabble-comms.mdc`). Correctness items that strength claims depend on stay in front of those claims.

## What this protocol does not do

It does not **by itself** authorize a match, a CSW download, a native rebuild, or a default change of `reply_eval` or `rollout_utility`. Those stay on their decision-log entries and the **live route** until a new preregistration names them.
