"""M819: post-hoc candidate-support accounting on the frozen M816 states."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"

import scrabble_native
from scrabble_engine.agents import _rank_search_candidates, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault"
OUT = VAULT / "external_runs" / "M819"
PREREG = VAULT / "experiments" / "M-819_root_candidate_support_audit_preregistration.md"
POSITIONS = VAULT / "external_runs" / "M816" / "m816_positions.json"
RESULTS_816 = VAULT / "external_runs" / "M816" / "m816_results.json"
FREEZE = OUT / "m819_source_freeze.json"
RESULTS = OUT / "m819_root_candidate_support_results.json"
MANIFEST = OUT / "m819_artifact_manifest.json"
WIDTHS = (12, 24, 48)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M819 artifact: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def canonical_action(action: dict) -> dict:
    return {
        "kind": action.get("kind"),
        "placements": action.get("placements", []),
        "exchange": action.get("exchange", []),
    }


def canonical_move(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        "exchange": list(move.exchange),
    }


def source_freeze() -> dict:
    paths = [
        PREREG,
        Path(__file__).resolve(),
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "lexicon.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        Path(scrabble_native.__file__).resolve(),
        POSITIONS,
        RESULTS_816,
        Path(default_lexicon_path()).resolve(),
    ]
    records = []
    for path in paths:
        if not path.is_file():
            raise RuntimeError(f"required M819 input missing: {path}")
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = str(path)
        records.append({"path": label, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {
        "experiment": "M819",
        "frozen_before_candidate_support_analysis": True,
        "files": records,
        "widths": list(WIDTHS),
        "pools": ["equity_score_union", "equity"],
        "scope": "descriptive post-hoc M816 action-support audit; no Macondo invocation or new data",
    }


def action_ranks(plays, view, action: dict, pool: str) -> dict:
    target = canonical_action(action)
    if target["kind"] == "pass":
        return {"legal": True, "match_count": 1, "ranks": [1]}
    ranking = []
    for width in (*WIDTHS, len(plays)):
        ranked = _rank_search_candidates(plays, view, candidates=width, candidate_pool=pool)
        matches = [i + 1 for i, move in enumerate(ranked) if canonical_move(move) == target]
        ranking.append({"width": width, "rank": min(matches) if matches else None, "included": bool(matches), "matching_variants": matches})
    return {"legal": any(canonical_move(move) == target for move in plays), "by_width": ranking}


def manifest() -> dict:
    paths = [PREREG, FREEZE, RESULTS, Path(__file__).resolve()]
    files = []
    for path in paths:
        if path.is_file():
            files.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return {"experiment": "M819", "files": files, "generated_after_analysis": True}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("M819 preregistration or Rust engine missing")
    if any(path.exists() for path in (FREEZE, RESULTS, MANIFEST)):
        raise SystemExit("refusing to overwrite M819 artifacts")
    if not POSITIONS.is_file() or not RESULTS_816.is_file():
        raise SystemExit("frozen M816 positions or result reference missing")
    lexicon = get_cached_lexicon(default_lexicon_path())
    if args.preflight:
        print(json.dumps({
            "experiment": "M819", "preflight": "PASS", "engine": "rust",
            "states": 8, "candidate_rankings": 0, "macondo_invocations": 0,
            "new_seeds": 0, "cloud_transfer": False,
        }, sort_keys=True))
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    write_once(FREEZE, source_freeze())
    position_data = json.loads(POSITIONS.read_text(encoding="utf-8"))["positions"]
    result_data = json.loads(RESULTS_816.read_text(encoding="utf-8"))["rows"]
    if len(position_data) != 8 or len(result_data) != 8:
        raise RuntimeError("M819 requires exactly eight M816 position/reference pairs")

    rows = []
    for index, (position, result) in enumerate(zip(position_data, result_data, strict=True)):
        if result["index"] != index or result["seed"] != position["seed"]:
            raise RuntimeError("M816 position/result ordering or seed mismatch")
        state = copy.deepcopy(position["state"])
        game = Game.from_dict(state, lexicon)
        if game.bag or not 7 <= len(game.racks[0]) + len(game.racks[1]) <= 10:
            raise RuntimeError("M816 position escaped registered M819 bag/tile eligibility")
        before = game.to_dict()
        view = game.public_view(game.turn)
        plays = generate_plays(view.board, view.rack, lexicon)
        reference = result["macondo"]["action"]
        if not any(canonical_move(move) == canonical_action(reference) for move in plays) and reference.get("kind") != "pass":
            raise RuntimeError(f"cached Macondo reference action is not legal in M816 state {index}")
        support_union = action_ranks(plays, view, reference, "equity_score_union")
        support_equity = action_ranks(plays, view, reference, "equity")
        if game.to_dict() != before:
            raise RuntimeError("candidate ranking mutated the game state")
        rows.append({
            "index": index,
            "seed": position["seed"],
            "turn_index": position["turn_index"],
            "legal_root_plays": len(plays),
            "reference_action": canonical_action(reference),
            "reference_match_count": sum(canonical_move(move) == canonical_action(reference) for move in plays),
            "reference_in_equity_score_union_top12": support_union["by_width"][0]["included"] if reference.get("kind") != "pass" else True,
            "equity_score_union": support_union,
            "equity_top12": {"legal": support_equity["legal"], **({"included": True, "rank": 1} if reference.get("kind") == "pass" else support_equity["by_width"][0])},
            "default_action_matches_reference": canonical_action(result["control"]["action"]) == canonical_action(reference),
            "bagless_action_matches_reference": canonical_action(result["treatment"]["action"]) == canonical_action(reference),
            "candidate_actions_legal": True,
            "state_unchanged": True,
        })
        print(json.dumps({
            "position": index,
            "seed": position["seed"],
            "support_top12": rows[-1]["reference_in_equity_score_union_top12"],
            "rank_all_union": support_union["by_width"][-1]["rank"] if reference.get("kind") != "pass" else 1,
            "default_agrees": rows[-1]["default_action_matches_reference"],
            "bagless_agrees": rows[-1]["bagless_action_matches_reference"],
        }, sort_keys=True), flush=True)

    summary = {
        "experiment": "M819",
        "status": "COMPLETE_EXPLORATORY_SUPPORT_AUDIT",
        "positions": len(rows),
        "reference_actions_legal": all(row["equity_score_union"]["legal"] for row in rows),
        "reference_supported_top12_count": sum(row["reference_in_equity_score_union_top12"] for row in rows),
        "default_reference_agreements": sum(row["default_action_matches_reference"] for row in rows),
        "bagless_reference_agreements": sum(row["bagless_action_matches_reference"] for row in rows),
        "rows": rows,
        "interpretation_limit": "post-hoc descriptive n=8; Macondo policy decisions are not exact optimal actions or independent strength evidence",
        "macondo_invocations": 0,
        "new_seeds": 0,
        "cloud_transfer": False,
    }
    write_once(RESULTS, summary)
    write_once(MANIFEST, manifest())
    print(json.dumps({key: summary[key] for key in (
        "status", "positions", "reference_supported_top12_count",
        "default_reference_agreements", "bagless_reference_agreements",
    )}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
