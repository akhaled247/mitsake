# Modulator compatibility report (OpenCode v2.6.7)

Audit date: 2026-12-26. Repository:
https://github.com/PathGuided/modulator inspected at commit
`34d29093a195fa739ad651286458b65980e91d4c` (clone in temp; Apache-2.0,
package version `0.1.0`). **No Modulator plugin, config, npm package, global
config edit, auth change, or session restart was performed.**

## Installed environment

- OpenCode: **v2.6.7** (matches Modulator's documented verified OpenCode 2.x
  version `2.6.7`).
- Local plugin config at audit time (historical opencode-free-setup path; default OpenCode migration completed 2026-12-30): `C:\GitHub\opencode-free-setup\config\opencode.json`
  contained only the existing auto-fallback plugin; no `modulator` entry.
- Project has no `.opencode/plugins` and no `.modulator/` directory.
- Node.js: `v22.17.0`; Modulator `package.json` requires `>=22.19.0`.
- Modulator docs: OpenCode 2.x loads a **local plugin only from a folder** named
  in the **global** config (not `plugin.mjs`). Moving sessions to another folder
  can drop project-only plugin config; global config is required for continuity.

## Verified OpenCode 2.x adapter capabilities (from source/docs + offline check)

Executed isolated offline check (no OpenCode plugin activation):
`buildOpenCode2AdapterCapabilities()` returned adapter `opencode2` v2.0.0:
`tell=true`, `refuse_call=true`, `change_output=true`, `refuse_finish=true`,
`change_input=false`, `isolated_review=false`, `cancel_observation=false`.
Offline `node --test test/opencode-v2-adapter.test.mjs`: **16 passed, 1 skipped**
(live OpenCode test skipped; Node v22.17 below package engine requirement).

- `tell`: system-prompt start prefix + tail reminders on tool results/errors.
- `refuse_call`: blocks tool calls before execution, including subagent/execute
  calls.
- `change_output`: shortens large tool output and stores full output under state
  directory `scratch/`.
- `refuse_finish`: available from OpenCode 2.6.7 via experimental idle hook;
  completion gates hold finish open for same file state, capped; later 2.x
  releases could change experimental hook silently.
- `change_input`: false (cannot rewrite tool input).
- `isolated_review`: **false**. Modulator does **not** start an isolated reviewer
  process on OpenCode 2.x; `fresh-self-review` is off (README: 17/23 universal
  rules on OpenCode 2.x). Standalone `modulator witness` exists but needs `pi`
  on PATH and separate provider billing, so it is not verified compatible with
  OpenCode Go subscription auth.
- `cancel_observation`: false; abort vs timeout not distinguished.
- Time-limit rules are off on OpenCode 2.x because OpenCode backgrounds shell
  commands after 120s.
- Tool-name mapping: `bash` rules apply to OpenCode `shell`; `edit` rules apply
  to `patch` per named file.
- Prompt caching: start prefix is intended stable; mid-session reminders append
  at turn tail; silent mode evaluates/records with zero prompt/tool mutation.
  Config docs state compaction can lose reminders; OpenCode 2.6.7 keeps recent
  tool-result text so a reminder may appear twice (source-inspected, not live
  tested here). `opencode reload`/plugin activation effects not tested because
  activation is not authorized.
- Records/state: `OPENCODE_MODULATOR_STATE_DIR` must be outside checkout; trust
  store and JSONL records stay local by default; delivered messages/refusals
  reach configured model provider.
- Profiles: `profiles/deepseek-official-v2.profile.json` matches provider
  `deepseek`, model `deepseek/deepseek-flash`, wire `openai-completions`;
  `deepseek-isoquant-v2.profile.json` matches `isoquant/deepseek-v4.1-flash`.
  **Neither matches `opencode-go/deepseek-v4.1-flash`.** DeepSeek profiles use
  max thinking ambient/build/review; do not copy blindly; no universal
  frontier-equivalence evidence.
- Stack packs: bundled `packs/stack/go/pack.json`
  (`go-check-before-finish`, `go-generate`, `go-module-drift`,
  `go-generated-edit`), plus `python-pytest` and `rust` packs; no Scrabble packs.
- Dependencies: `package.json` dependencies include
  `@pathguided/agent-eval` from a GitHub tarball and peer deps for Pi; plugin
  code itself is described as pure Node ESM zero external deps. Installing the
  package/CLI or shelling out still needs dependency/approval handling.

## Verdict

- **Compatible adapter exists:** `opencode2` explicitly supports OpenCode
  `2.6.7`; capabilities are verified in source/docs and offline adapter tests.
- **Not installed / not authorized:** executable plugin activation, global
  config edit, dependency install, Node upgrade (22.17 -> >=22.19), restart, and
  any paid review/witness routing are outside current authorization. No claim is
  made that disabled features are available.
- **Methodologies adapted locally instead:** requirements-to-test matrix,
  completion evidence gate, test discrimination/mutation probe, diff audit,
  event-triggered concise verification reminders, fresh-context review packets,
  bounded repair, risk tiers, local benchmark fixtures.

## Proposed configuration (do not apply until user authorizes)

Prerequisites: Node >=22.19.0; inspect/approve any package/dependency install;
confirm OpenCode Go plus free models are sufficient for review; decide restart
timing at safe boundary; preserve prompt-cache expectations.

1. Add Modulator folder to **global**
   `C:\Users\abdul\.config\opencode\opencode.json` (historical audit path: `C:\GitHub\opencode-free-setup\config\opencode.json`):
   ```json
   { "plugins": ["C:/path/to/modulator/src/adapters/opencode"] }
   ```
   (preserve existing plugins array entry; verify actual OpenCode 2.6.7 schema
   uses `plugins` with folder path; do not guess package name).
2. Keep `OPENCODE_MODULATOR_ROLE=build` only if finish gates/recovery desired;
   keep `OPENCODE_MODULATOR_MODE=silent` for initial audit (zero mutation).
3. Set `OPENCODE_MODULATOR_DISABLE_RULES` to disable any unsupported stack
   rule; use `modulator explain --adapter opencode2 --json` before activation.
4. Set `OPENCODE_MODULATOR_STATE_DIR` outside repo; never store secrets.
5. Do **not** enable witness/second-look/cross-model review unless billing route
   is verified as included/free; OpenCode 2.x already lacks automatic isolated
   review.

Until authorized, rely on project-local skills/scripts + deterministic local
checks.
