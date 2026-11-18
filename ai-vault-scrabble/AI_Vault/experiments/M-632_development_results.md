# M632 development result: phase-conditioned Macondo action model

**Status:** registered validation advancement passed; independent confirmation is authorized. Action-prediction evidence only. No strength, default, champion, or EX-182 inference.

## Frozen cohort and integrity

Forty fresh Macondo v0.13.9 `SIMMING_BOT` games on seeds 20270803-20270842 completed in 1,203.39 seconds. The first 20 games (20270803-20270822) were used for training; the disjoint 20 games (20270823-20270842) were held out. Before fitting, all 35 frozen inputs, the imported native binary, panel/turn artifacts, interpreter, and collection manifest hashes passed. All 40 games were terminal; every Macondo play replayed uniquely from its true acting rack; exchanges and terminal settlements were checked; tile conservation and search-rack isolation passed.

Training supplied 177 high-bag plays and 62 low-bag plays across all 20 game groups. The frozen grid selected **T=6 for bag count >=10** and **T=4 for bag count <10**. No validation outcomes were used in this selection.

## Held-out validation

| Measure | Result |
|---|---:|
| Validation games | 20 |
| High-bag legal plays / games | 181 / 20 |
| Low-bag legal plays / games | 64 / 20 |
| Phase model minus fixed T4 log likelihood | **+0.1495 nats/play** |
| Game-cluster bootstrap 95% interval | **[+0.0137, +0.3067]** |
| Registered mean >=+0.02 and lower endpoint >0 | **Pass** |

The phase model improves held-out action prediction on this cohort under the frozen criteria. The interval does not meet the stronger independent-confirmation lower-bound requirement of +0.05; confirmation remains necessary. The 40-game validation result is not a general-strength claim and is specific to the pinned Macondo version, helper context, and generated state distribution.

## Descriptive action support

A separate preregistered secondary diagnostic reports coverage of observed Macondo actions by the top K static-equity moves and the T4 probability mass they contain. This diagnostic does not select or tune the phase map and does not affect advancement.

| K | Observed-action coverage | Mean T4 softmax mass |
|---:|---:|---:|
| 4 | 49.0% | 62.7% |
| 8 | 60.5% | 72.5% |
| 16 | 71.5% | 81.0% |

The measured long tail reinforces the limitation documented in M570: a small top-K reply set does not preserve all observed action support. This is descriptive evidence only.

## Confirmation

The fresh confirmation block 20270843-20270862 is conditionally reserved and now authorized by the development gate. Freeze the selected map T6/T4 and all existing criteria unchanged. Independent confirmation requires at least 15 complete games, 200 plays, 50 plays in each phase, mean gain >=+0.02 nats/play, and a game-cluster 95% lower endpoint >+0.05. A miss is inconclusive unless the upper endpoint is <=0 with integrity and support gates passed. No retuning or replacement games.

## Artifacts

- Development freeze: `M-632_development_freeze.json`, SHA-256 `ff05f7fe640276b9e49e9e6975c0b529a31673695954b076d08a79fad6d8002e`.
- Collection manifest: `M-632_development_collection_manifest.json`, SHA-256 `2164c10a5054c466cc6f3b69b1cfd86afbf191718ba2c4a5f89d665f85d3c311`.
- Panel SHA-256 `7c087c156a0eae08437137f6a975e255689eeddf1bbb6b1a6fb379faaf6df7e3`.
- Turn stream SHA-256 `096a3900d982d1d2125e0cb121252039b73f0838236de6d184c9f9258f307243`.
- Analysis and integrity audit JSON preserve the complete per-game bootstrap values, selected map, phase coverage, and frozen-input verification.
- Top-K diagnostic: `M-632_development_support_diagnostic.json`.
