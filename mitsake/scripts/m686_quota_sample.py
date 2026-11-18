"""Bounded first-ten quota sampler for M686 public-root cohort construction."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake/scripts"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-686_implementation_freeze.json"
OUT = EXP / "M-686_public_cohort.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if data.get("status") != "FROZEN_PRE_COLLECTION" or recorded != actual:
        raise SystemExit("M686 freeze missing or checksum-invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M686 frozen source changed: {item['path']}")
    return data


def main() -> None:
    frozen = verify_freeze()
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M686 cohort: {OUT}")
    from m684_generation_feasibility import GeneratorAgent
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon
    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    roots, games = {"development": [], "heldout": []}, {"development": [], "heldout": []}
    started = time.monotonic()
    for stage, low, high in (("development", 6860001, 6860250),
                             ("heldout", 6861001, 6861250)):
        if stage == "heldout" and len(roots["development"]) != 10:
            raise RuntimeError("M686 heldout cannot start before complete development quota")
        for seed in range(low, high + 1):
            if len(roots[stage]) >= 10:
                break
            game = Game.new(lexicon, seed=seed)
            captured, rows = [False], []
            agents = [GeneratorAgent(
                game, RandomAgent(seed=seed * 2 + player), seed,
                "state_directed", captured, rows,
            ) for player in range(2)]
            play_match(game, lambda player: agents[player], max_turns=120)
            game.assert_tile_invariant()
            if not game.over:
                raise RuntimeError(f"M686 incomplete game at seed {seed}; retire both blocks")
            games[stage].append({"seed": seed, "terminal": True,
                                 "end_reason": game.end_reason,
                                 "plies": len(game.history), "eligible": captured[0]})
            if captured[0]:
                if len(rows) != 1:
                    raise AssertionError("M686 must capture exactly one first eligible root")
                roots[stage].append(rows[0])
            if len(games[stage]) % 25 == 0:
                print(f"M686 {stage}: games={len(games[stage])}; "
                      f"eligible={len(roots[stage])}/10; elapsed={time.monotonic()-started:.1f}s",
                      flush=True)
        if len(roots[stage]) != 10:
            payload = {
                "experiment": "M686", "status": "QUOTA_FAILURE",
                "stage": stage, "eligible_count": len(roots[stage]),
                "games_used": len(games[stage]), "games": games,
                "roots": roots,
                "implementation_freeze_sha256": digest(FREEZE),
                "retire_full_seed_blocks": True,
            }
            OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(payload, indent=2))
            return
        print(f"M686 {stage} quota frozen: 10 roots from {len(games[stage])} games", flush=True)

    payload = {
        "experiment": "M686", "status": "COHORT_FROZEN",
        "implementation_freeze_sha256": digest(FREEZE),
        "seed_frames": {"development": [6860001, 6860250],
                        "heldout": [6861001, 6861250]},
        "games_used": {key: len(value) for key, value in games.items()},
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "games": games, "roots": roots,
    }
    payload["cohort_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(json.dumps({"status": payload["status"], "games_used": payload["games_used"],
                      "cohort_sha256": payload["cohort_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
