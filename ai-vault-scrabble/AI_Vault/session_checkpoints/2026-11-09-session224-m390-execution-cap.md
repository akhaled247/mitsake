# Session 224 ? M-390 protected-incumbent execution cap

M-390 was preregistered/frozen; focused unit tests passed before native calls. It compared the narrow12 baseline with a protected best-of-12 incumbent plus eight outside-pool challengers, equal 96-call discovery budgets, and a 64-world holdout over 48 candidates. The run recorded three per-root timeouts, then hit its two-hour analysis cap with 37 roots not started. Zero roots completed; no estimate or hypothesis inference. No retries/replacements, game outcomes, hidden racks, seeds, or promotion changes.

The failure exposes an execution/cap problem, but does not establish whether cost came from evaluator tail latency, Python/native boundary overhead, or another source. The runner has no per-call timing, and its Python deadline check cannot interrupt a blocking native call. M-389 completed 32 roots at similar nominal evaluation counts under another call pattern, so profile before choosing an optimization. The protected-incumbent hypothesis remains unresolved.

## Continuation

M-391 should prototype batched native fixed-world evaluation. Preserve scalar semantics, transition mode, deterministic seed mapping, candidate ordering, and per-pair finite/legal checks. First verify scalar/batch parity on a small deterministic fixture and measure throughput. Then estimate whether 30 roots fit the permitted two-hour cap. Only after feasibility should M-390-like protected scouting be preregistered again with a fresh experiment ID and independent stream labels.

## Artifacts

- M-390 preregistration/freeze, runner/tests
- `experiments/M-390_protected_incumbent_results.json/.md`, progress journal, analysis/hash manifest
- M-386 M-310-passing trace/audit as the public-state source; no panel result inputs

No commits/pushes. Champion, defaults, and EX-182 remain unchanged.
