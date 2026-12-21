"""M-996 paired EX-043 panel wrapper: M-962 integrity + local search turn telemetry.

Loads the frozen ``m962_outcome_blind_panel`` module from the isolated worktree
(at HEAD ``cf6cd80f7ba9545256b1a399a4bfde6c51121958``) after SHA-256 verification,
reuses its runtime/helper validation/outcome-blind stdout, and extends argv gates for
turn JSONL with search public views and acting search-seat rack capture only.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

REQUIRED_HEAD = "cf6cd80f7ba9545256b1a399a4bfde6c51121958"
FROZEN_REFERENCE_REL = Path("mitsake") / "scripts" / "m962_outcome_blind_panel.py"
FROZEN_REFERENCE_SHA256 = "01c35edf2e741215e23d90d53845d2786d652d3e7e1bd8113b2b3e4d96e9de1a"
WRAPPER_PATH = Path(__file__).resolve()

M996IntegrityError = RuntimeError


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _path_option_from_argv(argv: Sequence[str], option: str) -> Path | None:
    for index, token in enumerate(argv):
        if token == option and index + 1 < len(argv):
            return Path(argv[index + 1])
        if token.startswith(f"{option}="):
            return Path(token.split("=", 1)[1])
    return None


def _flag_present(argv: Sequence[str], flag: str) -> bool:
    return any(token == flag or token.startswith(f"{flag}=") for token in argv)


def json_out_from_panel_argv(panel_argv: Sequence[str]) -> Path | None:
    return _path_option_from_argv(panel_argv, "--json-out")


def turn_jsonl_out_from_panel_argv(panel_argv: Sequence[str]) -> Path | None:
    return _path_option_from_argv(panel_argv, "--turn-jsonl-out")


def validate_m996_turn_telemetry_argv(panel_argv: Sequence[str]) -> Path:
    if json_out_from_panel_argv(panel_argv) is None:
        raise M996IntegrityError("M-996 requires --json-out")
    turn_jsonl = turn_jsonl_out_from_panel_argv(panel_argv)
    if turn_jsonl is None:
        raise M996IntegrityError("M-996 requires --turn-jsonl-out")
    json_out = json_out_from_panel_argv(panel_argv)
    assert json_out is not None
    if json_out.resolve() == turn_jsonl.resolve():
        raise M996IntegrityError("--json-out and --turn-jsonl-out must differ")
    if not _flag_present(panel_argv, "--include-search-public-views-in-turns"):
        raise M996IntegrityError("M-996 requires --include-search-public-views-in-turns")
    if not _flag_present(panel_argv, "--include-search-rack-in-turns"):
        raise M996IntegrityError("M-996 requires --include-search-rack-in-turns")
    if _flag_present(panel_argv, "--include-macondo-rack-in-turns"):
        raise M996IntegrityError("M-996 rejects --include-macondo-rack-in-turns")
    return turn_jsonl


def parse_wrapper_argv(argv: Sequence[str]) -> tuple[Path, list[str]]:
    parser = argparse.ArgumentParser(
        description="M-996 paired EX-043 runner (frozen M-962 wrapper + turn telemetry)",
    )
    parser.add_argument(
        "--isolated-worktree",
        type=Path,
        required=True,
        help="existing clean git worktree whose HEAD must be the frozen commit",
    )
    args, rest = parser.parse_known_args(list(argv))
    validate_m996_turn_telemetry_argv(rest)
    return args.isolated_worktree, rest


def frozen_reference_path(worktree: Path) -> Path:
    return worktree.resolve() / FROZEN_REFERENCE_REL


def load_frozen_reference_module(worktree: Path) -> tuple[Any, Path, str]:
    ref_path = frozen_reference_path(worktree)
    if not ref_path.is_file():
        raise M996IntegrityError(f"frozen reference wrapper missing: {ref_path}")
    ref_hash = sha256_file(ref_path)
    if ref_hash != FROZEN_REFERENCE_SHA256:
        raise M996IntegrityError(
            f"frozen reference wrapper sha256 {ref_hash} != {FROZEN_REFERENCE_SHA256}"
        )
    spec = importlib.util.spec_from_file_location("m996_frozen_m962_wrapper", ref_path)
    if spec is None or spec.loader is None:
        raise M996IntegrityError(f"cannot import frozen reference wrapper: {ref_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, ref_path, ref_hash


def build_m996_provenance(
    *,
    reference_wrapper_path: Path,
    reference_wrapper_sha256: str,
    turn_telemetry_jsonl: Path,
    base_provenance: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "required_head": REQUIRED_HEAD,
        "wrapper_path": str(WRAPPER_PATH),
        "wrapper_sha256": sha256_file(WRAPPER_PATH),
        "reference_wrapper_path": str(reference_wrapper_path.resolve()),
        "reference_wrapper_sha256": reference_wrapper_sha256,
        "turn_telemetry_jsonl": str(turn_telemetry_jsonl.resolve()),
        "include_search_public_views_in_turns": True,
        "include_search_rack_in_turns": True,
        "include_macondo_rack_in_turns": False,
        "m962_panel_provenance": dict(base_provenance),
    }


def attach_m996_provenance_to_json(
    json_out: Path,
    provenance: Mapping[str, Any],
    *,
    attach_provenance_to_json: Callable[[Path, Mapping[str, Any]], None],
    panel_integrity_error: type[BaseException],
    reference_wrapper_path: Path,
    reference_wrapper_sha256: str,
    turn_telemetry_jsonl: Path,
) -> None:
    attach_provenance_to_json(json_out, provenance)
    report = json.loads(json_out.read_text(encoding="utf-8"))
    if not isinstance(report, dict):
        raise panel_integrity_error("panel JSON is not an object")
    report["m996_provenance"] = build_m996_provenance(
        reference_wrapper_path=reference_wrapper_path,
        reference_wrapper_sha256=reference_wrapper_sha256,
        turn_telemetry_jsonl=turn_telemetry_jsonl,
        base_provenance=report.get("m962_provenance", provenance),
    )
    json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    worktree, panel_argv = parse_wrapper_argv(raw)
    turn_jsonl = turn_jsonl_out_from_panel_argv(panel_argv)
    if turn_jsonl is None:
        raise M996IntegrityError("M-996 requires --turn-jsonl-out")
    ref, ref_path, ref_hash = load_frozen_reference_module(worktree)

    json_out = json_out_from_panel_argv(panel_argv)
    original_parse = ref.parse_wrapper_argv
    original_attach = ref.attach_provenance_to_json
    original_main = ref.main

    def _parse(argv_in: Sequence[str]) -> tuple[Path, list[str]]:
        return parse_wrapper_argv(argv_in)

    def _attach(json_path: Path, provenance: Mapping[str, Any]) -> None:
        attach_m996_provenance_to_json(
            json_path,
            provenance,
            attach_provenance_to_json=original_attach,
            panel_integrity_error=ref.M962IntegrityError,
            reference_wrapper_path=ref_path,
            reference_wrapper_sha256=ref_hash,
            turn_telemetry_jsonl=turn_jsonl,
        )

    ref.parse_wrapper_argv = _parse  # type: ignore[method-assign]
    ref.attach_provenance_to_json = _attach  # type: ignore[method-assign]

    try:
        return int(original_main(raw))
    finally:
        ref.parse_wrapper_argv = original_parse  # type: ignore[method-assign]
        ref.attach_provenance_to_json = original_attach  # type: ignore[method-assign]


if __name__ == "__main__":
    raise SystemExit(main())