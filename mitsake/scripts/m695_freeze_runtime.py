"""Hash the M695 online adapter, native evaluator, tests and local pilot."""
from __future__ import annotations

import hashlib
import json
import argparse
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MITSAKE = REPO / "mitsake"
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCES = (
    "scrabble_engine/agents.py",
    "scrabble_engine/robust_reply_online.py",
    "scrabble_engine/robust_reply_policy.py",
    "scrabble_engine/robust_reply_diagnostic.py",
    "scrabble_engine/native_bridge.py",
    "scrabble_engine/macondo_match.py",
    "scripts/ex043_macondo_panel.py",
    "scripts/m695_runtime_pilot.py",
    "scripts/m695_freeze_runtime.py",
    "tests/test_robust_reply_online.py",
    "scrabble_native/Cargo.toml",
    "scrabble_native/src/lib.rs",
    "scrabble_native/src/search.rs",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="")
    args = parser.parse_args()
    from m695_runtime_pilot import SEEDS
    import scrabble_native
    from importlib.util import find_spec

    package_path = Path(scrabble_native.__file__).resolve().parent
    native_spec = find_spec("scrabble_native.scrabble_native")
    if native_spec is None or native_spec.origin is None:
        raise RuntimeError("cannot locate the installed native extension binary")
    module_path = Path(native_spec.origin).resolve()
    files = {str(Path(path)): sha256(MITSAKE / path) for path in SOURCES}
    prereg = VAULT / "M-695_compute-capped_minimax-regret_reply_preregistration.md"
    files["vault-preregistration"] = sha256(prereg)
    files[".venv-native-extension"] = sha256(module_path)
    files[".venv-native-package-init"] = sha256(package_path / "__init__.py")
    aggregate = hashlib.sha256(
        "\n".join(f"{name} {digest}" for name, digest in sorted(files.items())).encode()
    ).hexdigest()
    record = {
        "experiment": "M695",
        "stage": "local_runtime_source_freeze",
        "files": files,
        "pilot_seed_frame": list(SEEDS),
        "installed_native_extension_path": str(module_path),
        "aggregate_sha256": aggregate,
        "note": (
            "Freeze before local seed frame 6951051-6951054; any source edit invalidates this pilot authorization."
            if args.label == "retry5"
            else
            "Freeze before local seed frame 6951041-6951044; any source edit invalidates this pilot authorization."
            if args.label == "retry4"
            else "Freeze before local seed frame 6951031-6951034; any source edit invalidates this pilot authorization."
            if args.label == "retry3"
            else
            "Freeze before local seed frame 6951021-6951024; any source edit invalidates this pilot authorization."
            if args.label == "retry2"
            else "Freeze before local seed frame 6951011-6951014; any source edit invalidates this pilot authorization."
            if args.label == "retry1"
            else "Freeze before local seed frame 6951001-6951004; any source edit invalidates this pilot authorization."
        ),
    }
    suffix = f"_{args.label}" if args.label else ""
    output = VAULT / f"M-695_runtime_freeze{suffix}.json"
    output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
