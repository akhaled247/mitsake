# M849 preregistration: exact late-game objective disagreement

**Status:** preregistered before M849 implementation/data. **Primary family:** Evaluation, utility, and learned value or policy models. **Classification:** seed-free Tier-1 mechanism diagnostic followed, only if it passes, by a separate fresh local reachable-state diagnostic. Search remains the last two consecutive family assignments (M846/M847); M849 changes the decision objective, not search structure.

## Hypothesis

On some legal bag-empty Scrabble states, exact minimax under terminal score differential selects a different root action than exact minimax under terminal win/draw/loss utility. The difference should be concentrated where the score position is decisive and action outcome distributions trade expected spread against the probability of winning.

This tests whether objective disagreement exists, not which objective is preferable under the project's promotion court. It does not claim an empirically calibrated win probability; with a known opponent rack it is a full-information diagnostic.

## Competing explanations

1. Action disagreement occurs on reachable low-bag positions, creating a real decision mechanism worth evaluating.
2. Spread and win/loss objectives almost always choose the same action in exact endgames; the proposed utility change has little decision support in this regime.
3. Apparent disagreement comes from solver implementation, tie-breaking, terminal scoring, or different legal action sets; independent exact recursion must falsify this before any transfer claim.

## Tier 1: deterministic fixture and independent oracle

- Construct a small legal bag-empty fixture from an in-memory miniature lexicon; do not use an official seed, NWL23 corpus, Macondo, cloud, or a prior experiment position.
- Implement a test-only, opt-in exact win/loss utility solver. Existing exact spread solver and production defaults remain unchanged.
- Independently enumerate the complete game tree for the same fixture and both terminal objectives, without transposition pruning. Verify terminal score calculation, winner/draw classification, legal action set, selected action membership, and minimax value for both solvers.
- Include fixtures with positive, negative, and tied initial score margins, plus a tile-out or consecutive-pass terminal.
- If parity or legality fails, stop and quarantine; no target-state collection. If no fixture has an objective-dependent choice, classify only fixture feasibility as inconclusive and do not tune scores or the fixture after inspecting values.

## Tier 2: fresh reachable diagnostic, conditional on Tier 1

Only after a separate amendment/preregistration and source freeze, capture the first 12 eligible positions from fresh local Greedy-vs-Greedy games with empty bag and at most 6 combined rack tiles. Preserve first eligible per game and use a newly reserved local-only seed block after collision/forbidden-seed audit. Keep complete state, seed, source, lexicon, and state hashes. No M816/M847 state or seed reuse.

For each exact state, independently solve under both objectives with identical legal action semantics and action-ordering. Report root action agreement, each objective's own minimax value, final margin under each selected perfect-information line, node/time cost, rack composition, and score margin. Do not select or infer an objective based on results from this diagnostic.

## Falsification, gate, and stop rules

- Any value mismatch against the independent exhaustive fixture oracle, illegal selected action, terminal scoring disagreement, source/hash mismatch, or state mutation stops the experiment; preserve the failure and do not repair against observed target outcomes.
- Tier 1 passes only if both objective solvers match independent exact recursion on all frozen fixtures and the fixture set includes at least one objective-dependent action choice. If no action disagreement appears, do not proceed to Tier 2.
- Tier 2 is mechanism support only if at least 3/12 reachable roots choose different actions; fewer falsifies useful disagreement prevalence for this sampled stratum. This gate does not select a production utility or establish strength.
- One capture block, one comparison, no replacement cohort, and no outcome-driven parameter/fixture tuning. Archive all failures and partial output.
- Any CPU readings below timer resolution are reported as unmeasurable. Do not use a worker-generated zero-duration ratio as speed evidence.

## Compute, authority, and promotion

Tier 1 cap: 60 seconds. Tier 2 capture cap: 300 seconds; exact comparison parent cap: 240 seconds. Keep the implementation test-only/default-off. No official seed, Macondo match, cloud NWL23 processing, production default, champion, benchmark criterion, or promotion changes. M794 remains the latest valid competitive screen and did not advance. M796 execution-host and M815 NWL23 cloud-rights boundaries remain in force.

## External source and transfer boundary

Quackle's public ?How Quackle Plays Scrabble? describes averaging a table lookup indexed by score differential and tiles remaining over simulated future positions; its table was built from Quackle self-play. M849 tests only whether an exact terminal objective disagreement exists, not transfer of Quackle's calibration or implementation. No source code or data is copied. https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html

## Reproduction and archive

Tier 1 command and source hashes will be frozen before invocation. Tier 2 cannot begin until the Tier 1 result is archived and its own preregistration/source freeze is complete. Results must distinguish exact mechanism evidence from competitive-strength claims.
