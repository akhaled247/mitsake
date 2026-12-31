#!/usr/bin/env python3
"""Fetch public annotated-game metadata and raw GCG for the top-player study.

Retrieval policy:
- Woogles public ConnectRPC/JSON API (no authentication) is used for game-list
  metadata, a stratified GCG verification sample, and the Nigel Richards profile
  identity check. Requests are deliberately paced and honour Retry-After.
- Raw GCGs for the larger cross-tables mirror are retrieved from the public
  www.cross-tables.com annotatedselfgcg.php endpoint (robots allows the path;
  Content-Signal says ai-train=no, so this is observational analysis only and
  raw files are never committed or redistributed).
- All raw downloads live in a caller-supplied temp cache directory; only
  derived tables/features are committed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER_AGENT = "Mitsake-public-research/1.0 (observational study; contact local repository owner)"
STUDY_ID = "TOP_PLAYER_PLATFORM_STUDY_2026-12-28"
STUDY_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CACHE = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Temp" / "opencode" / "top_player_study" / "raw"
WOOGLES_API = "https://woogles.io/api/"
CROSSTABLES_GCG = "https://www.cross-tables.com/annotatedselfgcg.php?u={}"
ELITE = ["Nigel Richards", "Adam Logan", "Wellington Jighere", "Ganesh Asirvatham", "David Eldar", "Hubert Wee"]
NIGEL = "Nigel Richards"
RNG_SEED = 20261228


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class Retriever:
    def __init__(self, cache: Path, woogles_delay: float = 6.2, ct_delay: float = 0.45):
        self.cache = cache
        self.cache.mkdir(parents=True, exist_ok=True)
        (self.cache / "gcg").mkdir(exist_ok=True)
        (self.cache / "meta").mkdir(exist_ok=True)
        self.manifest_path = self.cache / "manifest.jsonl"
        self.woogles_delay = woogles_delay
        self.ct_delay = ct_delay
        self._last_woogles = 0.0
        self._last_ct = 0.0
        self.fetched = 0
        self.cached = 0

    def log(self, record: dict) -> None:
        with self.manifest_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def _get_bytes(self, url: str, headers: dict | None = None, timeout: int = 35) -> tuple[int, bytes, dict]:
        h = {"User-Agent": USER_AGENT, "Accept": "*/*"}
        if headers:
            h.update(headers)
        req = urllib.request.Request(url, headers=h, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), dict(r.headers)

    def _post_json(self, path: str, body: dict, timeout: int = 35) -> tuple[int, bytes, dict]:
        req = urllib.request.Request(
            WOOGLES_API + path,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), dict(r.headers)

    def woogles_post(self, path: str, body: dict, out_path: Path, purpose: str, max_attempts: int = 10) -> dict:
        if out_path.exists() and out_path.stat().st_size > 0:
            self.cached += 1
            return json.loads(out_path.read_text(encoding="utf-8"))
        last_err = None
        for attempt in range(max_attempts):
            wait = self._last_woogles + self.woogles_delay - time.time()
            if wait > 0:
                time.sleep(wait)
            try:
                status, raw, headers = self._post_json(path, body)
                self._last_woogles = time.time()
                parsed = json.loads(raw.decode("utf-8"))
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(raw)
                self.fetched += 1
                self.log({
                    "fetched_at": utcnow(), "study": STUDY_ID, "purpose": purpose,
                    "platform": "woogles", "method": "POST", "endpoint": WOOGLES_API + path,
                    "request": body, "status": status, "bytes": len(raw),
                    "sha256": sha256_bytes(raw), "cache_path": str(out_path),
                    "license_note": "Public Woogles ConnectRPC/JSON endpoint, no auth; raw cached locally, not redistributed.",
                })
                return parsed
            except urllib.error.HTTPError as e:
                last_err = e
                body_txt = e.read().decode("utf-8", "replace")[:300]
                if e.code == 429:
                    ra = e.headers.get("Retry-After")
                    sleep_s = float(ra) if ra and ra.replace(".", "", 1).isdigit() else min(30.0, 4.0 * (attempt + 1))
                    self.log({
                        "fetched_at": utcnow(), "study": STUDY_ID, "purpose": purpose,
                        "platform": "woogles", "method": "POST", "endpoint": WOOGLES_API + path,
                        "request": body, "status": 429, "retry_after": sleep_s, "body": body_txt,
                    })
                    time.sleep(sleep_s + 0.75)
                    continue
                raise RuntimeError(f"Woogles {path} HTTP {e.code}: {body_txt}") from e
            except Exception as e:  # transient network
                last_err = e
                time.sleep(min(20.0, 2.0 * (attempt + 1)))
        raise RuntimeError(f"Woogles {path} failed after {max_attempts} attempts: {last_err}")

    def crosstables_gcg(self, game_id: int, max_attempts: int = 4) -> bytes:
        out_path = self.cache / "gcg" / f"{game_id}.gcg"
        if out_path.exists() and out_path.stat().st_size > 0:
            self.cached += 1
            return out_path.read_bytes()
        url = CROSSTABLES_GCG.format(game_id)
        last_err = None
        for attempt in range(max_attempts):
            wait = self._last_ct + self.ct_delay - time.time()
            if wait > 0:
                time.sleep(wait)
            try:
                status, raw, headers = self._get_bytes(url)
                self._last_ct = time.time()
                out_path.write_bytes(raw)
                self.fetched += 1
                self.log({
                    "fetched_at": utcnow(), "study": STUDY_ID, "game_id": game_id,
                    "purpose": "raw_gcg", "platform": "cross-tables", "method": "GET",
                    "url": url, "status": status, "bytes": len(raw),
                    "sha256": sha256_bytes(raw), "cache_path": str(out_path),
                    "content_type": headers.get("Content-Type", ""),
                    "license_note": "Public cross-tables page (robots allows path, ai-train=no); observational analysis only, raw cached locally and not redistributed.",
                })
                return raw
            except Exception as e:
                last_err = e
                time.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"cross-tables GCG {game_id} failed: {last_err}")


def stratified_sample(items: list, n: int, rng_seed: int = RNG_SEED) -> list:
    """Deterministic systematic sample across id order, preserving era spread."""
    if len(items) <= n:
        return list(items)
    ordered = sorted(items, key=lambda g: g["id"])
    # Evenly spaced positions with a small deterministic jitter inside each stratum.
    rnd = random.Random(rng_seed)
    out = []
    step = len(ordered) / n
    for i in range(n):
        lo = int(i * step)
        hi = max(lo + 1, int((i + 1) * step))
        out.append(ordered[rnd.randrange(lo, min(hi, len(ordered)))])
    return out


def collect_list_pages(r: Retriever, player: str, max_pages: int | None = None) -> tuple[list[dict], int]:
    slug = (player or "ALL").replace(" ", "_")
    first_path = r.cache / "meta" / f"list_{slug}_p1.json"
    first = r.woogles_post(
        "crosstables_service.CrossTablesService/ListAnnotatedGames",
        {"player": player, "page": 1},
        first_path,
        f"list:{player or 'ALL'}:page1",
    )
    pages = int(first.get("pages", 1) or 1)
    if max_pages:
        pages = min(pages, max_pages)
    out = list(first.get("games", []))
    for p in range(2, pages + 1):
        obj = r.woogles_post(
            "crosstables_service.CrossTablesService/ListAnnotatedGames",
            {"player": player, "page": p},
            r.cache / "meta" / f"list_{slug}_p{p}.json",
            f"list:{player or 'ALL'}:page{p}",
        )
        out.extend(obj.get("games", []))
    return out, pages


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--plan-only", action="store_true")
    args = ap.parse_args()
    cache = args.cache_dir
    r = Retriever(cache)

    # Identity check: Woogles profile of the limited account named in the task prompt.
    for username in ["TheScrabblePlayer100", "thescrabbleplayer"]:
        try:
            prof = r.woogles_post(
                "user_service.ProfileService/GetProfile", {"username": username},
                cache / "meta" / f"profile_{username}.json", f"identity:{username}",
            )
            print("profile", username, prof.get("full_name"), prof.get("country_code"), prof.get("user_id"))
            if username == "TheScrabblePlayer100":
                rec = r.woogles_post(
                    "game_service.GameMetadataService/GetRecentGames",
                    {"username": username, "num_games": 20, "offset": 0},
                    cache / "meta" / "recent_TheScrabblePlayer100.json", "identity:recent_games",
                )
                print("recent native games", len(rec.get("game_info", [])))
        except Exception as e:
            print("identity lookup failed", username, e)

    # Collect lists for focal players and a broad control pool.
    all_meta: dict[int, dict] = {}
    lists: dict[str, list[dict]] = {}
    for player, cap in [(NIGEL, None)] + [(p, None) for p in ELITE[1:]]:
        games, pages = collect_list_pages(r, player, max_pages=8)
        exact = [g for g in games if any((n or "").strip().casefold() == player.casefold() for n in g.get("player_names", []))]
        lists[player] = exact
        for g in exact:
            all_meta.setdefault(int(g["id"]), g)
        print(f"list {player}: pages={pages} got={len(games)} exact={len(exact)}")

    first_control = r.woogles_post(
        "crosstables_service.CrossTablesService/ListAnnotatedGames",
        {"player": "", "page": 1},
        cache / "meta" / "list_ALL_p1.json", "list:ALL:page1",
    )
    total_pages = int(first_control.get("pages", 1) or 1)
    # Stratify control page choices across the whole catalogue rather than downloading all pages.
    n_pages = min(10, total_pages)
    chosen_pages = sorted(set(int(round(1 + i * (total_pages - 1) / max(1, n_pages - 1))) for i in range(n_pages)))
    control_games = list(first_control.get("games", []))
    for p in chosen_pages:
        if p == 1:
            continue
        obj = r.woogles_post(
            "crosstables_service.CrossTablesService/ListAnnotatedGames",
            {"player": "", "page": p},
            cache / "meta" / f"list_ALL_p{p}.json", f"list:ALL:page{p}",
        )
        control_games.extend(obj.get("games", []))
    focal_cf = {n.casefold() for n in ELITE}
    controls_filtered = [
        g for g in control_games
        if not any((n or "").strip().casefold() in focal_cf for n in g.get("player_names", []))
    ]
    controls = stratified_sample(list({int(g["id"]): g for g in controls_filtered}.values()), 250)
    for g in controls:
        all_meta.setdefault(int(g["id"]), g)
    print(f"control pool pages={chosen_pages} got={len(control_games)} filtered={len(controls_filtered)} sampled={len(controls)}")

    # Selected IDs per group: all Nigel; deterministic ~120 per other elite; 250 controls.
    selected: dict[int, dict] = {}
    for g in lists[NIGEL]:
        selected.setdefault(int(g["id"]), g)
    for p in ELITE[1:]:
        for g in stratified_sample(lists[p], 120, RNG_SEED + len(p)):
            selected.setdefault(int(g["id"]), g)
    for g in controls:
        selected.setdefault(int(g["id"]), g)
    print("selected unique games", len(selected))

    plan = {
        "study": STUDY_ID, "generated_at": utcnow(),
        "elite": ELITE, "nigel": NIGEL,
        "counts": {p: len(lists[p]) for p in ELITE},
        "control_pool_pages": chosen_pages, "control_total_pages": total_pages,
        "selected_unique": len(selected),
        "selected_lexicons": {},
        "selected_ids": sorted(selected),
        "metadata": {str(k): v for k, v in sorted(selected.items())},
    }
    from collections import Counter
    plan["selected_lexicons"] = dict(Counter(v.get("lexicon", "") for v in selected.values()))
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    print("lexicons", plan["selected_lexicons"])
    if args.plan_only:
        return 0

    # Download all raw GCGs (cache hit avoids repeat).
    failures = []
    ids = sorted(selected)
    for i, gid in enumerate(ids, 1):
        try:
            r.crosstables_gcg(gid)
        except Exception as e:
            failures.append({"id": gid, "error": str(e)})
        if i % 100 == 0:
            print(f"gcg {i}/{len(ids)} fetched={r.fetched} cached={r.cached} failures={len(failures)}", flush=True)

    # Woogles verification sample: stratified 12 IDs from selected games.
    verify_ids = [int(g["id"]) for g in stratified_sample(list(selected.values()), 12, RNG_SEED + 99)]
    verify_dir = cache / "woogles_verify"
    for gid in verify_ids:
        r.woogles_post(
            "crosstables_service.CrossTablesService/GetAnnotatedGame", {"id": gid},
            verify_dir / f"{gid}.json", f"verify_gcg:{gid}",
        )
    (cache / "fetch_summary.json").write_text(json.dumps({
        "completed_at": utcnow(), "requested_ids": len(ids), "gcg_failures": failures,
        "woogles_verify_ids": verify_ids, "fetched_new": r.fetched, "cache_hits": r.cached,
    }, indent=1), encoding="utf-8")
    print("done", len(ids), "failures", len(failures), "fetched", r.fetched, "cached", r.cached)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
