# M-989 production rack draw closeout

**Verdict: FAIL / REVERTED / NO STRENGTH OR WHOLE-DECISION CLAIM.**

M-989 moved partial `Random.sample` from the already measured helper into `SearchAgent._sample_tiles`, which previously shuffled the entire expanded unseen pool and sliced the requested rack. Focused checks passed: the rack-submultiset/blank/short-pool test passed after rollback, and `test_isolated_trial_sampling.py` passed 20 tests while the candidate was active.

The preregistered alternating direct-call profile used five 10,000-call pairs per pool size, rack size 7, on Python 3.13.14 / Windows 11 / AMD64. Candidate/control median wall ratios were:

| Unseen pool | Median ratio |
| ---: | ---: |
| 20 | 0.79635 |
| 40 | 0.55929 |
| 80 | 0.34826 |

The registered gate required a ratio below 0.75 at **each** size; pool size 20 failed. Per the preregistration, the production function change was reverted. The profile is direct sampler cost only and supplies no complete-decision/game-time or strength evidence. No games, external opponent, seeds, or defaults were involved.

Profile artifact: `M-989_rack_draw_profile.json` (SHA-256 `0a516328bae46875df1ccc28af1cc5768c5975ad796ba9d858d0eb895fab1cb4`). Runner: `mitsake/scripts/m989_production_rack_draw_profile.py` (SHA-256 `cd8201f2062b35498fbe75fcb6933fc4899aa97630d3333da6033829ba391411`). Candidate sampler source SHA-256 recorded in the profile: `1c72af147b2e9482faab5dc0bd9887dd0c0ed84c2f3dce8593744ced62c0d7fe`.
