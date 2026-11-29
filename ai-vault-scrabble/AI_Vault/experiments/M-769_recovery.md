# M769 recovery record

M769 is aborted before a valid source freeze. During a combined preflight command, `m769_run_all.py --help` was invoked, but the script had no argument parser and immediately began collection. Seed 20297240 was partially played; no complete panel or process record was produced. No outcome aggregation was run, and no score or spread was inspected. The process tree was stopped after command-line inspection confirmed it belonged to this M769 collector.

Retire the entire reserved block 20297240-20297271; do not reuse it. Preserve the partial directory and progress log under `M-769_data/20297240` and `M-769_collection_progress.jsonl`. The required M769 source freeze was never created, so the seed invocation was outside its own frozen protocol. This is an execution-integrity failure, not competitive evidence.

M770 will use the unchanged M752 package and criteria with a fresh seed block starting at 20297272. Its run-all script will require an explicit `--execute` flag; a help or preflight invocation must not start collection. Source and native/opponent hashes must be frozen and reverified before any M770 seed starts.
