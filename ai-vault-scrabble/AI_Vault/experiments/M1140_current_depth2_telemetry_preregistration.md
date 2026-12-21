# M1140 current depth-2 stage telemetry on historical slow and ordinary views

Status: preregistered before any current SearchAgent replay. Frozen public views are chosen only by M1126 historical wall time; no final scores or outcomes are read.

## Question

M1139 found that slow M1126 turns cluster at the 2,000 ms cap and are not explained by legal root count. The M1126 trace lacks search counters. Profile the current working-tree SearchAgent on a small frozen cohort with the original 6-root, 4-trial, depth-2, 2,000 ms settings to identify whether time is spent in root generation, reply generation, counter generation, or deadline-limited rollout work.

## Cohort and control

From the 482 legal-play rows in `M1139_decisions.jsonl` aligned in trace order to the M1126 depth-2 game0 public views, select eight historical slow positions: sort wall descending, then cluster and trace decision index ascending; take the first record from each distinct cluster until eight are selected. Select eight ordinary positions from clusters not used by the slow group: per cluster, choose the legal-play view nearest the cohort-wide median wall, tie-breaking by trace order; take the eight lowest cluster IDs with an eligible view. Preflight and freeze public view/action hashes before the first SearchAgent call.

Every profile uses the current checkout's `SearchAgent` with seed derived from the frozen view hash, six candidates, four trials, depth 2, max-score reply, equity candidate pool, 2,000 ms rollout cap, 2,000 ms total decision deadline, exact endgame enabled at six unseen tiles, score-sacrifice guard enabled, and cooperative movegen deadline enabled. Run in frozen manifest order. No source or environment tuning between calls.

## Measures and gates

Record wall and process CPU, chosen-action legality, SearchStats counters and timings (root generation, native search, rollout, full decision; opponent reply and own counter generations; full/fallback trial counts; deadline cap hit). Do not compare absolute wall directly to M1126 because the source/native build may differ; record hashes and execution backend identity. The mechanism is considered measured only if all 16 calls return legal moves, expose complete SearchStats, and preserve configuration and module identity. Any missing telemetry or illegal/incomplete call is an integrity stop with partial rows excluded from inference.

Summarize slow vs ordinary strata descriptively, including cost per completed trial and stage shares where counters permit. No strength, efficiency win, or historical source attribution claim. This can select a later engineering hypothesis only.

## Artifacts

Freeze manifest before calls, append per-position progress, and persist source/native hashes, summary, and closeout. No games or official seeds.
