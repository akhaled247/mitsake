# AI Vault

This directory is the project memory. The chat transcript is not. At the start of a session, read this file, then `CURRENT_STATE.md`, then `NEXT_ACTIONS.md`. After that, open only the architecture, decision, and experiment files the next action names. Check the files and `git status` against those notes. If they disagree, trust the code and the test output.

At the end of a session, update `CURRENT_STATE.md` and `NEXT_ACTIONS.md`, append `SESSION_LOG.md`, and add a file under `session_checkpoints/`. Record commands that were actually run. Do not mark a hypothesis supported because the architecture sounds right.

Separate verified facts, source-reported claims, our measurements, and open guesses. Identifiers: `D-###` decisions, `HY-###` hypotheses, `EX-###` experiments, `B-###` bugs.

Do not store passwords, API keys, or a copy of CSW24 here.
