# M583 preregistration: recover interrupted partial root lists

**Status:** preregistered before implementation. **Type:** opt-in correctness and timing screen; no strength claim.

## Hypothesis

The native deadline flag is aggregate: it does not distinguish root enumeration from later reply/response move generation. M581 showed cooperative root generation can produce an empty list; a nonempty partial root list can also omit legal candidates. Capturing the deadline state immediately after root generation should identify this case. Replacing any interrupted root list with the complete Python legal list, ranked by the existing static equity/score-union function, should avoid using an incomplete root slate while leaving response-stage interruptions alone.

## Frozen intervention

- Add `root_movegen_interrupted` to native depth-2 diagnostics. Capture it immediately after root `generate_plays_all` and carry it through the existing PyO3 diagnostics tuple, Python bridge, and SearchStats.
- When cooperative movegen is enabled and the root-specific flag is true, regenerate the complete legal root list in Python and choose the existing ranker's top move, regardless of whether native returned `None` or a partial play. If the legal list is empty, preserve pass/exchange fallback.
- Keep the cooperative feature disabled by default. Do not change time limits, candidate ranking, rollout values, or champion configuration.

## Frozen states and comparisons

Use the exact eight M581 states. Reconstruct all legal plays and the exact equity/score-union top independently.

Run paired cooperative-off/on calls in two conditions, with one warmup and one measured call per arm/state:

1. **Stress:** 1 ms native cap, 6,000 ms total decision deadline, zero reserve.
2. **Live diagnostic:** 1,200 ms native cap, 1,200 ms total deadline, 300 ms reserve.

Use 12 candidates, 8 trials, depth 2, uniform opponent racks, and the existing frozen seeds. Balance arm order by state and condition. Record root-specific and aggregate interruption, action, action legality, root-fallback use, full decision time, native time, and cap status.

## Gates

Require all eight states and both conditions complete; all returned actions legal; stress treatment with root interruption returns the exact static-equity/score-union top; stress controls match the frozen M581 control actions; live diagnostic has zero decisions over 1,200 ms; and no live treatment falls back to static root ranking when root-specific interruption is false, including when only the aggregate response-stage flag is true.

The behavior gate passes if all those conditions hold. If the root-specific field is not exposed consistently or root-interrupted treatment does not recover the full-list top, fail and preserve the partial results. This is a targeted safety screen on reused local states, not strength or prevalence evidence.

