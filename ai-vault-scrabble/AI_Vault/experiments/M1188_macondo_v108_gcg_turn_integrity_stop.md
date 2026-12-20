# M1188 Macondo v1.0.8 GCG turn diagnostic integrity stop

M1188 stopped at the first actor-order assertion, as preregistered. The public-only diagnostic shows the failing temporary GCG contained two moves, `p2: 8D VERSUS +26 26` followed by `p1: F6 BU.GEE +17 17`, while the external call was assigned to engine player 0. Player-name tags were not captured, so this does not yet identify the mapping error or establish whether the GCG was truncated. No outcomes were analyzed. Development seed `118500602` is retired for this diagnostic; no official seed was used.

Evidence: `.tools/macondo-v1.0.8/m1188-diagnostic/public-turn-diagnostic.jsonl` and `M1188_macondo_v108_gcg_turn_diagnostic_preregistration.md`. Next capture GCG player-name tags and expected custom seat (without rack strings) on a fresh seedless diagnostic.
