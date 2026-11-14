# M503 failure: Macondo asset path inherited from user config

M503 failed on its first game after the Macondo helper attempted to load the transformer model from the user's configured v0.13.8 data directory. The cgo-1p2 helper path, timeout override, and one-thread variable were present, but the helper's Viper `data-path` remained inherited from `%APPDATA%/macondo/config.yaml`.

In Macondo v0.13.9, Viper maps `data-path` to `MACONDO_DATA_PATH`. `MACONDO_DIR` is a separate helper root variable and does not override that config key. The launch omitted `MACONDO_DATA_PATH`.

- Retire all seeds 20268978-20269077; do not reuse them.
- No game completed; preserve the partial turn JSONL and stderr/console failure.
- No paired or strength analysis was performed.
- This is a local configuration failure, not evidence about Mitsake or the seat-asymmetry hypothesis.

Corrective action: set `MACONDO_DATA_PATH=C:/GitHub/scrabble/.tools/macondo-v0.13.9/data` explicitly, verify the model resolves from that directory, and preregister a fresh M504 cohort.
