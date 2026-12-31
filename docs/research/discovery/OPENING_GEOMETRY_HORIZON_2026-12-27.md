# Opening-geometry two-turn horizon result (2026-12-27)

**Task:** the pending `opening_geometry.py --horizon` diagnostic specified in
`HANDOFF_TO_DEEPSEEK_2026-12-27.md`; no engine/default/seed change. Run after
the 36 discovery tests passed (`unittest discover -s docs/research/discovery/tests -p 'test_*.py' -q`:
36 tests OK).

**Input/scope checks (all passed by the frozen tool's assertions):**
input turns SHA-256 `08665397cb8db7c6b28c9b430225712526f3a77d41ce8ccdd42ab81ec31a63d4`
(M1476 control), 100 deals, 67 held-out switch fold decisions, **268** matched
donor pairs (`67*4`), **9,978** own-response evaluations (cap 18,760), 6,844
labeled refill evaluations, zero old/new opponent passes and zero old/new own
pass mass. No identity, physical-availability, pairing or scope assertion
failed; native transposition probes agreed.

**Two-turn horizon sums divided by 800 (200 folds x 4 donors, implicit
unchanged zeros):**

| Quantity | Sum | Mean points per switch-fold |
|---|---:|---:|
| Immediate max-score saved by chosen geometry | 631 | **+0.78875** |
| Static-score saved by chosen geometry | 586 | **+0.73250** |
| Static-equity saved by chosen geometry | 517.4306 | **+0.64679** |
| Own next static-equity change after opponent reply/refill | 38.0522 | **+0.04757** |
| Net (own next equity change + opponent static-equity saved) | 555.4829 | **+0.69435** |

**Reading.** Under the static-equity continuation (opponent chooses best
static-equity reply; our next turn chooses best static equity after donor
refill), the opening-geometry defense advantage does **not** disappear: the
opponent's static score/equity is lower by roughly 0.73/0.65 points, while our
own next-turn static equity changes by only about +0.05 points; net static
advantage is +0.69 per switched opening. Missing-play mass is zero on this
deterministic quadrature. This remains a descriptive population over
archived donor hands, not causal match strength or MP evidence.

**Next step.** Per the handoff/checkpoint, the advantage survives this horizon;
independently test a different continuation policy on untouched released deals
before considering any deployment/training design. No official match follows.
