# M851 preregistration: Scrabble information-set search primitives

**Status:** preregistered before implementation. **Primary family:** Search structure and endgame solving. **Classification:** Tier-1 information-state identity and hidden-rack sampler feasibility; no strength or policy claim. This is not a rerun of M838's abstract strategy-fusion toy or M839/M842's exhaustive world enumeration.

## Hypothesis

A Scrabble decision node keyed by everything the acting player observes?board, scores, turn, own rack, public unseen-tile multiset, opponent rack size, bag size, rules/end state?can safely merge determinizations that differ only in the opponent-rack/bag split. Including the player's own rack must keep distinct information sets separate. A shared node can hold one action-value statistic across these worlds without leaking the opponent rack.

## Mechanism under test

Implement a default-off research module with:
1. A canonical immutable `InformationStateKey` derived only from `PublicView` fields, encoding placed blanks distinctly and sorting rack/unseen multisets.
2. A `InformationSetTable` that returns the same statistics node for equal observable keys, creates distinct nodes when any observed field changes, and rejects a conflicting legal-action set for the same key.
3. A without-replacement hidden-rack sampler over the public unseen `Counter`, preserving physical multiplicities and returning a complementary bag multiset.
4. A deterministic UCB action selector/update primitive with shared visits/value totals at one information-set key. It is a search primitive, not yet a complete game-playing agent.

## Tier 1 protocol

Use seed-free synthetic PublicView objects constructed in tests; do not reuse M838/M846/M847 fixtures, NWL23, external data, or official seeds. Independently construct pairs representing hidden worlds with the same public unseen multiset and own rack but different opponent-rack/bag splits. Verify:

- Equal observable state => equal canonical key and identical shared node object/statistics.
- Different own rack, board, score, turn, unseen multiset, rack size, or rule/terminal metadata => distinct key.
- Opponent rack content is absent from key fields.
- Sampled opponent rack plus remaining bag equals the public unseen multiset exactly; rack size and tile multiplicities hold; fixed PRNG seed replays exactly.
- Legal action IDs and action order match for a fixed information state; table rejects same-key/conflicting-action input.
- UCB samples every legal action before exploitation and updates shared statistics correctly.

Freeze the implementation, focused tests, Python runtime, and exact test command before invoking tests. Hard timeout 30 seconds. A failure is archived; no code repair after seeing test outcomes under this registration.

## Gate and limits

Tier 1 passes only if every identity, sampler, determinism, action-support, and update check passes. Passing validates a necessary implementation primitive only. It does not prove strategy-fusion reduction in Scrabble, value accuracy, or playing strength. No Tier 2 real-state search is authorized by this preregistration; that requires a new slate/preregistration after this result.

Any hidden rack data in the key, tile-count mismatch, same-key action disagreement, nondeterministic replay, or timeout fails the registered gate. Do not increase the timeout or rerun the same fixtures. Preserve all raw outputs. No official seeds, Macondo, cloud NWL23 processing, champion/default change, or promotion.

## External transfer and provenance

Cowling, Powley & Whitehouse (2012), ?Information Set Monte Carlo Tree Search,? aggregate tree statistics over information sets rather than hidden states; experiments cover other domains, so Scrabble transfer remains unverified. Long et al. (AAAI 2010) describe strategy fusion in determinization. M838's toy result is motivation only, not confirmation. M839/M842 resource stops motivate sampling, but their fixtures/outputs are not reused. No external source code is copied.

- https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf
- https://www.cs.du.edu/~sturtevant/papers/pimc.pdf

## Reproduction boundary

Source freeze must state the focused test command, code/test hashes, runtime, and output path before test invocation. M851 artifacts remain separate from production defaults and the champion registry.
