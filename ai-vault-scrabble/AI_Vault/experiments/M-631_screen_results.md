# M631 screen results

**Status:** complete, integrity passed, registered screen gates passed; conditional confirmation authorized. This is a five-pair descriptive screen, not independent strength confirmation.

## Integrity and runtime

Seeds 20270788-20270792 completed in both arms. All five games per arm were terminal, paired seed coverage and court fields matched, private-rack telemetry was absent, and all frozen/artifact hashes passed. The output-isolated collector completed in 1,080.96 seconds under the 7,200-second combined cap using the frozen 12-second helper timeout.

## Frozen screen summary

| Metric | Spread control | Margin-tail treatment |
|---|---:|---:|
| W-D-L | 3-0-2 | 4-0-1 |
| Score rate | 0.60 | 0.80 |
| Mean spread | +96.6 | +114.2 |
| Mean spread 95% t interval | [-85.38, +278.58] | [-44.38, +272.78] |
| Mean full trials / decision | 771.09 | 764.41 |
| Mean search ms / decision | 6,680.44 | 6,534.52 |

Treatment-minus-control paired spread was **+17.6**, with 95% paired t CI **[-158.43, +193.63]**. The interval is wide and the screen does not establish a strength gain.

Treatment selected the preregistered tail on **28/28 clear lead/deficit decisions (100%)**: lower tail 23, upper tail 5, mean-fallback 0. There were 38 parity decisions. Relative compute differences were 0.87% in completed trials and 2.18% in mean search time, within the 5% gate.

All frozen screen continuation gates passed: treatment mean spread > -40, score rate > .15, tail activation >=50%, and compute matching <=5%. Per preregistration, proceed to the fresh 10-pair confirmation without changing source, formula, settings, seeds, or criteria. No default, champion, or official EX-182 change.

## Artifacts

See `M-631_screen_freeze.json`, `M-631_screen_collection_manifest.json`, `M-631_screen_analysis.json`, and the six `bench-external/M-631_screen_*` arm artifacts. Analysis ran only after both arms and integrity checks completed. Confirmation seeds 20270793-20270802 were not opened before this screen analysis and remain reserved for the conditional stage.
