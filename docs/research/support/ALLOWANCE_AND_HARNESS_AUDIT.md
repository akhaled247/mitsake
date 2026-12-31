# Allowance and harness consumption audit
_Generated 2026-12-27T13:36:52.312352+00:00 from local OpenCode read-only telemetry. Provider meters are aggregate rolling/weekly/monthly observations; no billing formula is inferred._
## Measured provider aggregate (local API snapshot)
- Snapshot time: 2026-12-27T13:36:52.547000+00:00; session: `ses_d4f64a12effeZo9Hd3fPmpVCQD`.
- **rolling**: reported 4% (limited=False), resets 2026-12-27T15:46:12+00:00 (2.16 h).
- **weekly**: reported 15% (limited=False), resets 2026-12-28T00:00:00+00:00 (10.39 h).
- **monthly**: reported 7% (limited=False), resets 2027-01-26T01:33:33+00:00 (707.94 h).
- Local snapshot rate estimates (not provider formulas): rolling 2.7135 %/h over 1.843 h; weekly 1.0854 %/h over 1.843 h; monthly 0.5427 %/h over 1.843 h.
- Current support-session context: measured=558166 / limit=1000000 (compactions=3, compacted=True).
- Current session weighted cache hit: 98.8478% (uncached input=580087, cache read=49766912, cache write=0).

## Measured local consumption by session
### current_session — Mitsake Dev Support & Refinement
- Cumulative counters: uncached input **4531761**, cache read **312647680**, output **837660**, reasoning **663501**; cache write 4058.
- Last 24h assistant messages: 622 (uncached input 3784035, cache read 278481920, output 710933, reasoning 572176).
- Compaction events recorded: **3**.
- Tool calls: shell=812, edit=325, write=143, read=31, websearch=19, webfetch=13, subagent=5, grep=2, glob=2, skill=2.
- Serialized part characters: tool=8766060 (~2191515 tokens at chars/4 estimate), reasoning=2987378, text=152824.
- Tool serialized-char leaders: shell=5202688, write=1578630, edit=1214962, read=367514, webfetch=224744, websearch=69124.
### main_session_from_execution_state — 24/7 Mitsake Development
- Cumulative counters: uncached input **6562440**, cache read **949977600**, output **909021**, reasoning **1184011**; cache write 4167.
- Last 24h assistant messages: 1602 (uncached input 5674641, cache read 715767040, output 754112, reasoning 972355).
- Compaction events recorded: **7**.
- Tool calls: shell=2362, edit=382, write=161, read=56, skill=16, websearch=11, webfetch=4, subagent=2.
- Serialized part characters: tool=15935258 (~3983814 tokens at chars/4 estimate), reasoning=5330290, text=72520.
- Tool serialized-char leaders: shell=12685752, edit=1315597, write=774189, read=672320, skill=226079, websearch=148473.

## Measured facts, estimates, unavailable information
- **Measured:** Local session cumulative token counters in OpenCode session_v2; Assistant-message tokens (input output reasoning cache.read) in session_message; Local serialized session_part character volumes and tool-call counts; Provider-reported aggregate allowance percentages and resets from local API when available; Local context utilization, cache counters and compaction count from context API when available.
- **Estimates (not measurements):** Approximate tool-result tokens = serialized session_part characters / 4 (not exact tokenizer counts).
- **Unavailable / not fabricated:** Per-request/provider allowance charge in tokens or currency; Provider prompt-cache billing/TTL/routing internals; Per-session or per-task share of the shared subscription allowance; Exact attribution of subscription percent depletion to specific activities/calls.
- Local telemetry tool caveats: Per-request opencode.allowance value: documented for Go responses but not exposed in inspected local DB/API/logs; only aggregate meters + resets available.; Exact provider prompt-cache TTL/retention and cache routing internals: provider-managed; not exposed locally.; Compaction event history: only API compactionCount when event table is empty; session.compaction.* events may not persist..

## Diagnosis and actionable recommendations
- Main research session has very large cumulative token counts and tool volume (output=909021, reasoning=1184011, tool calls=2994). Output/reasoning and repeated tool interaction are plausible major allowance drivers, but local telemetry cannot assign provider-specific charges.
- Support session itself is also a material consumer (output=837660, reasoning=663501, tool calls=1354); keep routine work deterministic and avoid long support-session trajectories.
- Use bounded deterministic retrieval CLIs (research_evidence.py / scientific_support.py) instead of full-log/shell dumps; serialized tool-part volume is measurable and large relative to output tokens.
- Route large raw outputs to files and read targeted excerpts; avoid repeated whole-file reads and repeated shell reconnaissance.
- Batch targeted edits and verify once after the final material edit rather than iterative rereads; keep generated specifications/evidence external and pass references.
- Preserve stable instruction prefixes when supported, but do not optimize cache-hit percentage as an end in itself: cache reads are large in absolute terms and provider cache pricing/TTL is not locally observable.
- Keep durable evidence/checkpoints in files at safe boundaries to reduce compaction churn; main session has experienced repeated compactions.
- Treat remaining allowance and all sessions as sharing one provider account; no per-session allowance isolation is exposed locally. Avoid using main research session for deterministic extraction or formatting work.

## Scope / integrity
- Read-only local telemetry only; no credential, token secret, or paid inference is stored here.
- Token counters do not define subscription-allowance billing; provider-reported aggregate percentages are the only observed allowance depletion measure.
