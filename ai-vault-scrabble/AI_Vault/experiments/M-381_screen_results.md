# M-381 screen results — compute and exact-call gates failed

## Protocol disposition

The preregistered five paired games completed on seeds `20266794-20266798` with no truncations. Both M-310 audits passed: control checked 64/64 unseen multisets and treatment 58/58; neither had exclusions or privacy violations. The screen is **NO-GO** because treatment missed two frozen gates. Do not run the conditional confirm on `20266799-20266818`; retire that block unused.

The M-381 analyzer rejected the treatment panel at seed `20266798`, eligible decision 3: it requested 144 calls but completed 143, recorded one depth-1 fallback, and hit the 6,000 ms cap. The other 57 treatment eligible decisions met the exact call schedule. Control passed all 57 eligible decisions at 96/96 calls with `[8]*12` visits and no cap/fallback.

## Screen diagnostics

| Seed | Control spread | Treatment spread | Delta |
|---:|---:|---:|---:|
| 20266794 | -76 | -248 | -172 |
| 20266795 | -121 | +59 | +180 |
| 20266796 | -151 | -39 | +112 |
| 20266797 | +39 | -70 | -109 |
| 20266798 | +187 | -9 | -196 |
| **Mean** | **-24.4** | **-61.4** | **-37.0** |

The paired spread mean clears the screen continuation threshold `>-40`, but that condition is insufficient by itself. Treatment cap-hit fraction was 0.0172 versus 0 for control (gap 0.0172, within its 0.05 limit). The originally registered arithmetic was:

- Control: 878.346 ms search + 767.027 ms root generation = 1,645.373 ms/decision.
- Treatment: 1,182.507 ms search + 1,134.816 ms root generation = 2,317.323 ms/decision.
- Treatment/control ratio: **1.408**, numerically outside `[0.90, 1.10]`.

The paired seeds had identical seat assignments. A source audit during M-382 found that `mean_search_ms_per_decision` is based on `stats.rollout_elapsed_ms`, the full `_choose_impl` decision wall time, while `mean_root_gen_ms_per_decision` is based on `root_gen_seconds`, which the Python bridge measures around the entire PyO3 depth-2 search call. The latter includes root generation, ranking, rollouts, and conversion. These intervals overlap, so adding them double-counts substantial native work. The registered 1.408 ratio is invalid and is not an independent search-plus-root-generation estimate.

The per-decision full-wall-time ratio alone was `1,182.507 / 878.346 = 1.346`, also outside `[0.90,1.10]`; this is a post-hoc corrected interpretation of the same frozen counters, not a replacement gate. Whole-panel wall time was 435.259 seconds control and 519.347 seconds treatment (ratio 1.193), including Macondo and harness work. Both indicate the treatment arm used more time, but the registered gate itself was flawed. In addition, the treatment exact-call gate independently failed at one capped decision. Thus the experiment provides no valid equal-compute strength comparison, and its five-game spread is not strength evidence.

## Interpretation

M-381 is an **evaluation-design no-go**: one cap event invalidated exact-work parity, and source review found that the registered compute metric double-counted root generation. The post-hoc total-decision counter was also outside the target band. The mechanism's strategic effect at matched compute remains unanswered; do not infer harm or improvement from the observed `-37.0` screen mean.

M-382's identical-state diagnostic found valid median full-decision ratios 1.031 for paired96/uniform96 and 1.450 for paired144/uniform96. Both stage counters were invalid: `rollout_ms` duplicated full decision wall time, and `root_gen_ms` measured the entire PyO3 call. These data indicate the extra 48 calls increased same-state decision time; the between-panel full-decision ratio was 1.346. See the M-382 analysis for limits. Do not reuse M-381 outcomes to tune moves or thresholds.

## Artifacts

- Protocol and implementation freeze: `M-381_elapsed_compute_matched_paired_sequential_preregistration.md`, `.json`, and `M-381_implementation_freeze.json`.
- Control panel/trace: `bench-external/M-381_screen_control_20266794_5games.json`, `traces/M-381_screen_control_20266794.jsonl`.
- Treatment panel/trace: `bench-external/M-381_screen_treatment_20266794_5games.json`, `traces/M-381_screen_treatment_20266794.jsonl`.
- M-310 audits: `M-310_live_data_audit_20266794_M381_screen_control.json` and `_treatment.json`.
- Frozen analyzer gate rejection: `M-381_screen_pair_analysis_error.txt`.
- Next fresh seed after retiring the unused confirm block: `20266819`.

No confirm ran. No champion, default, EX-182, or promotion state changed.
