# M854 disposition: retired local seed reuse invalidated capture

**Protocol invalid; do not inspect or use the captured roots.** The registered fresh reservation was 8540101-8540132, but the worker retained its hard-coded M853 seed range and invoked 8530101-8530108 again. Those seeds were already consumed and retired after M853. The capture produced eight roots in 26.75 seconds, but their provenance is contaminated; no rollout or world comparison ran.

The 8540101-8540132 reservation itself was never invoked and is now retired with M854. No replacement seeds are assigned within M854. The source freeze recorded the worker hash, but there was no runtime guard asserting that the worker's active seed range equaled the reservation. This is a protocol failure, not research evidence.

Preserve the captured files but quarantine them; do not inspect their position content, reuse their seeds, or treat their eligibility counts as evidence. A future correctness repair must bind the seed range in the command/configuration to the preregistered reservation and use a wholly fresh seed frame. No Macondo, official seeds, cloud, competitive data, or production-default changes occurred.

See `M-854_results.json` and the frozen child artifacts under `M-854_children/`.
