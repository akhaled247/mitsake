# M1060 closeout — E4+S8 budget96 local self play

**Disposition: local exploratory signal; no promotion or default change.** After the M1059 import-only failure retired seeds 20301517-20301521, this fresh one-shot attempt used seeds 20301522-20301526. The current runnable native `equity4_score8_budget96` package was compared directly with the production champion in five two-game seat-swapped NWL23 self-play clusters. All 10 games completed legally with exact seed/seat coverage; progress was flushed after every completed game. M1038 remained held and untouched.

| Measure | M1060 result |
| --- | ---: |
| Candidate W/D/L | 9 / 0 / 1 |
| Candidate W/D points | 9/10 (90%) |
| Candidate mean spread | +55.1 points/game |
| Seat-swapped cluster spreads | +80, +134, +3, +166, +168 |
| Candidate decision wall | 62.739 s total; 6.274 s/game mean |
| Champion decision wall | 8.835 s total; 0.884 s/game mean |
| Candidate/champion realized search wall ratio | 7.10 |
| Candidate depth-2 work | 10,520 full trials; 46 fallback trials; 3 cap hits |
| Whole-game wall | 71.607 s total |

Both agents had the same maximum available 1,200 ms per decision; this cap is meaningful for depth-2 rollout and is not expected to bind champion depth 1. Actual per-side clocks show the candidate used substantially more compute. The local sample is small and descriptive; it provides no Macondo ladder, general strength, or adoption claim.

One game was a candidate loss (seed 20301524, candidate second, spread -143); its seat-swapped companion was +146. The frozen runner recorded complete scores, clocks, and work but not per-move histories or public views. Therefore the loss cannot be traced to a decision mechanism, and no engine quality change is justified from these records. Next: if continuing with direct self play, preregister a fresh local screen whose durable trace retains legal pre-move public views and actions so costly losses can be replayed, then base one scoped engine intervention on an actual discrepancy. Do not reuse M1060 seeds.

Evidence: `M-1060_e4s8_budget96_local_selfplay_preregistration.md`, `M-1060_source_freeze.json`, `M-1060_progress.jsonl`, `M-1060_profile.json`, `mitsake/scripts/m1060_budget96_local_selfplay.py`. The initial import failure remains separately recorded in `M-1059_closeout.md` and its preregistration/freeze. Focused native activation tests passed before games; corrected runner freeze verification and bytecode compilation passed before invocation.
