# M1444 attempt 02: v1.0.8 shell command incompatibility

The M1444 smoke exited before producing a game result. Macondo v1.0.8 started, printed its version, then returned code 1 because its shell does not recognize the v0.13.8 `script <lua-file>` command. No move or outcome was produced. The Python traceback and shell output were captured in the M1444 attempt 02 tool output.

The follow-up uses the already-local HASTY CGP helper. `.tools/cgp-helper-v108-build/go.mod` requires `github.com/domino14/macondo v1.0.8`; the v1.0.8 unpacked bundle contains the needed strategy data. This is a protocol adapter correction, with the original smoke seed and checks retained.
