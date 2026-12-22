# M1320 native sole-feasible-root skip implementation

**Scope:** opt-in engineering candidate after the M1319 activation preflight passed. No champion default, official-seed match, or strength claim in this cycle.

## Mechanism

For the standard native depth-one 6x4 path only, the score-sacrifice guard is enabled, there are no paired-trial extras or equity-lead floor, and static equity rank one is the only candidate with immediate score at least as high as rank one, the final choice must be rank one regardless of rollout values. Return rank one without reply move generation. Draw and discard the same number of opponent racks in the same order (`candidate_count × trials`) so completed-search calls preserve the Python RNG state transition. Report zero completed rollout simulations. Keep the existing implementation for all unsupported or near-deadline states.

The fast path is restricted to calls with at least 500ms of deadline slack at the point after root ranking. This is a conservative measured margin based on M1319's current 6x4 decisions (maximum 184.4ms) and is not a proof that every future baseline call completes before its clock. Where an original call would have stopped partially, the candidate may consume more rack draws; this must be disclosed and checked in paired whole-game comparison before any competitive claim.

## Frozen implementation and validation

- Base the mechanism on M1319's frozen 16 public views and its preflight source freeze. They are development roots only and are reused solely for exact action/RNG/work verification, not for strength or population inference.
- For each view, use fixed agent seed `preflight_seed * 29`; run current native 6x4. Require identical chosen move to M1319, static action on all eight sole-feasible roots, exactly zero reply simulations on those eight, 24 simulations on the other eight, and identical post-call RNG state to 24 consecutive native-equivalent rack shuffles on each sole-feasible root.
- Add focused native eligibility-helper tests covering one feasible root, multiple feasible roots, none/empty, disabled guard, zero trials, paired sampling/extras, lead-floor enabled, and insufficient deadline slack.
- Use M1319's recorded baseline decision times/actions and re-run each frozen view 8 times after implementation with the same fresh SearchAgent seed per replicate. Report per-root and aggregate candidate decision times, simulation counts, and deadline overruns. This is a same-cohort engineering screen with blocked execution order and no inferential speed claim.
- Run route-required Rust and targeted Python/native correctness gates before retaining. Do not alter default semantics or add a strength claim from decision-time savings.

## Integrity and next gate

Freeze source and installed native extension before implementation. Preserve candidate as opt-in until a new, prospectively registered fresh-seed full-game timing comparison establishes game-total savings and checks W/D/spread under matched fair clocks. Record any cap-triggered RNG divergence. No post-result threshold changes.
