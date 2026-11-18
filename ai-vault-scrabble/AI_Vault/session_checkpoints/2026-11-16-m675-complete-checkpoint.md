# M675 complete checkpoint / M676 continuation

## Verified M675 result

- M675 complete, **bounded strategy-fusion mechanism supported**. Compared exact clairvoyant root decisions with an observation-consistent best response against frozen GreedyAgent, with exact chance, complete legal actions, two root decisions, and spread-point terminal utility.
- Cohort: 60 sanitized public reachable roots from 40 local RandomAgent games; 29 dev rows/20 source games and 31 heldout/20 source games. No hidden racks or bag order were persisted. Public tile invariants, hidden-world support, and root move generation passed.
- Five roots/split selected before value search using the frozen public-only ranking `hidden_world_count * legal_play_count`. All 10 primary trees completed under 250,000 expansions, 60s, and 2 GiB each. Five development roots matched the separate physical-tile-subset oracle exactly on both policy values.
- Dev gaps (spread points): +0.25, +11.625, +14.25, +3.25, +6.333; mean +7.142 (descriptive).
- Heldout gaps: +7.25, 0, +4.125, +2, +16.125; mean +5.900; 4/5 positive. This does not estimate prevalence or competitive-strength impact; the roots were intentionally cost-selected, horizon was two root decisions, opponent fixed to GreedyAgent.
- Collection took 58.1s; dev search 216.7s, heldout search 140.9s, independent dev oracle 453.4s.
- Collection source freeze SHA `b642cdfd107028618ad4fb1a8ed9fe611ce7b5e6ac59764b641cde7e9edaebd6`. Analysis source freeze v7 SHA `c69b01c0375414ccac181c04a0998f039e4a20cb0ffb480fefd01a9e2b999248`. Cohort file SHA `43e00bf8acda69ca01a71d3769b520907d0368e701c7dd666a6748c750e6e95a`; selection/cohort freeze SHA `7ad6d83e5e89a3a1ecbe5a4e7e2d283f33b31f0f90170f2a402005326ea74300`.
- Local seeds 6750001-6750003 (initial instrumentation failure; 6750001 partially touched), 6750011-6750013, and 6750201-6750240 are retired. No Macondo seed consumed; next fresh Macondo seed remains 20296238. No production/default/champion/EX-182 change.

## Artifacts

- `experiments/M-675_disposition.md`
- `experiments/M-675_post_disposition_three_family_slate.md`
- Parent preregistration and amendments 01-10
- Collection cohort/audit and freeze versions; selected source IDs in `M-675_cohort_freeze.json`
- `M-675_development_exact_results_v7.json`, `M-675_heldout_exact_results_v7.json`
- `M-675_development_oracle_audit_v7.json`
- `mitsake/scrabble_engine/m675_information_set.py`, `m675_exact_search.py`, `m675_oracle.py`
- Focused test: `cd mitsake; python -m pytest tests/test_m675_information_set.py -q` (8 passed)

## Next route

Family sequence: M674 Compute allocation (1) -> M675 Search structure (1) -> M676 Belief state (1). M676 is selected from a three-family slate to test exact hidden-rack/bag support contraction after observed opponent actions, with fresh predictive calibration as its first gate.

Before implementation or data, inspect the prior M638/M640/M641 action-likelihood posterior methods and the current Macondo collection/label path. State a distinct mechanism that does not repeat the particle runtime failure or fixed-mixture predictive miss. Preregister and freeze the predictor, labels, seed splits, and calibration gate. Do not reuse M675 roots/utilities or M673/M674 heldout outcomes. A predictive result is not a strength result; any strategic use requires separate compute-matched evaluation and existing promotion gates.
