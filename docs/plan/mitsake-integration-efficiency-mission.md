# Owner directive: established-method integration and efficient rung-13 strength

Effective 2026-11-19, by explicit owner instruction. This directive supersedes the open-ended discovery mission and M750/older active routes for the current phase. Historical artifacts remain evidence, not queued tasks. Separate research branches/worktrees and paper development are deferred.

## Objective

Incorporate useful established techniques from pinned Macondo, Quackle, and MAGPIE implementations into Mitsake, then demonstrate a reproducible advantage over pinned Macondo SIMMING with less total thinking time per game on the same hardware and worker count. Optimize a strength-versus-time curve, rather than enforcing the historical arbitrary 1,200ms rollout cap as the new objective.

The first deliverable is an implementation gap audit and verified timing baseline, followed immediately by the highest-value integration. Do not turn the audit into an indefinite literature review or another sequence of synthetic-only hypotheses.

## Immediate handoff

1. Reconcile any live M750 or other child process at the next safe boundary. Record its PID, artifacts, consumed/reserved seeds and disposition; preserve data under its original protocol. Do not launch additional old-route work. An unfinished experiment is superseded or stopped, not a negative scientific finding. Never reuse retired or already exposed seeds.
2. Read this directive, current task files and constraints. Produce a concise gap matrix: external pinned commit/file/function, mechanism, Mitsake equivalent, concrete deficiency, integration cost, correctness test, anticipated speed/strength benefit, and source/data license and attribution requirements. Inspect actual implementations, not feature lists alone. Reuse compatible code or reimplement documented methods as appropriate; record provenance.
3. Audit simulation throughput and memory/layout, move generation/candidate pruning, leave evaluation, simulation stopping/allocation, inference/reply policy, endgame and pre-endgame handling. Rank by evidence and engineering value; do not assume any feature is absent without inspecting Mitsake.
4. Measure current Mitsake and pinned rung-13 SIMMING on a shared position set and an exploratory match baseline. Establish actual full decision wall/CPU time, worker count, startup/IPC overhead, game-total time, tail latency and legal fallback behavior. Verify the opponent's internal stopping settings; a helper watchdog is not thinking time. Keep engine and end-to-end timing separately visible.
5. Implement the best justified established-method integration, validate legality/native parity and relevant correctness gates, then run an exploratory competitive screen. Each component gets an isolated comparison against the prior package; combine only justified improvements and document interactions. Continue integrations until a competitive package is available; novel discovery is secondary.

## Efficiency evaluation

- Freeze opponent binary/version, helper configuration, lexicon/rules, hardware, worker count and baseline before comparison. Historical rung 13 and the new efficiency objective must have distinct result labels.
- Use adaptive thinking: spend more on difficult positions and less on obvious ones. Investigate several Mitsake budgets on development data against the fixed opponent. Use a generous operational watchdog with graceful best-legal-move return; this is distinct from the optimization target. Record total time per game, decision distributions, CPU and search work. Do not enforce a per-move ratio against hypothetical opponent moves.
- Define the efficiency success criterion prospectively: supported competitive superiority and a supported game-total thinking-time ratio below 1. Choose the metric, practical effect threshold, uncertainty method, power/sample size and operational limits before confirmation. Preserve historical promotion gates; any formal replacement court needs an explicit recorded owner adoption, not a relabeled old result.
- Select budget/package on development seeds. Freeze the package and analysis before fresh independent seed-cluster confirmation, with seat swaps, cluster-aware inference, integrity checks and actual resource telemetry. No repeated peeking or tuning on confirmation. Same seed alone does not guarantee equivalent draws after divergent play; document the harness coupling.
- A predictive gain, microbenchmark, synthetic result or absolute historical rung pass is not evidence of relative strength or efficiency. Report inconclusive results honestly and separate overhead savings from search improvements.

## Work discipline

The old mandatory three-family slate and two-consecutive-family rotation are suspended for this integration phase. Follow a ranked engineering backlog; completing, debugging and measuring an established integration can legitimately remain in one family. No mandatory novelty, QD population, or research-family switching. Preserve preregistration for inferential experiments, correctness requirements, seed authority, provenance, champion adoption gates and original frozen studies.

Use the existing checkout; preserve unrelated dirty work. Do not delegate decisions back to the owner that this directive already authorizes. Keep task routing concise and current. At every deliverable report: what was integrated and its source, correctness evidence, competitive result with uncertainty, actual time/CPU, and the next engineering action. Do not claim delivery from elapsed runtime or artifact count.

## First completion milestone

A pinned source-to-Mitsake gap matrix, trustworthy baseline timing, one validated established-method integration, and a completed exploratory SIMMING comparison. Then select the next integration from observed bottlenecks. The lower-priority research-gap initiative is deferred until explicitly reopened.
