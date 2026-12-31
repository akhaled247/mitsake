# Neural Reset O1 Screen Attempt 1 — Pre-Run Halt (2026-12-31)

**Status: HALTED before any arm chooses; no screen results. No retry
without a Critic-approved preregistration amendment.**

## What happened

Frozen invocation (runner sha256
`bc4a2e2f58da97afd89435674efd8958ba2fd84395da3e58bb007be10544782a`,
Critic implementation PASS at 29b8b9b0/402b8ce4) was executed exactly
once:

`$env:SCRABBLE_ENGINE='rust'; mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\o1_screen.py --roots 240 --workers 8 --out docs\research\architecture\O1_SCREEN_RESULTS.json`

Exit 1 in the parent root-prefilter: `RuntimeError: insufficient O1
roots 154`. The failure occurred **before** the worker pool started:
no arm chose a move, no evaluation worlds were generated, and no
`O1_SCREEN_RESULTS.json` was written. Screen-band seeds were scanned
only by the deterministic root-validity prefilter (the same scan any
amended run must perform); no outcomes were observed.

## Diagnosis (root-validity scan of 1880000001-1880000300)

Validity reasons over the preregistered 300-seed band (plies cycling
by seed offset for this diagnostic): valid 148, tied-floor
(≥2 guard-feasible top-six plays fails) 147, bag<20 5. The runner's
own scan (plies cycling by valid-root index) found 154 valid. Either
way the band yields ~50%, far short of 240 roots. The guard-feasible
criterion matches engine semantics (`apply_score_sacrifice_guard`:
feasible iff score ≥ equity-top score); the preregistered band was
simply undersized for 240 roots at this yield. This is a
preregistration feasibility error, not a screen outcome: no
allocation effect was measured.

## Proposed amendment (requires Critic PASS before any rerun)

Extend the root band only, everything else frozen:

- Roots: first 240 valid in `1880000001-1880000600` (extension
  1880000301-1880000600 verified unused in repo; expected yield ~300
  valid at the observed ~50% rate).
- Plies cycling by valid-root index (as the PASSed runner implements):
  `(3,5,7,9,11,13)`.
- All other elements unchanged: arms, eval worlds
  `1880100001 + root_index*16 + w`, boot seed 1880200001, promotion
  rule (CI lower ≥ +2.0 MEME, B−C mean > 0, B−A MP mean > 0),
  exact-0ms clock gate, ≤1 core-hour cap, runner guards/stop rules.

Alternative if the Critic prefers: reduce to 154+ roots with a
recomputed power/false-promotion statement. Development recommends
the band extension (preserves the preregistered power calculation).
