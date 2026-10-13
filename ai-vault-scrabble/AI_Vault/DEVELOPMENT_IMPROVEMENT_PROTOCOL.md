# Development improvement protocol

This file is the repeatable loop. The checklist that starts a session is in `README.md`. Lessons already paid for are in `ENGINEERING_LESSONS.md`. This protocol does not retrain a model. It tells the next session what to read, what to write down, and what not to claim.

## Before editing

1. Follow `README.md` preflight. `git status` is mandatory. Do not reset or clean.
2. For each open bug or lesson that the task touches, name the test that would fail if the bug returned. If that test does not exist, write it before the fix, or say why a test cannot see it.
3. Write one sentence of the form "I expect to observe X. I would abandon the change if I observe Y." Do this before an experiment and before a solver or search change. Correctness work does not share a commit of intent with a strength retune or a speed patch.
4. Prefer a second implementation that does not call the code under test. Comparing a function to itself is not a test. The pass witness uses `Game.apply`. The endgame oracle does not read the production table.
5. Do not add a cache, a native path, or a wider search until a profile or a failing test says the current code is the cost or the bug.

## During a measurement

Record, in the artifact or the results note: backend identity, lexicon name and size, seeds, agent settings, who starts, truncation rule, runtime, and the interval when `n >= 2`. `match_eval` must not overwrite an existing JSON file unless `--overwrite` is passed. Do not edit historical experiment JSON to match a later conclusion.

Label each sentence as one of: source fact (file and symbol), measurement (command and number), assumption, speculation. An inconclusive experiment is not a failed algorithm. A negative result names the bar that was missed.

## When something was wrong

Update `BUG_LEDGER.md` and add or extend a row in `ENGINEERING_LESSONS.md` in the same session. If a new measurement contradicts `HYPOTHESES.md`, change the status there. Do not leave the correction only in the chat.

## After the session

Update `CURRENT_STATE.md`, `NEXT_ACTIONS.md`, append `SESSION_LOG.md`, and add `session_checkpoints/<date>-sessionN.md`. The next action is one task with an acceptance check. Correctness items that the strength claims depend on stay in front of those claims.

## What this protocol does not do

It does not authorize a match, a CSW download, a native rebuild, or a default change of `reply_eval` or `rollout_utility`. Those stay on their decision-log entries until a new preregistration.
