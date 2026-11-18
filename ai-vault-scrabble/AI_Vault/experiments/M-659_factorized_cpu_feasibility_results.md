# M659 factorized CPU feasibility results

**Disposition: PASS for the preregistered feasibility gate only.** This permits a separately preregistered learning/strength study. It is not evidence of model quality, playing strength, or promotion eligibility.

## Frozen protocol and artifacts

The preregistration is `M-659_factorized_cpu_feasibility_preregistration.md`. The corrected final run uses freeze v9 and raw result `M-659_factorized_cpu_results_v9.json`; v3-v7 are retained diagnostics, not pooled. Freeze v9 hashes the factorized model and runner, M657 feature builder, NWL23 lexicon, native bridge/Rust move generator and compiled extension, preregistration, and amendments.

The probe used synthetic in-memory NWL23 Greedy-vs-Greedy positions from local fixture IDs 65900001-65900008, sampled only at active plies 0, 5, 10, 15, 20, 25, 30, and 35. It produced 41 positions across all eight games (games ended between 20 and 26 plies). The complete play set came from the existing Rust enumerator, plus every legal exchange and pass. At each fixture, the Rust play identities and scores exactly matched Python generation. No Macondo pilot logs, game outcomes, training data, external benchmark seeds, or match results were read.

The model has 160,951 parameters. It encodes the public root once and scores the complete legal action list; its scalar action value is W-logit minus L-logit from a three-class head. CPU inference used one intra-op/inter-op thread, five warmups and 30 timed repetitions per position. Rust trie initialization was treated as setup; native bridge calls, move conversion, root feature extraction, and action feature construction were included in the decision path.

## Results

| Gate | Observed | Criterion | Disposition |
| --- | ---: | ---: | --- |
| Valid positions / games | 41 / 8 | >=32 / >=6 | Pass |
| Complete action support | Exact Python/Rust play-set parity on all 41; exchanges and pass included | All legal actions, no truncation | Pass |
| Output | One finite scalar per action; repeated outputs bit-identical | Shape, finite, deterministic | Pass |
| Full state-to-action p95 | 139.14 ms | <=250 ms | Pass |
| Full state-to-action maximum | 210.84 ms | <=500 ms | Pass |
| Peak process working set | 584,089,600 bytes | <=1 GiB | Pass |
| Parameters | 160,951 | <=1.5M | Pass |
| Runtime | Complete, well within 1,800-second cap | <=1,800 s | Pass |

Full-path p50 was 30.51 ms; inference-only p50/p95/max were 6.19/18.85/35.64 ms. Stage p50/p95/max: root features 2.62/3.85/4.12 ms; native move generation 16.29/67.18/95.86 ms; candidate features 2.69/21.71/48.54 ms. All 41 complete paths remained under the registered 500 ms maximum.

The prior Python-generator run failed latency (v5 p95/max 337.5/641.1 ms). Stage timing attributed most of that cost to Python move generation; the existing Rust generator cut the measured end-to-end p95 below the frozen gate without changing support. The initial v3 fixture run and v7 RSS field issue are documented in the amendment and preserved as invalid diagnostics; neither contributes to this disposition.

## Interpretation and next action

This establishes that the factorized architecture can score complete legal action sets within this one-worker CPU budget when paired with Mitsake's native generator. It does not establish useful learned rankings. The next stage must preregister a supervised objective, game-grouped train/validation/test allocation, streaming loader, model adequacy and early-stop rules, and an opt-in direct Macondo strength court that charges the full inference path to a frozen per-decision budget. M658 pilot logs may be assigned to training only; they cannot serve as validation or test. No external seed block is reserved here. Champion, production defaults, and EX-182 remain unchanged.
