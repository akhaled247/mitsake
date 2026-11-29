# M851 results: information-set primitives passed Tier 1

**Result: necessary primitive gate passed; no Scrabble transfer or strength claim.** The corrected frozen test suite exited 0 under the 30-second watchdog (1.10 seconds supervisor elapsed); 12 test cases passed. Attempt 01 failed before process creation because Windows could not resolve a relative interpreter path. No test ran then; source freeze v03 uses the verified absolute path.

Tests verified that hidden rack/bag partitions with the same public unseen pool share an identical information-state key and node, while changes to observed fields create distinct keys. Placed blanks remain distinct. The without-replacement sampler conserved public tile multiplicities and replayed with a fixed PRNG. UCB selected every action before exploitation and shared statistics updated correctly. The node table rejected conflicting legal-action lists for the same key.

The prototype uses synthetic `PublicView` objects. It does not execute game transitions, search a reachable state, compare against determinization, or demonstrate strategy-fusion reduction in Scrabble. The next study must independently capture fresh local roots and verify actual information sets; this Tier-1 result alone does not authorize engine integration.

No NWL23, Macondo, official seeds, cloud, strength panel, champion change, or default change. Source freeze: `M-851_source_freeze_v03.json`; test output: `M-851_children/tier1_attempt02/stdout.log`; implementation: `mitsake/scrabble_engine/m851_information_set.py`; focused tests: `mitsake/tests/test_m851_information_set.py`.
