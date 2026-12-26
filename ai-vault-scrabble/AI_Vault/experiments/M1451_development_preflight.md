# M1451 outcome-blind development preflight

**Stage:** public-state activation, exact ranking parity, forced-Python legacy
parity, and timing only; no strength inference.

Read 60 distinct M1372 public decision roots (one per pairing cluster; only
`public_view_before` fields; no final score, spread, W/D/L, hidden rack, or
hidden bag order). Source hashes are in `M1451_development_preflight.json`.

- **Exact ranking parity:** original Python `_rank_search_candidates` vs the
  corrected native `rank_search_candidates` matched **20/20** sampled views,
  including tied top-six support and order.
- **Patched vs unpatched candidate:** fixed runtime accelerator candidate
  action matched the unpatched Python candidate on **6/6** sampled views.
- **Forced-Python legacy parity:** with `decision_trace=True` forcing Python
  path, legacy action matched native control on **10/10** views and post-decision
  RNG state matched on **10/10** views (same sampled physical worlds, RNG
  stream, candidate support, and action except registered utility).
  The earlier M1450 preflight's "patched legacy" comparison was native-vs-native
  and did not exercise the patch; M1451 fixes that.
- **Action changes:** corrected candidate changed the selected legal action on
  **13/60** roots versus same-seed native legacy control.
- **Work/clock:** all 60 candidate choices completed **24/24** trials; candidate
  decision wall mean **127.9 ms**, median ~119.8 ms, p95 **219.2 ms**, max
  **277.6 ms**, zero calls above 2,000 ms. Control native wall max 187.9 ms.
  Measurements were taken while another local experiment was active, so they
  are conservative.
- Unit tests cover opt-in/default, depth-2 rejection, explicit no-reply Q and
  blank leave table values, reply-present oracle equality, native/Python ranking
  parity on a tie-heavy fixture, fixed fixture candidate change, patched/unpatched
  candidate equality, forced-Python legacy equality, and install/restore
  idempotence: `mitsake/tests/test_m1451_opponent_leave_utility.py` (6 passed).

Evidence: `M1451_development_preflight.json`, runner
`mitsake/scripts/m1451_development_preflight.py`, runtime module
`mitsake/scrabble_engine/m1451_opponent_leave.py`.
