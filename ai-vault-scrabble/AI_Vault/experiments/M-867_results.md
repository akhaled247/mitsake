# M867 results: policy-population source coverage

**Preregistered coverage gate failed.** This is local source-distribution evidence only; no QD root-value experiment or competitive-strength test ran.

- Source freeze v03: all 20 frozen hashes verified. Corrected seed-collision audit found no official or prior registry overlap.
- Focused suite: 6 passed in 1.282 seconds.
- Runner: 256/256 registered games completed in 639.581 seconds under the 900-second cap; 128 control GG and 128 treatment games, with 32 games in each treatment profile. Source rows passed independent schema/count/profile checks.
- Eligible roots: treatment 10/128 (7.81%); control 9/128 (7.03%). Paired outcomes: both eligible 5, treatment only 5, control only 4, neither 114.
- Descriptor union: four cells in each arm; the two unions were identical.
- Cells represented in both even- and odd-seed subsets: control 2, treatment 1 (difference -1). The treatment gate required at least 4 and at least 2 more than control; it failed.
- Treatment profile eligible counts (GG, GH, HG, HH): 5, 1, 3, 1. Only profile GG had a parity-common cell; no profile added a descriptor outside the control union.
- Durable event rows contain only seed, arm/profile, completion, eligibility, descriptor, and turn index. No board/rack/history/action/value was saved.

Interpretation: this fixed four-profile population did not broaden the measured descriptor support at equal game counts. It slightly increased the eligible-root rate but reduced parity-common coverage. This rejects the registered source-population treatment for this specific policy set/budget; it does not prove every diverse policy population is ineffective or adjudicate M865's QD hypothesis. Do not add policies, increase seeds, or replay. Retire 8661001-8661128. Champion/defaults remain unchanged; no strength inference.

Reproduction: run the six focused tests and then the frozen one-shot runner from repository root with `SCRABBLE_ENGINE=python` and `SCRABBLE_NATIVE=0`, using Python 3.13.14. See the source freeze and raw `.jsonl`/`.json` artifacts under `children/M-867/`.

## Descriptor audit note

The descriptor's occupancy component is invariant for M865/M867 eligible states under tile conservation, and the world-count component is invariant in the bag-1 stratum; at most nine descriptor cells are feasible overall. M867's gate (4 common cells and +2 versus control) was nevertheless below this bound and therefore attainable. Its failed comparison remains valid for the frozen four-profile population and budget. This does not make M867 evidence about the invalid M865 gate or general source coverage.
