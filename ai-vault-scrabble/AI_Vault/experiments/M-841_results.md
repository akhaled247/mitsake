# M841 result: parent watchdog passed both controls

**Status:** all registered synthetic process-control gates passed. This is infrastructure evidence only.

- Two focused tests passed before source freeze.
- Fast child exited 0 in **0.235s**. Its flushed stdout and stderr were each preserved exactly, with `START` and `EXIT` lifecycle events.
- Blocked child printed its start marker, then slept for 10 seconds. The parent recorded the 1.0s deadline, terminated and reaped it in **1.010s**, retained `BLOCKED_START`, and wrote a terminal `TIMEOUT_TERMINATED` event. No child process remained after return.
- All eight preflight checks passed. No seeds, NWL23, Macondo, or production agent were used.

The original 250ms timeout draft was amended before the formal controls after a 150ms unit-test launch failed to flush the child marker before termination. The final registered allowance is 1.0s and still satisfies the <=2s parent wall limit. See amendment 01; no source or threshold changed after the formal source freeze.

This validates a direct-child timeout on this Windows host. It does not prove process-tree cleanup for helpers that spawn descendants and is not a Scrabble algorithm or strength result. M839 seeds 8391001-8391010 remain retired.

Artifacts: `M-841_source_freeze.json`, `M-841_preflight.json`, `M-841_manifest.json`, plus durable `children/fast/` and `children/blocked/` output/lifecycle logs.
