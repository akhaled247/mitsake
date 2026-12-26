# M1353 complete-round depth-two checkpoint — results

The preregistered selector retained only all-root rounds with one full depth-two value per root. It did not improve the independent terminal outcome on the selected roots.

| Source mode | Roots | Changed actions | Committed rounds (sum) | Changed-root paired terminal games | All-root MP delta | 95% seed-cluster CI | All-root spread delta |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `equity_score_union` | 16 | 3 | 105 | 36 | -0.0417 | [-0.1042, 0.0000] | -12.91 |
| `equity4_score8_capfill` | 16 | 0 | 982 | 0 | 0.0000 | [0.0000, 0.0000] | 0.00 |

All 18 changed-root world pairs (six per changed root) completed and independently replayed. Four pairs changed from current wins to checkpoint losses; 14 were ties, and none favored the checkpoint. The 3/16 union activation minimum passed, but the preregistered advancement requirement of positive all-root match points with a 95% cluster-bootstrap lower bound above zero failed. Capfill produced no action changes.

The screen preserved actual call counts and fallback counts separately. Native full/fallback totals were 1,986/9 current vs 2,029/8 checkpoint for union, and 8,983/16 current vs 8,733/16 checkpoint for capfill. Actual visits (full plus fallback) are preserved per root in the screen artifact. The treatment gate remains closed: no external panel and no default change.

Integrity: 18 unique mode/root/world progress cells, all replay markers passed; all-root denominators retained 16 seed clusters per mode, with unchanged roots set to exact zero. Independent analysis reproduced paired deltas from per-world arms. No official match seeds were used.

Evidence: `M1353_screen.json`, `M1353_terminal.json`, `M1353_terminal_progress.jsonl`, and `M1353_reproducibility_manifest.json`. Exact candidate source diff is retained in `M1353_candidate_implementation.patch`. The checkpoint implementation was removed from the playing tree after the negative local-value result.

