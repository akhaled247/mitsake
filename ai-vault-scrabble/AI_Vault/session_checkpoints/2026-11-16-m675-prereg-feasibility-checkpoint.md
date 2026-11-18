# M675 preregistration and feasibility checkpoint

## Route

M674 is complete with evidence against the tested adaptive regret racing rule; no strength or production claim. M675 was selected from a three-family slate and is now preregistered as Search structure, family streak 1. The target is a concrete Scrabble strategy-fusion mechanism diagnostic, not playing-strength evaluation.

## M675 artifacts and implementation state

- Parent preregistration: `experiments/M-675_observation_consistent_search_preregistration.md`.
- Prospective clarification/amendment 01: `experiments/M-675_preregistration_amendment_01.md` fixes the opponent to public legal GreedyAgent and compares root-only information-consistent action choices against a clairvoyant upper bound. No equilibrium interpretation.
- Implemented `mitsake/scrabble_engine/m675_information_set.py`: exact multivariate-hypergeometric opponent-rack/bag partitions and canonical public observation keys.
- Focused tests: `mitsake/tests/test_m675_information_set.py`; command `python -m pytest tests/test_m675_information_set.py -q` from `mitsake`; result **6 passed**.
- Preliminary local state-support probe ran random-vs-random NWL23 self-play on seeds 6750011-6750013 in 8.7s. All three reached bag 1/2 with racks 7/7; unseen support therefore has at most 8/36 rack/bag partitions. These seeds are retired. The initial instrumentation attempt failed before usable output; its seeds are retired as well. This probe did not evaluate hidden worlds, policy utility, or strength.
- Registered cohort seeds 6750201-6750240 remain unused. No source freeze yet. No exact tree or policy-value comparison has been run.

## Next authorized work

1. Implement a deterministic legal state collector that records sanitized public states and reconstructs hidden-world support only from `PublicView`; confirm serialized roots replay from their seed/policy.
2. Implement exact chance branching and the observation-consistent finite-horizon best response against frozen GreedyAgent. At each root decision, group worlds by board/scores/turn/own rack/bag count/consecutive zeros/public action history; private own draws split groups, opponent racks/draws remain hidden. Compare against clairvoyant root choices with identical chance law and opponent policy.
3. Add an independent tiny-tree oracle and exact probability/action parity checks. Enforce preregistered 250,000 expansion / 60s / 2GiB per-fixture caps.
4. Freeze code, dependencies, lexicon hash, seed schedule, and public cohort collector before using 6750201-6750240. Evaluate development only first; do not access heldout values before development source/analysis freeze.
5. If coverage or exact tree is infeasible, report feasibility-inconclusive without relaxing gates or claiming the mechanism false. No Macondo panel, production integration, default/champion/EX-182 change.

M673/M674 heldout values remain closed to tuning. Next fresh Macondo seed remains 20296238; M675 uses only its separate local diagnostic seeds.
