# M1332 — terminal value of rollout/static disagreements from competitive states

## Question and scope

On public states reached in M1331's audited Macondo games, does the current Mitsake 6×4 root action outperform static immediate-score rank one when each action is forced in the same fresh hidden rack/bag worlds and both continue against the same pinned Macondo opponent? This is a local counterfactual value screen, not a whole-game strength or champion-adoption comparison.

This is materially different from M1317's retrospective first-disagreement suffixes: M1332 forces both alternatives on the same new hidden worlds, so later tile draws and trajectories are generated independently from the chosen action while the opponent and continuation policy stay fixed. It is also different from M1328's max-score self-play source states: M1332 samples states from actual audited Macondo play and spans three bag phases.

## Source cohort and outcome-blind selection

- Use only `M1331_main_control_turns.jsonl` after verifying `M1331_main_control_audit.json` is `integrity_pass`, excludes outcome fields, and hashes the exact turn file. Do not load either M1331 panel JSON or use any recorded game outcome, spread, actual action, hidden rack, or future draw.
- The source has 40 independent seed clusters (`20303010–20303049`), each with seat-swapped games. Take at most one `completed_decision` public SearchAgent view per source cluster in each phase: opening bag 45–86, middle bag 20–44, and late bag 0–19. Require at least 10 board tiles. Within each cluster/phase choose the eligible public view with the lexicographically smallest SHA-256 of `M1332-source:<cluster>:<game_index>:<turn_index>:<phase>`. This deterministic rule is applied before evaluating either action.
- Freeze the full list of eligible views and selected roots before any root action results or world outcomes are written. The maximum is 120 roots grouped into 40 source seed clusters. A missing phase is excluded and disclosed; do not replace it based on action or outcome. Abort before worlds if fewer than 100 roots are available or any source cluster has no selected phase.
- Convert each selected view to actor perspective using only its serialized public board, own rack, unseen multiset, score, bag count and turn metadata. Recompute the current `SearchAgent` action with the frozen 6 candidates × 4 independent trials, depth 1, equity pool, 2,000 ms actor clock, and a fixed per-root seed derived from the root ID. The comparator is complete legal native static score rank one with existing tie semantics. Count every selected root; identical actions remain exact zero-valued roots.

## Fresh paired hidden worlds and continuation

- After the action screen, run a seedless Macondo adapter smoke on a development world from one selected root. Smoke output is excluded from all value statistics.
- If fewer than 12/120 selected roots change action, close without terminal worlds. Otherwise generate six fresh independent hidden opponent-rack/bag assignments for each changed root from that root's public unseen multiset. Use the fixed `M1332-world:v1:<root-id>:<world-index>` SHA-256 assignment namespace. No M1331 hidden state or prior M1328/M1314 worlds are used.
- For each assignment, play both forced root actions from the identical physical world. After the forced action, Mitsake uses the same 6×4 depth-1 SearchAgent and Macondo uses pinned local Zig v1.0.8 `go auto` with four SIU/ONNX threads, both at 2,000 ms per decision. Randomize arm order deterministically per paired world. Refill and later worlds follow each branch normally.
- Independently replay each public terminal trace, checking every move's legality and score, tile conservation, forced root identity, and terminal outcome/spread. Persist only the root IDs, action-change indicator, per-world terminal W/D/L and spread pair, timing, and audit status; do not persist hidden assignments or word-bearing traces. If interrupted or any integrity check fails, close with no value inference; do not retry or reuse any generated world ID.

## Frozen analysis and decision

Primary statistic is current-action minus static-action actor match points (win=1, draw=.5, loss=0). For each root, average the six paired world differences; unchanged roots contribute exact zero. Average roots within each source seed cluster, then compute a 20,000-resample paired bootstrap over the 40 source clusters with seed `13320101`. Report the all-root mean and 95% interval, W/D/L transitions, action-change prevalence by phase, paired spread, game counts and terminal runtime.

The local value gate passes only if at least 12 selected roots change action, all generated games replay to terminal, the prevalence-weighted cluster mean is positive, and its cluster-bootstrap 95% lower bound is above zero. Otherwise close with no value signal. Neither result proves full-game superiority or changes champion defaults; only a pass justifies a separate fresh-seed fair-clock Macondo strength comparison.

## Provenance and limits

Freeze the preregistration, runner, M1331 control turn log and passing audit, engine Python/native sources and extension, local NWL23 assets, Macondo binary/model, and environment before action screening. M1331 source states are development observations only; their outcomes are never joined or reused. All word-bearing data and NWL23 assets remain local. The current no-cloud and license restrictions remain in force.
