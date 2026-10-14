# AI Vault

This directory is the project memory. The chat transcript is not. The working rules are in `DEVELOPMENT_IMPROVEMENT_PROTOCOL.md`. The short version is this checklist.

## Session preflight

1. Read `COMMS_PROTOCOL.md`, this file, `CURRENT_STATE.md`, and `NEXT_ACTIONS.md`. Then open only the checkpoint and the audit, decision, or experiment files the next action names. Status to humans/reviewers uses the compact packets defined in `COMMS_PROTOCOL.md` (Cursor: `.cursor/rules/scrabble-comms.mdc`).
2. Run `git status`, `git branch`, and `git log -5`. Do not reset, clean, or discard. If the notes and the code disagree, trust the code and a test you run.
3. Read `BUG_LEDGER.md` and `ENGINEERING_LESSONS.md` for anything the task touches. Turn each open item into a check you can fail, not a paragraph you agree with.
4. State the claim and the observation that would refute it before changing search behavior, weights, or a benchmark.
5. Keep correctness, strength, and speed in separate changes. Do not retune defaults inside a correctness fix.
6. Record the command, the count, the lexicon, and the backend. Do not overwrite an experiment JSON.

At the end of a session, update `CURRENT_STATE.md` and `NEXT_ACTIONS.md`, append `SESSION_LOG.md`, and add a file under `session_checkpoints/`. Record commands that were actually run. Do not mark a hypothesis supported because the architecture sounds right.

Separate verified facts, source-reported claims, our measurements, and open guesses. Identifiers: `D-###` decisions, `HY-###` hypotheses, `EX-###` experiments, `B-###` bugs.

Do not store passwords, API keys, or a copy of CSW24 here.
