# M729 collector diagnosis amendment 01: Windows reader/replacement race

**Date:** 2026-11-17. **No M729 source or data changed.**

A bounded local reproduction isolated the Windows file-sharing condition relevant to M729's `os.replace` failure. In a two-second concurrent probe, a reader opening the manifest with `FileShare.Read` overlapped 1,823 atomic replacements and caused 767 `PermissionError` failures (42.1%). Repeating with `FileShare.ReadWrite | FileShare.Delete` caused 0 failures in 1,783 replacements. Both probes used a temporary file in a local temporary directory; no game or benchmark data was involved.

During M729 collection I repeatedly polled the live `M-729_collection_manifest.json` using PowerShell `Get-Content`. Those reads can hold a handle that does not share delete access. The observed failure is therefore consistent with the agent's own monitoring colliding with the collector heartbeat and is likely self-induced. Exact timestamp/handle overlap was not captured, so this remains a strong causal reproduction plus a likely attribution, not proof of which specific read held the denying handle.

This corrects the earlier diagnosis's uncertainty: there is now a directly reproduced mechanism; antivirus or another transient locker is no longer needed to explain the event. The recovery writer's successful immediate retry is consistent with the short reader lock.

Operational change for future runs: do not read an actively replaced manifest with default PowerShell `Get-Content`. Prefer worker state/log artifacts, or use a reader that explicitly shares delete access. Add bounded replacement retries as additional resilience and fault-inject both transient errors and reader contention before authorizing another long collection. Do not resume M729, reuse its seed ranges, analyze its partial profile block, or alter its frozen source/results.

Reproduction summary: a short Python `os.replace` loop ran against a PowerShell reader opened via `System.IO.File.Open`; the restrictive-sharing and delete-sharing conditions above are the complete observed counts. No external AI/model or copied code was used.
