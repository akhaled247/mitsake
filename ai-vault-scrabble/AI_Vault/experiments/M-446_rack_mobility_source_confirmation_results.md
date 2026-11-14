# M446 result: rack-mobility source confirmation

## Outcome

All 90 games completed in 810.537 seconds. Mobility completed 30 games in 583.146 seconds, within its 900-second cap.

| Policy | Qualifying groups | Exact-eligible rows | High-branch rows | Maximum slate |
|---|---:|---:|---:|---:|
| Greedy | 4/30 | 47 | 4 | 23 |
| Static equity | 11/30 | 53 | 13 | 24 |
| Rack mobility | 20/30 | 104 | 47 | 24 |

## Frozen paired tests

Against greedy, mobility-only / greedy-only groups were 17/1; the one-sided exact McNemar p-value was 0.0000725 and Holm-adjusted p was 0.000145. Against equity, the counts were 14/5; p and Holm-adjusted p were 0.03178. Both comparisons pass the familywise 0.05 gate, and mobility exceeds the 12/30 group-yield floor. The registered source-confirmation gate passes.

## Interpretation and next step

The result confirms that this specific count-only mobility controller produces more naturally reached high-branch bag-empty endgame groups than these two controls in this source-generation setting. It does not measure action quality or general playing strength. The audit read only public per-game counts; no actions, move values, game outcomes, validation/test data, or M431 statistics were opened.

The next experiment is a fresh M431 public-state cohort under mobility self-play, with five training and fifteen validation games. Audit the public eligibility stratum first; open validation move-regret fields only if at least five validation game groups qualify. Keep M431 opt-in/default-off pending that separate evaluation.

## Artifacts

See the preregistration, 65-input implementation freeze, three policy traces/manifests, collection checkpoint, and `M-446_public_audit.json`.
