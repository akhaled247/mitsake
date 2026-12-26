# M1450 outcome-blind development preflight

**Stage:** public-state activation, parity, and timing only; no strength inference.

On 60 distinct M1372 public decision roots (one per pairing cluster; only
`public_view_before` fields read), the explicit one-shot runtime accelerator was
installed for candidate timing and restored between loops. No terminal score,
spread, W/D/L, or hidden rack/bag field was read. Sources: `M1372_main.panel.json`
and `M1372_main.turns.jsonl`; source hashes are recorded in
`M1450_development_preflight.json`.

- Candidate (`legacy_minus_opponent_leave`) changed the selected legal action on
  **34/60** roots versus the same-seed native legacy control.
- Patched legacy reproduced the native legacy action on **60/60** roots.
- Candidate completed **24/24** root trials on all 60 roots.
- Candidate decision wall: mean **144.4 ms**, median **117.7 ms**, p95
  **245.1 ms**, max **1,010.6 ms**, zero decisions above 2,000 ms (one above
  1,000 ms). Control native wall: mean 100.9 ms, p95 155.7 ms, max 1,083.4 ms.
  Measurements were taken while another local experiment was active, so they
  are conservative timing observations rather than matched performance claims.
- The explicit runtime module only accelerates root generation/ranking for the
  opt-in utility; legacy patched reproduction and the fixed fixture test guard
  against support/RNG changes. The Python utility formula is tested against an
  independent oracle for both reply-present and no-reply cases in
  `mitsake/tests/test_m1450_opponent_leave_utility.py` (5 tests passed).

Evidence: `M1450_development_preflight.json`; runner
`mitsake/scripts/m1450_development_preflight.py`; runtime module
`mitsake/scrabble_engine/m1450_opponent_leave.py`.
