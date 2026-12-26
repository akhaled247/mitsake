# M1354 support versus capfill — results

The factorial screen used 16 fresh max-score self-play public roots. All four arms finished every root within 2,050 ms; 64 native decisions were recorded. Mean full depth-two calls / elapsed wall ms:

| Arm | Full calls/root | Wall ms/root |
| --- | ---: | ---: |
| Union support, uniform | 106.1 | 915.0 |
| Union support, capfill | 180.5 | 1,187.7 |
| 4-equity/8-score support, uniform | 65.3 | 622.6 |
| 4-equity/8-score support, capfill | 193.9 | 1,187.9 |

Pairwise action changes: allocator 2/16 under union support and 3/16 under 4+8 support; support 2/16 under uniform and 2/16 under capfill; full package 1/16. Only score8 allocator activation met the preregistered 3-root threshold.

The preregistered deterministic replay used one of those changed roots. Score8 uniform reproduced action, full/fallback counts, visits, and candidate IDs exactly. Score8 capfill reproduced the action and support but used 281 rather than 280 full calls, moving one visit from root 7 to root 6 at the same 1,200 ms cap. Exact counter parity failed, so the allocator factor does not advance to terminal evaluation. No thresholds were relaxed and no outcome/strength inference was made.

Evidence: `M1354_support_capfill_factorial.json`, `M1354_allocator_replay.json`, and the preregistration.
