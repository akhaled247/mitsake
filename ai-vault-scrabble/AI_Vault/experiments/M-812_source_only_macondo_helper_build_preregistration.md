# M812 preregistration: source-only Macondo helper build

**Class:** runtime/correctness infrastructure only; not a substantive strategy experiment and does not alter the policy family streak. **No games or seeds.** Registered after M811's helper dependency failure and asset-scope incident, before packaging this candidate source archive.

## Hypothesis

The context-bound Macondo v0.13.9 Go helper can compile on the requested Colab T4 against an explicitly packaged, hash-verified Go-source-only copy of the exact local Macondo dependency, with no Macondo module download and no Macondo data/model/lexicon/binary/test fixtures present. The only required source divergence from upstream v0.13.9 is expected in `ai/bot/bot_player.go` and `ai/bot/elite.go`; verify this against the local source/module cache before packaging.

## Frozen source and transfer scope

- Include the helper's `.go`, `go.mod`, and `go.sum`; the local seedable `frand` Go dependency and license; Macondo's non-test `.go` source, `go.mod`, `go.sum`, and GPL license; only additional source resources proven necessary by a compile error and preregistered before any subsequent upload.
- Explicitly exclude every `data/`, `testdata/`, fixture, model, lexicon asset, dictionary/bag binary, executable, and compiled object. No M811 Go module cache or downloaded module archive may be reused or transferred.
- Create and inspect a per-file allowlist/hash manifest and a source archive hash locally; verify every member/hash and the same forbidden-path/suffix denylist remotely before extraction.
- Pin Go 1.27.2 using the official Linux AMD64 archive SHA-256 recorded in M811. Build with `CGO_ENABLED=0`, `-p 2`, and the local source `replace` for `github.com/domino14/macondo`; explicitly fail if Go attempts to download Macondo. Other Go dependencies remain checksum-locked by the helper's `go.sum` and may resolve from Go's module mirror.
- Request T4, record hardware/toolchain/source hashes and compile output, download result/log, and confirm cleanup.

## Pass/fail criteria

Pass only if the source archive exactly matches its manifest, no forbidden asset exists in the archive or extracted tree, the Macondo module resolves to the packaged local path, the helper builds, output hashes are recovered, and Colab cleanup is confirmed. Any Macondo module download, denied asset, hash mismatch, or compile failure is a fail/stop; do not add source files after observing the build error without a preregistered scope amendment. This build does not establish authority to process NWL23 or Macondo lexicon assets in cloud and does not authorize a match or seed reservation.

## M811 evidence and provenance

M811's remote compiler reported missing `bot.InferenceDiagnostics` and `BotTurnPlayer.LastInferenceDiagnostics` when using public Macondo v0.13.9. Local byte comparison of all 211 non-test Go files found exactly two differing files: the two named above. Local and cached upstream copies both identify module v0.13.9. Macondo's module license is GPL-3.0; include `LICENSE.md` and retain attribution. The M811 failure also showed that implicit Go module resolution transfers the module's `data/` tree; M812 forbids that resolution path.

## Stop and continuation

No strategy inference, game, or seed is permitted. If the source-only helper compiles, separately resolve NWL23 cloud-use rights and finish Macondo/Linux telemetry preflight before any competitive screen. Keep seed 20297485 unreserved. If source-only compilation fails, preserve the exact missing paths and stop this cloud build path rather than fetching assets.
