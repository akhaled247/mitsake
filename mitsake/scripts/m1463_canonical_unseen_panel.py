"""M1463 Macondo panel wrapper with opt-in canonical unseen ordering.

Passes all arguments through to ex043_macondo_panel; when
``--canonical-unseen-order`` is present, installs the explicit M1462 runtime
patch before any game starts and records the flag in the panel metadata.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.m1462_canonical_unseen import install_canonical_unseen
from scripts import ex043_macondo_panel as base_panel


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    canonical = "--canonical-unseen-order" in args
    if canonical:
        args = [item for item in args if item != "--canonical-unseen-order"]
        install_canonical_unseen()

    original_merge = base_panel.merge_external_scores

    def merge_with_canonical_marker(*call_args, **call_kwargs):
        report = original_merge(*call_args, **call_kwargs)
        report["search_canonical_unseen_order"] = canonical
        report["canonical_unseen_patch_module"] = (
            "m1462_canonical_unseen" if canonical else None
        )
        return report

    base_panel.merge_external_scores = merge_with_canonical_marker
    return base_panel.main(args)


if __name__ == "__main__":
    raise SystemExit(main())
