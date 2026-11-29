# M779 amendment 01: exact loaded-extension check

Before any reserved seed invocation, a seedless panel `--help` smoke found that the loader compared `scrabble_native.__file__` (package initializer) to the compiled extension path. The first source freeze is retained as a preseed failed check. The loader now imports `scrabble_native.scrabble_native`, compares the resolved module path and hash, and only then launches the panel. No game or seed was run and no experimental arm or gate changed. The corrected freeze is `M-779_source_freeze_02.json`; seeds remain RESERVED_NOT_INVOKED.
