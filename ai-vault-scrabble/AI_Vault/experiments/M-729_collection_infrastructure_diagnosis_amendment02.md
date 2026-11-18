# M729 collector diagnosis amendment 02: corrected concurrency probe

**Date:** 2026-11-17. This supersedes the incorrect share-delete conclusion in diagnosis amendment 01; the original file remains preserved.

The first probe's `shared-delete` PowerShell expression was malformed. PowerShell treated the comma-separated enum expression as an invalid call; the reader loop swallowed the open error, so its reported zero replacements failures had no valid reader. That apparent result must not be used.

The corrected and now archived reproduction is `mitsake/scripts/research_fileio_race_probe.py`. It verifies that the reader actually opened the manifest and runs three cases (2 seconds each):

- No reader: 1,775 replacements, 0 permission errors.
- Restrictive `FileShare.Read`: 1,673 replacements, 773 permission errors (46.2%); 58 successful reader opens.
- `FileShare.ReadWrite | FileShare.Delete`: 1,643 replacements, 904 permission errors (55.0%); 61 successful reader opens.

The concurrent-reader condition strongly reproduces WinError 5; sharing delete did not prevent the collision in this harness. The first amendment's 1,823/767 restrictive count is retained as a separate valid run, but its reported shared-delete zero is invalid. This supports reader/replace overlap as the cause class. It does not identify the exact M729 handle, prove that a specific polling command overlapped the failing write, or establish that readers with delete-sharing are safe.

**Correct operating rule:** do not inspect a live manifest while its writer atomically replaces it. Monitor sidecar worker heartbeats/logs or use a protocol that does not replace the observed path. Bounded retry is supplemental; no reader mode currently verified to make concurrent replacement safe. Keep M729 incomplete and all seeds retired. No M729 data were analyzed or modified.

Reproduction command from `mitsake/`: ` .venv/Scripts/python.exe scripts/research_fileio_race_probe.py --seconds-per-case 2`.
