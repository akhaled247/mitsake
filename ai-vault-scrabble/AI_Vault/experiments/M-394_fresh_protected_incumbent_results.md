# M-394 ? invalid collection runtime stall

M-394 is **invalid as a method experiment**. Its implementation freeze was present and verified before collection, but the registered 40-game public-position collector stalled during the second game. The trace stopped growing at 47 rows (seed `20266900`, game index 1, turn 24) while the engine search continued consuming CPU for roughly ten minutes. The collector had no per-game hard timeout, so it was terminated to bound the run.

No complete panel file exists. M-310 was not run; no roots were extracted; no evaluator calls or regret analysis occurred. Retire the entire seed block `20266899-20266938`; do not retry or replace these seeds. The protected-incumbent hypothesis remains untested. This is a collector feasibility failure, not evidence for or against the algorithm.

Next iteration must preregister and freeze a process-isolated, per-game watchdog for public-position collection, with a bounded game deadline and explicit invalidation/seed disposition. Reassess the exact M-357 observation configuration?s runtime before reserving another block.

See the adjacent JSON for artifact hashes and exact partial-trace provenance. No outcome or hidden-rack analysis, strength inference, promotion, or default change.
