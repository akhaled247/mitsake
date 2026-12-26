# M1452 protocol amendment 02: close after shared-prefix parity failure

The amendment 01 diagnostic on fresh seed 20303703 stopped at ply 0: two independently instantiated, identical depth1 controls selected different actions before the registered treatment root. No terminal outcome was generated or analyzed. This invalidates the M1452 shared-prefix harness preflight. M1452 is closed with no main run; all its main seeds remain retired. Do not add retries or infer policy value from either smoke.

For a new experiment, use one depth1 decision per shared public prefix and replay that action into both referee states. Clone the post-decision agent state at the treatment root before running control depth1 and candidate depth2. Register a new protocol and reserve entirely fresh seeds before any further measured run.
