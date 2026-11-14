# M-365: deeper shared-root endgame iterations — results

## Disposition

The preregistered development continuation gate failed on the M-360 development set. Eleven of 12 positions completed a root iteration deeper than four (nine reached depth six, two depth five); one stopped at depth four. Yet every depth-six-capped search selected the same action as M-364's depth-four search. Exact regret was unchanged in all 12 positions: mean delta 0.0, development game-cluster bootstrap 95% interval [0,0]. The required >=2-point improvement and interval below zero were not met.

The treatment stayed within its clock: p95 wall time was 2,002 ms, no position exceeded 110% of its 2,000–2,250 ms configured budget, and all 12 choices had exact forced-action values. No additional forced-action solve was needed because the selected actions matched M-364's cached exact values.

## Interpretation

The shared-root search was compute-efficient at depth four on these positions, and spending the remaining clock on deeper iterations did not change its choices. This weakens the explanation that these errors are caused by insufficient search depth. Candidate coverage remains a plausible explanation: the M-364 immediate-score top-eight shortlist contained the exact-best move in 11/12 development positions, while M-363's fresh cohort had 9/10 top-eight coverage. The omitted actions and two samples are not enough for a strategy claim. M-366 tests full-legal root coverage on a new privacy-bounded cohort under the same total budget, with no exact-best injection and immediate-score fallback if a full root iteration cannot finish.

## Integrity and artifacts

- All 12 M-360 positions retained; 12/12 paired exact regrets available.
- Candidate legality and unseen-multiset checks passed.
- Native fixed-depth parity and zero-time fallback fixture were inherited from M-364 and had already passed.
- No seeds, panels, production settings, champion, exact threshold, or promotion rules changed.
- Preregistration: [`M-365_shared_root_depth_extension_preregistration.md`](M-365_shared_root_depth_extension_preregistration.md)
- Raw data: [`M-365_shared_root_depth_extension.json`](M-365_shared_root_depth_extension.json)
- Evaluator: `mitsake/scripts/m365_shared_root_depth_extension.py`
- Evaluator SHA-256: `49b6d6208ea9ab44e779fdb31f8e91aae0db1c2197eb56dd0758a66c38fdc9f3`
- M-360/M-364 inputs were hash-checked against the preregistration.
- Runtime: 9.5 seconds; exact forced-action calls: 0 (all selected actions matched M-364).

Reproduce from `mitsake/`:

```powershell
..\.venv\Scripts\python.exe scripts\m365_shared_root_depth_extension.py --wall-cap-seconds 7200
```

No production change is authorized by this development result.
