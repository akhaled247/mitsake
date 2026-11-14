# M-367: full-legal shared-root diagnostic — results

## Disposition

The preregistered candidate-coverage gate **failed**. Full-legal root candidates reached a complete depth-1 iteration or better on 11/12 eligible states, and improved natural exact-best coverage from 90% for the top-eight shortlist to 100% across the full legal list among exactly solved roots. This did not translate into the required move-quality gain: on 10 paired exact-evaluable states, mean treatment-minus-control regret was `-0.2` points (10,000 game-cluster bootstrap, seed `3670001`, 95% CI `[-0.6, 0.0]`). The mean gain was below the preregistered 2-point threshold and the CI upper endpoint was not below zero. Do not continue the full-legal candidate-coverage mechanism as tested.

## Collection and integrity

- Seeds `20266399-20266438`, 40 serial games, exact M-357 `macondo-simming` baseline; all games completed before the four-hour cap.
- M-310 passed 40/40 games, 470/470 unseen-multiset checks, and zero privacy violations. There were 949 trace rows, including 479 Macondo rows.
- The observation panel is diagnostic only. It had 16 wins, 24 losses, score rate `0.40`, and mean spread `-27.15` (95% t interval `[-55.69, 1.39]`); this is not a strength confirmation and does not alter the champion.
- There were 12 eligible empty-bag states: five with seven combined rack tiles and seven with eight.

## Frozen comparison and findings

Control used the top eight immediate-score plays plus the observed action; treatment used every legal play in immediate-score/tie order. Both used shared-root alpha-beta to max depth four under the same per-position budget (`control candidate count × 250 ms`, capped at 2,250 ms). No exact-best action was injected.

- 10/12 positions had paired exact regret; two root solves hit the 60-second limit.
- Mean control regret was `0.2`; mean treatment regret was `0.0`; paired difference was `-0.2`.
- Full-legal selected a move with score rank 26 in the one position where the top-eight root omitted the exact best move; both choices nevertheless had zero regret except the control's 2-point regret in that position. This is a useful coverage example, not evidence of a general gain.
- The control reached depth four in all 11 non-pass states. Full-legal depth counts were 5 at depth two, 3 at depth three, 1 at depth four, and 2 at depth one. The remaining eligible state had no legal play; pass was its sole action and is retained as a forced-pass pair when exactly solvable.
- Treatment p95 wall time was `2,250.7 ms`, with p95 wall/budget ratio `1.001`, below the 1.10 limit. Mean treatment depth was lower than control, consistent with candidate breadth consuming the fixed clock.
- Seven-tile paired mean regret difference was `0.0` (4 paired states); eight-tile difference was `-0.333` (6 paired states). These strata are descriptive only.

The evidence supports a depth-versus-breadth tradeoff. Broadening the root found an exact-best move missed by the static top eight, but a direct full-list search reduced depth and did not meet the quality gate. The next preregistered mechanism screens all legal moves at depth one, then deepens only the eight best screening values under the same clock. It uses a fresh observation block; no M-367 positions were used to tune that candidate.

## Implementation and deviations

The analysis script explicitly verifies the opponent, every trace agent/seat assignment, M-310 integrity, public unseen counts, and legal identity/score of the observed move. A position with no legal play is represented as a forced pass for both arms; its regret is zero if the exact root solve completes. Two initial analysis invocations stopped on implementation edge cases (exact-action key encoding and forced-pass handling) before producing a report. The corrected script was rerun on the unchanged registered cohort. Those aborted invocations did not alter positions, candidate order, clocks, or thresholds.

## Artifacts and reproduction

- Preregistration: [M-367 corrected full-legal shared-root preregistration](M-367_corrected_full_legal_shared_root_preregistration.md)
- Panel: `bench-external/M-367_full_legal_observation_20266399_40games.json`
- Trace: `traces/M-367_full_legal_observation_20266399.jsonl`
- Integrity: `M-367_live_integrity.json`
- Raw comparison: `M-367_full_legal_shared_root.json`
- Analysis: `mitsake/scripts/m367_full_legal_shared_root.py`
- Analysis script SHA-256: `018b2f23b29326db23767d506c9ecc993a5188cb78ba6428584510442308700e`
- Trace SHA-256: `ec8e31526c6c58b617e344fd30ab334b8b16451775010730fbeb4b7b6f287509`
- Panel SHA-256: `ed7ed2438436f0e851c62e06ea56cc6de102f19dae5c1c3d9e0c922f9e24ab35`
- Integrity SHA-256: `5dd14749d884fb23327da1aef4142351872d0664360cbf9a4b2d6f4073f10107`

Run from `mitsake/`:

```powershell
..\.venv\Scripts\python.exe scripts\m367_full_legal_shared_root.py --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-367_full_legal_observation_20266399.jsonl --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-367_full_legal_observation_20266399_40games.json --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-367_live_integrity.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-367_full_legal_shared_root.json --wall-cap-seconds 7200
```

No strength panel, default, production route, exact threshold, champion, rung status, or EX-182 artifact changed. M-301 remains sealed.
