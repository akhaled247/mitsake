# Session 143 - EX-252 shared PEG TT fidelity stop

**Date:** 2026-11-02  
**Status:** EX-252 disposed; rung 13 remains blocked. M-268 is the next task.

## Owner direction applied

The owner-approved policy after EX-239 governs new trials: coherent integrated packages and the 6,000 ms exploration court are available within the documented effort and wall-time caps. Formal advancement remains frozen to EX-182 and requires mean spread at least +8 with a 95% CI lower bound above 0. No test floor or seed rule was relaxed.

## EX-252 outcome

- Treatment screen `20264896-20264900`: mean spread `-27.0` (95% CI `-138.5..+84.5`), score rate `.40`, 2-3. The screen was not crushed by score, but the package failed its preregistered activation/fidelity gate: zero physical PEG worlds, zero cross-world TT hits, and one fallback. No confirm ran.
- Matched-budget control `20264856-20264860`: four completed game lines `-23, -122, -49, -166`; the fifth timed out at the configured 1,200-second Macondo limit. No final JSON was written. The whole block is consumed; four-game mean `-90.0` is descriptive only and is not a panel estimate.
- Conditional confirms `20264861-20264880` and guardrail `20264881-20264885` did not run and remain unavailable for recycling. Earlier treatment replacements `20264851-20264855`, `20264886-20264890`, and `20264891-20264895` are also consumed.
- Valid treatment artifact: `experiments/bench-external/EX-252_treatment_screen_20264896_5games.json`. Results: `experiments/EX-252_shared_peg_tt_results.md`.

## Timelines and replay caveats

Treatment traces cover all five seeds at `experiments/traces/EX-252_treatment_replay.jsonl`. A diagnostic-only synthetic seed index at `experiments/bench-external/EX-252_control_partial_replay_seeds.json` supports traces for the four control games that completed; trace: `experiments/traces/EX-252_control_partial_replay.jsonl`. Several replay outcomes changed sign versus live panel game lines, so replay forensics are qualitative only. Replays show early opponent bingos, repeated high-scoring midgame replies, and volatile late plays; the shared TT had zero completed world values to reuse.

## Verification and routing

- Rust release tests: 32 passed. Full pytest: 467 passed, 1 skipped (433.43s), after runner/serializer fixes and before the panels.
- No panel ran concurrently with pytest. No rung advancement, default change, or commit.
- Treatment helper peaked near 4.47 GB; record PEG-world search as a resource hazard on this harness.
- M-267 is complete. M-268 will survey a new mechanism outside the failed PEG-world/TT family, apply the post-EX-239 exploration policy, and preregister fresh blocks beginning at `20264901` before use.

## Source state

Git HEAD remained `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this hash does not contain the experimental changes.
