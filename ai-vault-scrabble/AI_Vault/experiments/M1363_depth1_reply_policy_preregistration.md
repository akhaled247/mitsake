# M1363 preregistration — production depth-one reply-policy transfer

## Question

Does using the existing full-support T=6 opponent-action softmax in production depth-one 6x4 search change decisions on fresh ordinary early/midgame public states, and can it do so within the same per-decision clock? This isolates reply evaluation from depth, root width, trial count, leave model, and opponent-rack distribution.

M1272 showed that depth-one 6x4 averaged 80.6 ms per decision (median 55.8, p95 190.0) under a requested 2,000 ms cap. M1258 found no external gain from uniform 6x64 and consumed about 12x the champion game time. M1163 found max-score described only 32.9% of recorded Quackle play replies; that is a policy-mismatch signal, not evidence T=6 improves play. M706's T=6 route never reached a valid whole-decision timing gate or a competitive outcome test. This route is specifically depth-one production, with the existing independently implemented Python softmax path as a temporary reference.

## Frozen diagnostic

- Arms: champion `SearchAgent(seed=s, candidates=6, trials=4, rollout_depth=1, candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy")` versus the same configuration with `reply_eval="equity_softmax_simming_stream"` (frozen T=6). Four workers are irrelevant to serial root trials; both arms are single-process and share the same host.
- The first eligible player-0 public view from each local development seed 13630101–13630120 is used, with board tile count >=10 and bag count 20–45. Eligibility and seed order only; no game outcome fields enter selection.
- Both arms receive the same public view and root seed. Record action, legal replay, complete trial count, actual wall, Python/native route, and decision timeout. Keep no official match seeds or M1350/M1353 outcomes in the cohort.
- The first root is an activation smoke. If the candidate is illegal, fails to execute the Python softmax route, or exceeds 2,050 ms, stop before remaining roots.

## Screen gate

Advance only if all 20 roots complete legally under 2,050 ms per arm, the softmax route is verified active on every candidate call, and at least 4/20 root actions differ. This is a mechanism-and-clock gate only; it establishes no terminal value or strength. If it passes, use independently generated public-consistent physical worlds and frozen Macondo v1.0.8 continuation to evaluate every changed action before any native integration or external match. No threshold or profile change after outcomes.

## Amendment 01 — local activation audit repair

The first activation invocation used local seed 13630101 and executed both arms, but the runner then called a nonexistent `Board.is_legal_play` method while assembling the audit record. It produced no output artifact and no action/outcome values were inspected. Seed 13630101 is retired. The legality audit now checks exact action identity against `native_list_plays`; the mechanism, thresholds, and schedule are unchanged. Use fresh local seeds 13630102–13630121.

## Amendment 02 — expose the existing Python response model at depth one

The next invocation used local seed 13630102: the native max-score control completed, then candidate construction stopped because the existing Python T=6 response model was restricted to the EX-182 depth-two court. The source now permits this already implemented response sampler only for `rollout_depth=1` with the other production defaults; it still forces Python reference execution. No terminal outcomes or action values from that invocation were recorded or inspected. Seed 13630102 is retired. Fresh screen seeds are 13630103–13630122; all original mechanism, action-count and clock gates are unchanged.

## Amendment 03 — retain activation smoke as root one

Fresh local seed 13630103 completed the activation smoke: both arms were legal, the T=6 arm executed Python reference sampling, each used the configured 24 trials, and both stayed below 2,050 ms. Action was unchanged. Retain this row as the first of the frozen 20-root cohort; do not replay it. Run remaining roots 13630104–13630122 once. No gate changes.

## Provenance

Runner: `mitsake/scripts/m1363_depth1_reply_policy_screen.py`. Output: `M1363_depth1_reply_policy_screen.json`. Local development seed block only; no official benchmark seed reservation or invocation.
