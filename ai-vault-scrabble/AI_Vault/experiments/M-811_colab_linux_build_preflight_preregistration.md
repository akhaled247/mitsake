# M811 preregistration: Colab Linux build preflight without lexicon data

**Status:** registered before packaging inputs. **Class:** cross-platform build/runtime feasibility only. **Competitive status:** no game, opponent process, or seed. No NWL23 data will be transferred for this experiment.

## Hypothesis

Mitsake's current Python/Rust sources and the repository's pinned Macondo v0.13.9 CGP helper source can build in one requested Colab T4 Linux runtime with Python 3.13 and Go 1.27.2. The built extension should import, and the EX-043 CLI should expose the M810 bagless option. This will establish a potential same-runtime execution path without determining Macondo asset readiness or strength.

## Frozen scope

- Upload only an explicit source archive containing Mitsake Python/Rust code, panel CLI, Cargo lock/manifests, helper Go source/module, and its local deterministic `frand` dependency.
- Exclude `.git`, all lexicon directories/files, Macondo binaries/data/assets, match artifacts, seed ledgers, and unrelated experiments.
- Record archive SHA-256 and included-path manifest before upload.
- Use requested GPU `T4`; do not silently substitute another runtime. Install pinned Go 1.27.2 and record Python/Rust/Cargo/maturin/Go versions plus `platform`, processor/CPU-affinity and GPU identity.
- Build Mitsake native extension in release mode, import it, build helper with `CGO_ENABLED=0`, and run only `ex043_macondo_panel.py --help`.
- Export build log and a compact JSON result; allow runtime cleanup and verify it.

## Gates and stop rules

Pass only if archive contents match the allowlist and contain no lexicon/asset paths, all builds/import/help succeed, the requested T4 is observed, outputs are recovered, and cleanup is confirmed. Any package/build failure stops without installing arbitrary replacements or changing toolchain versions. No Macondo helper invocation, game, official seed, or strategic outcome is permitted.

## Provenance and continuation

Macondo helper source/module is pinned at v0.13.9 per local M794 binary build metadata; Macondo is GPL-3.0. No upstream source is copied into Mitsake. Colab is used only as a transient build host. This preflight does not establish permission to transfer NWL23 or compiled lexicon assets. After success, separately resolve NWL23 cloud-processing rights and determine whether Macondo's pinned runtime/data can be built/recovered portably. Do not reserve official seed 20297485 until a frozen zero-game panel preflight and data-rights check pass.
