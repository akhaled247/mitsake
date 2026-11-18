# M618 results: legal public endgame and horizon audit

**Date:** 2026-11-14. **Primary family:** Search structure / imperfect information (streak 2). **Disposition:** preregistered exact-endgame uncertainty hypothesis falsified for the tested path; fixed-root depth-2 source audit supports no root strategy fusion. No strength inference or production change.

## Legal fixture

The frozen NWL23 greedy self-play seed 61810001 reached an exact-eligible state at turn 24 in 3.98s. The bag was empty and only two rack tiles remained (P0: U; P1: P), below the exact threshold of six. The public unseen multiset had one tile and exactly matched P1's rack, leaving **one feasible opponent rack multiset**. `game_from_public_view` reproduced the actual board, both racks, scores, and side to move; both actual and reconstructed states passed tile conservation. The public state had two legal root plays. The production Python exact solver returned `LITU`, score difference -146 for the root player, in four nodes (about 0.004s).

The initial preregistered value source was the production solver, not an independent oracle. The verification amendment added a same-seed replay against `mitsake/tests/test_endgame_oracle.py::oracle_choice`, an unpruned full-minimax implementation with its own cache. It independently returned `LITU` and -146; both move and value matched. The gap and correction are documented in `M-618_oracle_crosscheck_amendment.md`.

This falsifies H1 for the eligible exact-endgame path: with an empty bag, there is no hidden opponent-rack assignment left to fuse. This is expected from tile conservation but now verified on a reachable NWL23 state, not just inferred from code.

## Source-level horizon audit

- `endgame.public_view_exact_eligible` rejects every view with a nonempty bag. `game_from_public_view` also requires empty bag and `sum(unseen) == opponent_rack_size`, then rebuilds the opponent rack from that exact unseen multiset. `SearchAgent.choose` enters this exact path only under that eligibility condition (`mitsake/scrabble_engine/endgame.py:40-82`; `agents.py:1671`).
- The standard native depth-2 trial receives one fixed candidate play plus one sampled opponent rack (`search.rs:1607`). At ply 0 it generates the reply from that opponent rack; at ply 1 it generates the counter from the root player's own rack (`search.rs:1682-1687`, `1764`, `1919`). Root candidates are enumerated outside the trial and each candidate is scored over samples (`search.rs:5996`, `7027`); a candidate is not reselected separately for each hidden rack. The sampled rack may change the opponent's reply and therefore the public board; reacting to that observed reply is legal. The depth-2 root choice is therefore not the M617 per-determinization clairvoyant policy.
- This audit covers the standard fixed-root depth-2 path and the public exact-endgame entry condition. It does not exhaustively prove every opt-in extension, posterior policy, or hypothetical multi-ply search correct. In particular, no exact search with a nonempty bag is currently enabled by this endgame path; an information-set treatment would be required before adding such a search.

## Interpretation and next work

M617's toy counterexample remains a valid design warning, but it is not an evidenced current Mitsake weakness. M618 rules out the mechanism for the tested exact endgame and standard depth-2 root evaluation. Do not add information-set machinery to production on this evidence. Preserve the result as a constraint for future deeper-search designs and route the next substantive experiment to a different family under the diversity policy.

## Reproduction and artifacts

- Preregistration: `M-618_public_endgame_information_fixture_preregistration.md`.
- Runner: `mitsake/scripts/m618_public_endgame_information_fixture.py`.
- Command: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m618_public_endgame_information_fixture.py`.
- Result JSON: `M-618_public_endgame_information_fixture.json`.
- Runner SHA-256: `CD207E06A3FEFF23F3219C6E03A6F0298CA7BA86E52B2B903CEE4F08E2855979`.
- Result SHA-256: `65CDEFE38CC02185F5897A6C0CD54C801A117FCD05699662EBB32BAD6727FFF6`.
- Oracle amendment: `M-618_oracle_crosscheck_amendment.md`; runner `mitsake/scripts/m618_independent_oracle_crosscheck.py`; result `M-618_independent_oracle_crosscheck.json` (value/move exact match).
- Cross-check runner SHA-256: `AFADFB4C164E7904F1F7AB357051D34946440A147A4ECB584B57416F775E8F10`.
- Cross-check result SHA-256: `63F395F8E311A376CB290246D5DAF2C164060739C3A985706273E928FDD4C4D9`.
- M617 abstract fixture and source transfer: `M-617_strategy_fusion_fixture_results.md`, `M-616_post_disposition_research_slate.md`, RESEARCH_INDEX R-66.
