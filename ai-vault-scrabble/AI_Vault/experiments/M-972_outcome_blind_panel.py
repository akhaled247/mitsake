"""M-972 bridge to the existing outcome-blind panel with isolated native loading.

No score/play fields are printed or inspected here. The underlying M-962
wrapper supplies per-game helper trace/CPU accounting and context-error gates.
"""
from __future__ import annotations

import os
import sys
import importlib.util
from pathlib import Path

BASE_WRAPPER = Path(__file__).resolve().parents[3] / "mitsake" / "scripts" / "m962_outcome_blind_panel.py"
spec = importlib.util.spec_from_file_location("m972_base_wrapper", BASE_WRAPPER)
if spec is None or spec.loader is None:
    raise RuntimeError(f"cannot load base wrapper {BASE_WRAPPER}")
panel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(panel)

SITE = Path(os.environ["MITSAKE_ISOLATED_NATIVE_SITE"]).resolve()
NATIVE = SITE / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
_configure = panel.configure_worktree_runtime
_attach = panel.attach_and_validate_game_telemetry


def configure(mitsake_root: Path) -> dict[str, str]:
    runtime = _configure(mitsake_root)
    if not NATIVE.is_file():
        raise panel.M962IntegrityError(f"isolated native extension missing: {NATIVE}")
    sys.path.insert(0, str(SITE))
    return runtime


def resolve_native(_mitsake_root: Path, _interpreter: Path) -> Path:
    if not NATIVE.is_file():
        raise panel.M962IntegrityError(f"isolated native extension missing: {NATIVE}")
    loaded = sys.modules.get("scrabble_native.scrabble_native")
    if loaded is not None and Path(loaded.__file__).resolve() != NATIVE:
        raise panel.M962IntegrityError("native extension loaded outside M-972 isolated site")
    return NATIVE


def attach(row, helper_records, mitsake_cpu):
    row = _attach(row, helper_records, mitsake_cpu)
    for wall_ms in row["macondo_bestplay_wall_ms_by_decision"]:
        if wall_ms > 10_000:
            raise panel.M962IntegrityError("Macondo BestPlay exceeded 10000 ms")
    for wall_ms in row["full_decision_wall_ms_by_decision"]:
        if wall_ms > 10_000:
            raise panel.M962IntegrityError("Mitsake decision exceeded 10000 ms")
    return row


panel.configure_worktree_runtime = configure
panel.resolve_native_extension = resolve_native
panel.attach_and_validate_game_telemetry = attach

if __name__ == "__main__":
    raise SystemExit(panel.main())
