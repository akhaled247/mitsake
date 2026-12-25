# M1388 protocol amendment 03 - deterministic LEVEL5 reply pick, terminal lookup fix (pre-outcome)

Two pre-outcome issues were found after attempt 02 and the retained side process. First, `_level5_mix_pick` seeded its RNG with Python's salted `hash(rack_key) [...]`, so the chosen top-three reply (and therefore the root policy) varied across processes. Attempt 02 recorded zero action changes; a concurrent pre-outcome invocation with a different hash seed reached the terminal branch, confirming nondeterminism. Neither invocation opened any world or outcome; the partial attempt-02 lock and zero-row progress are retained as attempt-02 artifacts and excluded.

Second, the terminal continuation loop referenced `_moves` on the public root rather than the locked row; that path would fail once action changes existed.

Corrections: `_level5_mix_pick` now seeds from SHA-256 of a canonical encoding of the sampled rack key (weights, mixture definition, and policy semantics unchanged). The terminal loop reads the locked row's move. A regression assertion pins cross-process golden outputs. No roots, arms, criteria, seeds, worlds, or mixture weights changed. All four previous M1388 runs stopped before outcomes/worlds, so the registered roots and engine seed block are reused with deterministic behavior and source freeze refreshed.

Prior runner SHA-256: 59a627d8504fa1a96784b08e67b34c92c7f9081e5d1c90ce04b741cca0468272
Prior agents SHA-256: 0646e7a8bcd52cf8c664d78a3e923688027a76775eac6811fc31e91a40fd0cc1
Corrected runner SHA-256: 0454b98ce19ee5c209a2b4c85da1cb3c33db98d5d0e51b5055155d49c90ab3a6
Corrected agents SHA-256: cca8b8eedcec3abf751ea0b011a34c07024c963ca034cdda5f61cc9929096c10
