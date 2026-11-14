# M580 preregistration: cooperative deadline and root candidate completeness

**Status:** preregistered before collection. **Type:** local correctness/feasibility diagnostic; no strength claim.

## Question

The cooperative deadline guard is installed before native root move generation. With root generation excluded from the search cap (`include_root_gen_in_cap=false`), can the deadline interrupt the root list and let the search rank an incomplete candidate set?

## Frozen procedure

- Reuse the eight M576 states, in M341 response-cost order.
- Independently enumerate the complete legal root plays from each reconstructed PublicView using Python `generate_plays`.
- Paired native calls per state: cooperative movegen disabled/enabled; all parameters identical otherwise.
- Use 12 candidates, 8 trials, depth 2, 1 ms native depth-2 cap, 6,000 ms total decision deadline, zero reserve, equity/score union pool, uniform opponent rack model. The low native cap isolates root generation: ordinary root generation is not counted toward the native search cap, while cooperative movegen installs its deadline before that generation. No action value or match result will be analyzed.
- Record native reported root move count, legal returned action, interruption and cap flags, full decision time, and agreement with the independently generated complete root count.
- One warmup and one measured call per arm/state; treatment order alternates by state.

## Gates and interpretation

Require all eight states, legal selected actions, no Python/native exceptions, and control native root counts equal to independent legal counts. Otherwise classify as invalid/inconclusive.

The partial-root mechanism is demonstrated if cooperative mode reports an interruption and fewer root moves than the exact count in at least one state. Report the full count and state coverage; no minimum-prevalence or strength claim. If no treatment root list is incomplete, this fixture set does not demonstrate the risk. This experiment does not modify engine code or defaults and consumes no competitive seeds.

