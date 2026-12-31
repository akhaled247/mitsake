# Terminal rollout evaluator: bag-empty 7–14 tile extension and engine validation

**Stage:** exploration / mechanism development. Fresh local diagnostic roots only;
no official seeds; no default change; no strength claim.

## Why bag-empty 7–14 tiles is a broader window

At `bag_count == 0`, `unseen` is exactly the opponent's rack multiset: no hidden
tile allocation remains, and the deterministic static-equity continuation is a
single fixed playout per candidate. This extends the terminal-rollout evaluator
from the narrow bag 1–6 window to a second, more frequent late-game window
without world-sampling noise. Exact endgame remains responsible for total rack
tiles `<= 6`; terminal rollout handles total tiles 7–14.

Because the champion action is within the top-6 equity candidates and the
rollout selection maximizes deterministic terminal static-playout spread over
that support, the candidate is guaranteed not to be worse than the champion on
the *static-playout proxy* (0 negative changed-root deltas observed). This is a
property of the proxy, not evidence of external strength; the bounded Macondo
panel is the external check.

## Local probe results

### Scripted paired probe (2 worlds; deterministic at bag 0)
`128` fresh local bag-empty total 7–14 roots, `seed_start=935000000`:

- `spread_unguard`: changed `74/128`; entry proxy **ΔMP +0.05859**, CI
  `[+0.02344, +0.10156]`; **Δspread +10.0078**, CI `[+7.5234, +12.6953]`;
  selection wall mean `84.2 ms`, max `360.6 ms`; 0 overruns.
- `spread_guard`: changed `36/128`; ΔMP `+0.01172` CI `[0.0, +0.03125]`;
  Δspread `+3.695` CI `[+2.258, +5.281]`.

### Engine-path validation (`SearchAgent(terminal_rollout_eval=True)`)
`128` fresh local bag-empty total 7–14 roots, `seed_start=936000000`, with the
production opt-in path using `1` effective world for bag-empty decisions:

- Changed `74/128` actions; **ΔMP +0.03125**, CI `[+0.00781, +0.06250]`;
  **Δspread +10.828**, CI `[+8.359, +13.547]`; zero negative spread changes.
- Decision wall mean `55.7 ms`, p95 `100.5 ms`, max `203.0 ms`; **0/128 over
  2,000 ms**; all 128 decisions active with 1 completed world, 0 fallbacks.
- Engine branch: bag 1–6 plus bag-empty total 7–14; bag 1–6 keeps 14 worlds
  and the bag-empty path uses 1 world. Default remains off
  (`terminal_rollout_eval=False`).
- Focused and related tests: **37 passed**.

## Top-24 bag-empty candidate slate

Because the bag-empty rollout is deterministic and cheap, the engine option
`terminal_rollout_bagless_candidates=24` (default for the opt-in path) expands
only the bag-empty candidate slate from 6 to 24 while keeping bag 1–6 at 6 and
14 worlds.

- Scripted 128-root comparison on `seed_start=938000000` (same roots, top-k
  subsets derived from stored means):
  - `top6 unguard`: changed 68, ΔMP +.00781 `[0.0, +.02344]`, Δspread +10.93
    `[+7.73, +14.77]`
  - `top12 unguard`: changed 76, ΔMP +.00781 `[0.0, +.02344]`, Δspread +12.89
    `[+9.52, +16.83]`
  - `top24 unguard`: changed 82, ΔMP +.01563 `[0.0, +.03906]`, Δspread +14.50
    `[+10.94, +18.58]`; selection wall max 625.9 ms.
- Production engine path, fresh `128` roots `seed_start=941000000`:
  - Changed `88/128`; **ΔMP +0.04297** CI `[+0.01172, +0.08203]`;
    **Δspread +13.453** CI `[+10.844, +16.227]`; zero negative spread changes.
  - Decision wall mean `215.0 ms`, p95 `394.5 ms`, max `893.3 ms`; **0/128 over
    2,000 ms**; all active with 1 world, 0 fallbacks.
  - Focused + related tests: **37 passed**.

The top-24 slate strengthened the local proxy result and remains well under
the 2,000 ms clock. External Macondo validation is still required and is run in
separate sub-600 s fresh-local batches.

## Artifacts

- `TERMINAL_ROLLOUT_ENGINE_BAG0_TOP24_128_2026-12-27.json`
- `TERMINAL_ROLLOUT_BAG0_TOP24_SCRIPTED_128_2026-12-27.json`
- `TERMINAL_ROLLOUT_BAG0_7_14_128_2026-12-27.json`
- `TERMINAL_ROLLOUT_ENGINE_BAG0_128_2026-12-27.json`
- `docs/research/tools/terminal_rollout_probe.py`
- `docs/research/tools/terminal_rollout_engine_bag0_probe.py`
- `mitsake/scrabble_engine/agents.py`
- `mitsake/tests/test_rust_terminal_rollout.py`
