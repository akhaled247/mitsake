# M846 preregistration: main-diagonal canonical TT feasibility

**Status:** formal gates frozen before the first result-producing test run. The test-only implementation and compile-only preflight preceded this detailed preregistration; M845's slate had already selected the hypothesis and broad falsifiers. This ordering deviation is disclosed in amendment 02, so M846 is an exploratory Tier-1 diagnostic and cannot be cited as preregistered confirmation. **Primary family:** Search structure and endgame solving. **Scope:** Tier-1 mechanistic diagnostic only. No Scrabble strength claim, competitive panel, default/champion change, or production use.

## Hypothesis and causal mechanism

For NWL Scrabble's square board, transposition across the main diagonal maps every legal play to a legal play with the same score and maps terminal outcomes to equal utility. It preserves letter order because increasing columns become increasing rows. The premium layout appears diagonal-symmetric. If these properties hold, canonicalizing a value-cache board to the lexicographically smaller of the original and transposed 225-cell arrays can merge some otherwise distinct search states without changing exact minimax value.

This is a narrow candidate automorphism, not a presumption that all eight D4 symmetries are valid. Coordinate-bearing actions are outside this experiment: no cached action will be reused across orientations. The candidate cache key will retain all existing non-board fields exactly and canonicalize only board bytes.

## Competing explanations

1. The transpose is a full rules automorphism; its canonical key preserves exact value and merges search nodes.
2. Board geometry is symmetric but word direction, blank encoding, premiums, scoring, or cross-word legality breaks action/value parity.
3. The mapping is correct but produces no naturally repeated transposed states on these small trees, so node count is unchanged.
4. Canonicalization overhead exceeds the benefit; this Tier-1 test does not measure general game strength or authorize integration.

## Baseline and treatment

- **Baseline:** existing exact solver with `state_key` unchanged.
- **Treatment:** the same `solve_exact_with_key` algorithm, move generation, root/internal action ordering, utility, trie, and rack/score/turn metadata; a test-only key function chooses `min(board, transpose(board))` and otherwise preserves the baseline `StateKey` fields.
- Both are run on identical frozen in-memory fixtures and each fixture's transposed view. No production default or existing caller is changed. Use no action memo/cache in the treatment.

## Frozen Tier-1 fixtures and tests

Use four hand-constructed, tiny NWL-like test snapshots in Rust with an independent fixture trie. They are synthetic rule fixtures, not claimed to be reachable full 100-tile game states. Include: a diagonal-symmetric board with a center anchor; an asymmetric horizontal word; a vertical/horizontal crossing; and a board containing a blank-assigned letter. Racks are at most three tiles per player and the bag is empty so the exact solver remains bounded. For each fixture, create the transpose by mapping `(row,col)` to `(col,row)` while preserving the encoded board-cell byte, rack, scores, turn, and other metadata.

Before solver comparison, require all of:

1. Main-diagonal premium-cell equality over all 225 squares.
2. `transpose(transpose(board)) == board` and preservation of every occupied/blank byte.
3. Legal root action multiset equality under coordinate transposition, including pass and score; action orientation is mapped explicitly.
4. Exact solver equality for root utility on baseline-key and test treatment-key paths, for both each fixture and its transposed view.
5. The candidate key is equal for a fixture and its transpose and unequal when any retained metadata (rack multiset, turn, scores, pass count, rules mode, root player, or lexicon generation) differs.

The runner records per-fixture control/treatment nodes, exact values, canonical collisions, and elapsed time to a new M846 JSON artifact. Node count is the deterministic mechanism metric. No search-time claim is made from four synthetic fixtures.

## Predictions and falsification

Predicted mechanism: zero legality/value mismatches, exact transpose-key equality, and fewer total exact-search nodes in the diagonal-symmetric fixture than the baseline-key arm. Falsify the automorphism immediately on any premium, legal-action, score, terminal/value, or metadata-key mismatch. If parity passes but treatment does not lower node count on the symmetric fixture, reject the claimed practical reuse mechanism for this fixture and stop before Tier 2. Any node reduction is only a Tier-2 feasibility signal, not a strength result.

## Resource and protocol

- No game generation, seeds, network, Macondo calls, external/cloud NWL23 processing, or prior experiment positions.
- Hard cap: 120 seconds for the focused Rust build/test command, supervised by the current direct-child watchdog if available. Persist the command, exit code, stdout/stderr, per-fixture progress, process lifecycle, and source hashes. Do not rerun after a timeout or correctness mismatch without a new preregistration.
- Freeze this preregistration, implementation/test source, fixture trie, Rust toolchain identity, and build command before the single formal run. Run no result-producing command before the freeze.
- If implementation or fixture construction reveals a semantic ambiguity, stop and amend this preregistration before execution; do not silently broaden the symmetry group or change the gates.

## Tier-2 boundary

A Tier-1 pass authorizes only a new preregistration to test node and process-CPU savings on fresh reachable local bagless positions, with parity and source/cohort freezes. It does not authorize competitive play, broad match testing, action-cache canonicalization, production integration, or champion/default changes. Existing M794 is the latest valid competitive baseline. Any Tier-2 position cohort and seed range must be audited against forbidden/retired ranges and reserved only in that later preregistration.

## Reproduction

The exact cargo test command, toolchain, source hashes, and artifact paths will be recorded in the M846 freeze and disposition after implementation. Historical inputs M807/M816 and all other archived cohorts are excluded.
