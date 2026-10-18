# Capability Map: Strength phase S3 (post EX-048)

**Initiative id:** `S3-oss-harden`  
**Context:** EX-048 met Macondo SC-2 on rust champion (**D-048**); EX-047 depth-2 cap lane **STOP** (**D-047**). Optional follow-ups from session 53.

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| `oss-evidence` | Tighter Macondo evidence (new seeds, prereg **EX-049**); vault + `benchmark-seeds.md` | — |
| `oss-quackle` | Quackle install/protocol spike; first prefix only if harness is fair + ENABLE-aligned | `oss-evidence` (shared bench-external discipline) |
| `search-rust-depth2` | Rust `rollout_depth=2` on champion path so paired studies are not Python-slow | — (engineering; strength EX is separate) |
| `vault-governance` | Prereg, registry, decisions, checkpoints per `COMMS_PROTOCOL.md` | each EX module |

**Build order:**

1. `vault-governance` (per EX, interleaved)  
2. `oss-evidence` → optional parallel `oss-quackle` spike  
3. `search-rust-depth2` (can start after EX-049 prereg locked; no default promotion without adoption bar)

**Out of scope for S3:** CSW24, challenge mode, browser UI, champion default change without adoption, rerunning EX-043/048 seeds for claims.
