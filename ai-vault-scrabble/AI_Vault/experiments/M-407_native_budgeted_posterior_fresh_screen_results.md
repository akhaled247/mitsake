# M-407 native-budgeted posterior fresh screen

## Integrity

Both five-game NWL23 `macondo-simming` panels completed on paired seeds 20267130–20267134 with zero truncations. M-310 passed both arms:

- Control: 5/5 games, 56/56 unseen-multiset checks, zero exclusions/privacy violations.
- Treatment: 5/5 games, 59/59 unseen-multiset checks, zero exclusions/privacy violations.

No game was retried or replaced. Treatment used 48 successful posterior updates and 11 fallbacks (six budget expirations, five turns with no previous own play); 3,224 particles were processed. No hidden Macondo rack data entered the treatment or audit.

## Frozen screen results

| Metric | Control | Treatment |
| --- | ---: | ---: |
| W-D-L | 2-0-3 | 3-0-2 |
| Mean spread | -16.8 | +35.8 |
| Score rate | 0.40 | 0.60 |
| Full decision time per Mitsake search decision | 5,448.7ms | 4,804.7ms |
| Decision compute relative difference |  | -11.82% |
| Depth-2 cap hits | 29/56 (51.79%) | 27/59 (45.76%) |
| Full depth-2 trials | 40,161 | 40,490 |
| Depth-1 fallback trials | 9,711 | 7,222 |
| Deadline overrun count | 27 | 23 |
| Deadline overrun total | 33.96s | 25.38s |
| Posterior time | 0 | 11.84s |

Paired treatment-minus-control spreads were **[+11, +1, +30, +41, +180]**, mean **+52.6** with paired t 95% interval **[-37.9, +143.1]**. This interval is wide and not a strength claim.

## Advancement decision

The treatment passed the frozen non-crushing checks: mean spread > -40 and score rate > 0.15. Both M-310 audits and all game-completion checks passed. The compute-matching gate failed: treatment averaged 4,804.7ms versus 5,448.7ms per decision, an **11.82% reduction**, outside the allowed +/-5% band. The paired spread is therefore not eligible for interpretation as an equal-compute strength comparison. **M-407 is a no-go; do not run a confirm or guardrail on this result.** Seeds 20267130–20267134 are spent and must not be reused.

The lower treatment runtime is consistent with M-402's repeated observation that arm-level decision time differs despite the same deadline. M-406 exact-state timing suggests ordinary posterior computation itself is close to the unbounded path, while the native cutoff can remove a rare pathological overrun. The M-407 arm-level difference may reflect changed game trajectories and decision-position mix, fewer full-decision milliseconds, and fewer fallback trials per decision. These are possible explanations, not causal findings. No threshold or setting was changed after outcomes.

## Command-path note

The treatment invocation used the lexicon path spelling `..\\.\\mitsake\\lexicons\\nwl23.txt`; PowerShell resolves it to the same canonical file as the frozen `..\\mitsake\\lexicons\\nwl23.txt`. The panel recorded the expected NWL23 label and frozen lexicon SHA-256. This path spelling difference changed no input bytes or settings; it is retained here for complete execution provenance.

## Reproduction and artifacts

The exact frozen commands/settings and source hashes are in `M-407_implementation_freeze.json`. Raw panel JSON and public turn traces are under `bench-external/` and `traces/`; both M-310 reports are retained separately. `M-407_analysis_manifest.json` hashes the preregistration, freeze, implementation, panels, traces, and audits.

M-407 is an exploratory screen only. Its positive paired mean is inconclusive, compute matching failed, and no competitive-strength or promotion claim is made. Keep the new model opt-in; champion/default/EX-182 unchanged. Next unreserved seed pointer is 20267135.
