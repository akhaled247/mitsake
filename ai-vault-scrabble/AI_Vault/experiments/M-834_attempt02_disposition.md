# M834 attempt 02: expanded resource cap stop

The second frozen run captured eight fresh opening roots on seeds 8340201-8340208. It completed and checkpointed two root batches, but root 1 required 302.009 seconds, exceeding the amended 250-second per-root cap. The runner stopped without computing a cohort aggregate or registered gate. Partial root metrics remain in `M-834_progress_v02.jsonl`; they are not to be pooled, used for tuning, or treated as a pass/fail result for the eight-root hypothesis.

Retire all seeds 8340201-8340300, captured roots, and world/evaluator streams. This is a resource stop. Keep the eight-root sample and all gates unchanged; if continuing, preregister a fresh seed frame with an explicitly larger resource ceiling. Do not select roots based on the partial metrics.
