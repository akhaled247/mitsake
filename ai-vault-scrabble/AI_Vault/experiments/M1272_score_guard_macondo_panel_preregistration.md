# M1272: score-guard comparison against Macondo with registered wall tolerance

Date: 2026-12-21

## Question and arms

Does the production score-sacrifice guard improve competitive results over the
same native depth-one 6x4 policy with that guard disabled, against pinned
Macondo Zig v1.0.8 under a matched 2,000 ms requested decision budget?

- Control: SearchAgent score-sacrifice guard disabled.
- Treatment: current guarded champion policy.
- Both: Rust, NWL23, WESPA, six equity candidates, four depth-one trials,
  existing exact endgame threshold, four SearchAgent workers, 2,000 ms total
  decision deadline with 20 ms reserve and cooperative movegen.
- Opponent: local Macondo Zig v1.0.8 `go auto`, SIU model `macondo-tf`, four
  threads, one ONNX thread, 2,000 ms requested move time.
- Both arms use the same 40 fresh seat-swapped seed clusters (80 games each).
  Run control once, then treatment once, with no interim outcome inspection.
- Hardware: AMD Ryzen 7 PRO 8840HS, Windows x64; record the exact current
  runtime, native extension, Macondo executable, and local data hashes.

## Clock integrity

Each engine keeps the same 2,000 ms requested per-decision budget. The
outcome-excluding audit permits a maximum measured elapsed decision of 2,050
ms for either actor, including wrapper and OS scheduling overhead. The common
50 ms tolerance is registered before this panel because M1271's clock-only
audit found 11 Macondo decisions 0.1-7.155 ms over 2,000 ms; no M1271 outcomes
were opened. The tolerance is applied symmetrically and does not change either
engine's requested thinking time. Any decision above 2,050 ms, invalid clock,
missing turn, replay failure, or arm configuration mismatch stops the panel
and retires the block. Report actual per-game and per-arm SearchAgent and
Macondo thinking-time totals separately.

## Outcomes and analysis

Primary: paired per-cluster match-point difference (guarded minus raw), with
each cluster the mean of its two seat-swapped game points (win 1, draw 0.5,
loss 0). Use 20,000 paired cluster-bootstrap resamples and a two-sided 95%
percentile interval. Supporting: W/D/L, mean spread per arm, paired spread
difference and 95% cluster-bootstrap interval, and game-total thinking time.

The external guard signal passes only if the paired match-point interval lower
bound is above zero and guarded mean spread advantage is at least 8 points
with its interval lower bound above zero. These bars do not authorize a
champion default change; existing adoption criteria remain required. No
missing metric is a pass.

## Seeds, preflight, and artifacts

Fresh official block: base seed **20302827**, 40 clusters, covering
20302827-20302866, reserved in `docs/plan/benchmark-seeds.md` before seedless
smokes. Run both two-game seat-swapped development smokes, independently audit
both under the 2,050 ms cap, freeze exact sources/dependencies, and verify
official outputs absent. Mark the official row `INVOKED_RETIRED` immediately
before the raw arm. Any failure after invocation leaves it retired forever;
consume only after both audits and the registered paired analysis succeed.

Keep panel JSON, durable progress and turn telemetry, stdout/stderr and exit
files, both independent audits, source/dependency manifests, clock and paired
summary JSON, results markdown, and all passed/failed preflight evidence in
this directory. Seedless smoke base is 12720801 and is not an official seed.

## Known limits

This is one Macondo configuration on one host, not a claim of superiority over
the full Macondo ladder, MAGPIE, Quackle, or other opponents. No outcome from
M1271 was opened or used; its clock-only stop motivates only the prospective
50 ms measurement tolerance.
