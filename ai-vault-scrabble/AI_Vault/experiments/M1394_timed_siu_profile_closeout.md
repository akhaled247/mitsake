# M1394 closeout — wrong Macondo executable caught before search

**Disposition: integrity stop before SIU handshake or timed search.** The launcher argument resolved to the 89,154,560-byte Go `macondo.exe`, not the pinned 3,620,352-byte Zig SIU executable `macondo-zig.exe`. The process was stopped while generating fixtures; no opponent move, outcome, or timing result was produced. The two fixture seeds are retired for this protocol and will not be reused.

The implementation and focused SIU protocol checks are unchanged. A fresh preregistration pins `macondo-zig.exe` by exact path/hash and uses a new fixture-seed pair. This does not reinterpret M1368–M1370 or claim clock feasibility.
