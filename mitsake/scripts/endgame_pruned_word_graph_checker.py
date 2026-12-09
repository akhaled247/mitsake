"""CLI for the endgame pruned-word-graph local correctness diagnostic.

Read-only. Does not start games, Macondo, or mutate native trie / lexicon files.
Never prints lexicon words.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.endgame_pruned_word_graph import (
    SCHEMA,
    provenance,
    run_m951_diagnostic,
    run_synthetic_fixture,
)


def _git_rev() -> tuple[str, bool]:
    try:
        rev = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(REPO),
            text=True,
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"],
                cwd=str(REPO),
                text=True,
            ).strip()
        )
        return rev, dirty
    except (OSError, subprocess.CalledProcessError):
        return "unknown", True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "session_checkpoints"
        / "2026-12-07-endgame-pruned-word-graph-diagnostic.json",
    )
    parser.add_argument("--skip-m951", action="store_true")
    args = parser.parse_args(argv)

    rev, dirty = _git_rev()
    payload = {
        "schema": SCHEMA,
        "provenance": provenance(rev, dirty),
        "synthetic": run_synthetic_fixture(),
    }
    if args.skip_m951:
        payload["m951"] = {"skipped": True, "inputs_ok": False, "fail_closed": False}
    else:
        payload["m951"] = run_m951_diagnostic()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    synthetic_ok = bool(payload["synthetic"]["completeness_ok"] and payload["synthetic"]["empty_board_ok"])
    m951 = payload["m951"]
    m951_ok = bool(m951.get("skipped") or (m951.get("inputs_ok") and m951.get("completeness_ok")))
    print(
        json.dumps(
            {
                "schema": SCHEMA,
                "out": str(args.out),
                "synthetic_completeness_ok": synthetic_ok,
                "m951_inputs_ok": m951.get("inputs_ok"),
                "m951_completeness_ok": m951.get("completeness_ok"),
                "m951_fail_closed": m951.get("fail_closed"),
                "m951_position_count": m951.get("position_count"),
                "m951_full_lexicon_word_count": m951.get("full_lexicon_word_count"),
                "m951_min_pruned_over_full_word_ratio": m951.get("min_pruned_over_full_word_ratio"),
                "m951_max_pruned_over_full_word_ratio": m951.get("max_pruned_over_full_word_ratio"),
            },
            indent=2,
        )
    )
    if not synthetic_ok:
        return 2
    if not args.skip_m951 and not m951_ok:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
