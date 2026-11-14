# M550 runner amendment retry1

The initial frozen runner incorrectly renamed the input fixture directory to `M-550_fixtures_retry1`; the actual registered M548 input is `M-548_fixtures_retry1`. It failed before reading fixtures, made zero parity preflights and zero inference calls, and produced no result output. This retry changes only that input path; states, order, 6s treatment, fixed seed, budget and gates remain unchanged. A separate retry1 runner/freeze is used.
