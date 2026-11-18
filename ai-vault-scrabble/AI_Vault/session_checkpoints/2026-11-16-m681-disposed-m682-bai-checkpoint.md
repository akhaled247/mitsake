# M681 disposed; M682 continuation checkpoint

**Date:** 2026-11-16  
**Workspace:** C:\GitHub\scrabble  
**Active continuation:** Preregister M682 BAI-style root allocation after deriving reward bounds and testing interval coverage.

## M681 state

- Tier 1 passed: mitsake/.venv/Scripts/python.exe -m pytest tests/test_m681_root_policy.py tests/test_m675_information_set.py -q (9 passed).
- M681 implementation is isolated in mitsake/scrabble_engine/m681_root_policy.py and m681_oracle.py; no production agent/default wiring.
- Implementation freeze embedded digest: c5e5f25b92864b31571a8062ce7c013607a62f36c0f8ca7c36d2f0f09ce2e298; freeze-file SHA-256: d6646e30a8e650a48338234e8f7a07b7e4283d897508c870cb989f2da7e5be64.
- Local collection seeds 6810201-6810240 produced 37 eligible public roots (18 dev, 19 heldout). No opponent rack or bag order was serialized.
- Cohort freeze SHA-256: af473e516d2b6a71716c145b93b851110fea8959ef0959b67baecde4348d1da5; cohort SHA-256: bff833850c2daf1e4ee8ec29938e2430bcfbc1c75e7f078b7af21a7d60be4187.
- Every one of the ten selected development treatment trees hit the 60-second cap; zero exact values. No baselines or cohort oracle checks ran. Development run SHA-256: 0fecb7fc2dd6f57cf0eaa89f113426c5993fdde209e992012656b2cafabb7934.
- Development analysis freeze embedded digest: b88374699574ed841fd6810f82cdb818c86f4f7176c14f3809fb840e4cfce369.
- Heldout policy values remain unopened. Do not use M681 roots or seeds for tuning/replacement. All M681 local seeds are retired. No Macondo seeds consumed; next fresh Macondo seed 20296418.
- Disposition: experiments/M-681_disposition.md. Three-family slate: experiments/M-681_post_disposition_research_slate.md.

## Interpretation

M681 is a search feasibility failure; the strategic hypothesis is unadjudicated. The likely cost is repeated full-width evaluation of each root action, but the frozen runner failed to preserve expansion counts at timeouts, so the cause is not verified. Do not repeat the full-width procedure unchanged.

## M682 selected direction

Primary family: Compute allocation, distinct from M681 Search structure. Test a BAI-style confidence-bound allocator on a frozen root action set against equal per-action sampling. Use exact one-response terminal-spread values as the oracle and compare fixed-budget regret. The post-M681 slate records alternatives in Opponent action/reply policy and Evaluation/utility.

External research already recorded in the slate:

- Kaufmann & Koolen, NeurIPS 2017 BAI-MCTS: root confidence intervals summarize deeper stochastic outcomes; https://proceedings.neurips.cc/paper/2017/hash/a6d259bfbfa2062843ef543e21d7ec8e-Abstract.html
- Silver & Veness, NeurIPS 2010 POMCP: particle belief update plus online Monte Carlo planning; https://proceedings.neurips.cc/paper/2010/hash/edfbe1afcf9246bb0d40eb4d8027d90f-Abstract.html
- Macondo implementation notes: https://domino14.github.io/macondo/howitworks.html

Before M682 preregistration or seed use:

1. Prove a finite universal reward bound for one root play plus one GreedyAgent response, including Scrabble premiums, WESPA terminal adjustment, and score-spread centering.
2. Specify the fixed candidate set, budget units, random scenario construction, common-random-number semantics, BAI allocation rule, and equal-allocation baseline.
3. Test interval coverage and best-arm regret on deterministic bounded trees, then verify exact Scrabble action legality and physical-tile-index one-response oracle parity.
4. Freeze the protocol, source, native extension, NWL23 lexicon, leave table, and fresh local seeds before collecting any M682 roots or policy values.
5. Keep heldout roots and oracle outcomes unopened until the development analysis freeze.

M674 tested a different uncertainty-directed racing proxy and had adverse evidence against that registered rule. Do not reuse its code, thresholds, or outcomes. Do not reuse M675/M680 data or open the sealed M680 partial turn stream.
