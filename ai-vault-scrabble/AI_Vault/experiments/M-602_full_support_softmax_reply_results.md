# M602 results: full-support equity-softmax reply screen

**Disposition:** integrity passed; preregistered harmfulness boundary triggered. Retire this exact full-support T4 reply-policy candidate. No general strength inference, pooling, or default/champion change.

## Frozen test and integrity

M602 compared unchanged depth-2 union search with max-score replies against the same search sampling all legal opponent plays proportional to `exp(static_equity/4)`. It used five fresh paired NWL23 seeds (20270328–20270332), Macondo v0.13.9 `SIMMING_BOT`, EX-182 settings, a 24-second helper timeout, one thread, and no retries. Both arms completed in 561.51 seconds. The frozen analyzer reported **INTEGRITY PASS**; all 75 frozen files matched, all ten games were terminal, and there was no truncation or helper/court failure. See the integrity audit, implementation freeze, raw panel JSON/JSONL/logs, and `M-602_results.json`.

## Preregistered screen outcome

Treatment-minus-control paired spreads were -86, -14, -30, -58, and -44 on seeds 20270328–20270332. Mean delta was **-46.4**, with five of five paired losses. This crosses the preregistered harmfulness stop (all five losses and mean at most -40). The five-pair screen is descriptive, not a general strength estimate; it is sufficient to stop further evaluation of this unchanged policy. Control was 2-0-3 with mean spread +12.6; treatment was 1-0-4 with mean -33.8. Their individual intervals are wide and are not used for a superiority claim.

## Cost and diagnosis

Both arms made 63 search decisions. Treatment completed 68.49 full depth-2 trials per decision versus 113.89 for control, while mean rollout time rose from 910.0ms to 1822.6ms per decision. Mean native-call time rose from 846.7ms to 1406.0ms; maximum full-decision wall time was 20.67s versus 2.28s. Exact-endgame work also grew: 749,488 nodes / 23.64s across six treatment solves versus 23,860 nodes / 1.29s across five control solves. Full reply generation/scoring imposed substantial overhead and changed downstream search/endgame work; it did not buy a favorable screen outcome.

Tests establish that the sampler can draw from full legal-play support with seeded determinism and preserve no-play behavior. They do not establish that T4 equity-softmax is a calibrated conditional reply distribution inside hypothetical depth-2 states. M565's observed-game likelihood result motivated the policy but does not validate this transfer. This screen rejects this candidate as a useful engine policy, not all opponent modeling or belief-state search.

## Reproduction and next step

Reproduce integrity and summary with:

```powershell
& .\mitsake\.venv\Scripts\python.exe mitsake/scripts/m602_full_support_reply_analysis.py
```

Do not rerun the same candidate on new seeds. Next use controlled legal reply sets and matched hypothetical racks to compare max-score, full-support T4, and a lower-cost/calibrated alternative; measure reply generation/evaluation, root action ranking, and endgame solver work before any new strength panel. A new policy needs a new preregistration and fresh seeds.
