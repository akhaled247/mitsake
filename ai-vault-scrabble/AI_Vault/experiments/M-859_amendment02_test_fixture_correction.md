# M859 amendment 02: invalid validation-test fixture

**Recorded after source-freeze v01 and its first focused-test invocation, before any result-generator execution or any M859 value output was inspected.** The run stopped at a unit test that expected `validate` to reject a one-outcome query. That fixture was valid: a query with one outcome of probability 1 in each state is a normalized deterministic query. The implementation correctly accepted it; the test's expected rejection was wrong.

Correct only the malformed test fixture so one state has outcome likelihoods summing to 2. Do not change the algorithm, registered treatment, fixture likelihoods, controls, expected values, gates, or budget. Preserve v01 hashes and the failed first attempt. Freeze all source again as v02 before one corrected focused-test invocation and the still-unrun result generator. This is a test-fixture correctness repair; no hypothesis/value result was produced by the failed run.
