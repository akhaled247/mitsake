# M835 disposition: exact exchange transition passed Tier 1

**Outcome:** exact finite-state parity passed for the registered simplified policy model. This is a correctness milestone, not a real-opponent belief-quality or strength result.

## Slate and selection

The three-family slate compared hidden-rack belief, opponent choice policy, and endgame search structure. M835 selected exchange-action conditioning because existing play-conditioned belief adapters reject non-play transitions, while M565/M566 excluded exchanges from likelihood scoring. The observed exchange multiset is an unmodeled public evidence channel with an exact, testable draw transition.

## Registered experiment and result

The hypothesis, assumptions, oracle, fixtures, pass criteria, and resource cap were preregistered in `M-835_exchange_conditioning_tier1_preregistration.md`. The implementation in `mitsake/scrabble_engine/m835_exchange_belief.py` is research-only and is not connected to an agent. The model uses a normalized policy prior uniform over distinct legal exchange multisets from each candidate old rack, followed by exact hypergeometric return-and-redraw.

An independent test oracle enumerated physical tile-instance rack subsets, distinct exchange actions, and physical redraw subsets. Across five frozen miniature pools, every exchange multiset feasible from at least one rack produced exactly equal full posterior mappings under `Fraction` arithmetic. Posterior mass, rack-size conservation, and invalid-event checks passed. Focused suite: **6 passed, 0 failed, 5.15 seconds**. The source hash manifest was written before the registered final test execution and is `M-835_tier1_source_freeze.json`.

The earlier initial smoke run (5 passed in 0.19 seconds) preceded the final broader all-actions coverage. It was exploratory only; the final preregistered run is the result reported here.

## Interpretation and limitations

This verifies the implementation against its mathematical generative model, not the assumption that Macondo or other opponents choose uniformly among exchange multisets. Exchange choice is plausibly strategic, so exact transition math can coexist with a badly misspecified action likelihood. No games, Macondo processes, seeds, NWL23 files, or hidden labels were used. No engine behavior, production default, champion, or promotion criterion changed.

## Next experiment

Run a bounded synthetic robustness study before any real collection. Compare the fixed uniform-legal-exchange likelihood with (1) a matched uniform-action generator and (2) rack-dependent exchange policies that preferentially exchange vowels/consonants or low static leave-value tiles. Score exact current-rack composition Brier against the uniform unseen baseline under independent generated worlds. This can falsify the assumed action likelihood cheaply and identify whether exact public exchange evidence alone remains useful under policy mismatch. Freeze all policies, scenarios, sample counts, metrics, and gates before execution. Only if the mechanism survives should a new preregistered fresh local NWL23 cohort be considered; M796's host restriction still bars competitive panels, and cloud processing remains prohibited by the rights boundary.

## External provenance

The M835 slate records the QRE and imperfect-information opponent-modeling sources consulted, their transferable mechanisms and limitations, and the OpenSpiel chance-outcome API precedent. No external source code was copied.

## Transition-semantics audit correction

Subsequent comparison with the live `Game._exchange` transition found that both the M835 posterior and its physical-instance test oracle added returned tiles to the bag before drawing. Live Mitsake draws from the pre-exchange bag, then returns the exchanged tiles. Thus the historical exact-parity result remains valid only for the originally coded return-before-draw model; it does **not** validate the live Scrabble transition or any live-game inference claim. The research implementation and independent oracle now both draw first, and a forced-tile regression verifies that an exchanged tile cannot be redrawn immediately. Historical preregistration and result files remain unchanged.

Separate public-information audit: WESPA exchange procedure reveals the **number** exchanged and places unwanted tiles face down. Exact exchanged faces in Quackle/M1126 turn traces are actor-private game state, not an opponent observation. M835 conditions on the exact face multiset, so its posterior is not directly deployable for an opponent's rack under fair public information. A count-only posterior would be a new model and needs its own validation.
