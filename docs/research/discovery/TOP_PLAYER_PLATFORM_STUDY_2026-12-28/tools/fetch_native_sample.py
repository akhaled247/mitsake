#!/usr/bin/env python3
"""Fetch a small, separately-labelled Woogles-native sample for TheScrabblePlayer100.

This account is identity-caveated: its profile self-reports "Nigel Richards",
but that is not independent verification and its recent games are reported
separately from the cross-tables annotated Nigel corpus. Requests are paced and
Retry-After is honoured. Raw GCG stays in the local untracked cache.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

STUDY_ID = "TOP_PLAYER_PLATFORM_STUDY_2026-12-28"
USER_AGENT = "Mitsake-public-research/1.0 (observational study; contact local repository owner)"
WOOGLES_API = "https://woogles.io/api/"
DEFAULT_CACHE = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Temp" / "opencode" / "top_player_study" / "raw"
ACCOUNT = "TheScrabblePlayer100"


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def log(cache: Path, rec: dict):
    with (cache / "manifest.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def post(path: str, body: dict, timeout: int = 35) -> tuple[int, bytes]:
    req = urllib.request.Request(
        WOOGLES_API + path,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def fetch(cache: Path, path: str, body: dict, out_path: Path, purpose: str, delay: float, last_ref: list[float], max_attempts: int = 10):
    if out_path.exists() and out_path.stat().st_size > 0:
        return json.loads(out_path.read_text(encoding="utf-8")), True
    last_err = None
    for attempt in range(max_attempts):
        wait = last_ref[0] + delay - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            status, raw = post(path, body)
            last_ref[0] = time.time()
            parsed = json.loads(raw.decode("utf-8"))
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(raw)
            log(cache, {
                "fetched_at": utcnow(), "study": STUDY_ID, "purpose": purpose,
                "platform": "woogles-native", "method": "POST", "endpoint": WOOGLES_API + path,
                "request": body, "status": status, "bytes": len(raw),
                "sha256": sha256_bytes(raw), "cache_path": str(out_path),
                "license_note": "Public Woogles API, no auth; raw cached locally, not redistributed.",
            })
            return parsed, False
        except urllib.error.HTTPError as e:
            last_err = e
            body_txt = e.read().decode("utf-8", "replace")[:300]
            if e.code == 429:
                ra = e.headers.get("Retry-After")
                sleep_s = float(ra) if ra and ra.replace(".", "", 1).isdigit() else min(30.0, 4.0 * (attempt + 1))
                log(cache, {
                    "fetched_at": utcnow(), "study": STUDY_ID, "purpose": purpose,
                    "platform": "woogles-native", "method": "POST", "endpoint": WOOGLES_API + path,
                    "request": body, "status": 429, "retry_after": sleep_s, "body": body_txt,
                })
                time.sleep(sleep_s + 0.75)
                continue
            raise RuntimeError(f"Woogles {path} HTTP {e.code}: {body_txt}") from e
        except Exception as e:
            last_err = e
            time.sleep(min(20.0, 2.0 * (attempt + 1)))
    raise RuntimeError(f"Woogles {path} failed after {max_attempts} attempts: {last_err}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--delay", type=float, default=6.2)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    cache = args.cache_dir
    recent_path = cache / "meta" / f"recent_{ACCOUNT}.json"
    recent = json.loads(recent_path.read_text(encoding="utf-8"))
    games = recent.get("game_info", [])
    if args.limit:
        games = games[:args.limit]
    out_dir = cache / "woogles_native_gcg"
    out_dir.mkdir(parents=True, exist_ok=True)
    last_ref = [0.0]
    failures = []
    fetched = 0
    cached = 0
    for i, gi in enumerate(games, 1):
        gid = gi.get("game_id")
        if not gid:
            continue
        out_path = out_dir / f"{gid}.json"
        try:
            resp, was_cached = fetch(cache, "game_service.GameMetadataService/GetGCG", {"game_id": gid},
                                     out_path, f"native_gcg:{gid}", args.delay, last_ref)
            if was_cached:
                cached += 1
            else:
                fetched += 1
            gcg = resp.get("gcg", "")
            players = gi.get("players", [])
            players_sorted = sorted(players, key=lambda p: 0 if p.get("first") else 1)
            out_path.write_text(json.dumps({
                "game_id": gid,
                "gcg": gcg,
                "lexicon": (gi.get("game_request") or {}).get("lexicon", ""),
                "player_names": [p.get("nickname", "") for p in players_sorted],
                "players": players,
                "scores": gi.get("scores"),
                "winner": gi.get("winner"),
                "created_at": gi.get("created_at"),
                "game_end_reason": gi.get("game_end_reason"),
                "game_request": gi.get("game_request"),
                "manifest_meta": {
                    "fetched_at": utcnow(),
                    "identity_caveat": "TheScrabblePlayer100 profile self-reports Nigel Richards; not independently verified.",
                },
            }, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{i}/{len(games)} {gid} bytes={len(gcg)} lexicon={(gi.get('game_request') or {}).get('lexicon', '')}", flush=True)
        except Exception as e:
            failures.append({"game_id": gid, "error": str(e)})
            print(f"FAIL {gid}: {e}", flush=True)
    summary = {
        "completed_at": utcnow(),
        "account": ACCOUNT,
        "requested_games": len(games),
        "fetched": fetched,
        "cached": cached,
        "failures": failures,
    }
    (cache / "native_fetch_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
