"""Kiểm định danh sách YouTube: lấy 15 video mới nhất của từng kênh từ nguồn cấp công khai."""
from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor

from core.audit import summarize
from core.http import Http
from core.util import Relevance, log

from .collector import Sources, relevance_blob

PROFILE_URL = "https://www.youtube.com/@{}"
AUDIT_DEFAULTS = {"hit_floor": 50000, "hit_floor_by_kind": {"vn": 10000}, "base_min_age_hours": 24}


def sample(args, store, A: dict) -> tuple[list[dict], dict]:
    S, WL = store.settings(), store.watchlist()
    cache_path = store.data_dir / "channels.json"
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    except Exception:
        cache = {}
    src = Sources(Http(S["http"]), cache, cache_path)
    rel = Relevance(S["ai_keywords"], S.get("ai_keywords_weak"), S.get("exclude_keywords"))
    now = time.time()
    accts: dict[str, dict] = {}
    for g in WL["groups"]:
        for h in g["handles"]:
            accts.setdefault(h.lower().lstrip("@"), {"handle": h.lstrip("@"), "group": g["name"], "kind": g["kind"],
                                                    "lang": g.get("lang", "en"), "candidate": False})
    for h in getattr(args, "extra", None) or []:
        accts.setdefault(h.lower().lstrip("@"), {"handle": h.lstrip("@"), "group": "Ứng viên", "kind": "creator", "lang": "en", "candidate": True})
    todo = list(accts.values())[: args.limit_accounts or None]
    log(f"Kiểm định {len(todo)} kênh YouTube…")

    def job(a: dict) -> dict:
        user, vids, status = src.videos(a["handle"])
        row = {k: a[k] for k in ("handle", "group", "kind", "lang", "candidate")}
        row.update(status=status if not user else ("ok" if vids else "không có video công khai"),
                   followers=user["followers"] if user else None)
        posts = []
        for v in vids:
            is_ai = rel.relevant(relevance_blob(v)) and not rel.excluded(v["title"])
            posts.append({"created_ts": v["created_ts"], "views": v["views"], "ai": is_ai, "kw_ai": is_ai,
                          "url": v["url"], "text": v["title"], "pinned": False})
        floor = A.get("hit_floor_by_kind", {}).get(a["kind"], A["hit_floor"])
        row.update(summarize(posts, now, floor, A["base_min_age_hours"]))
        own = [p for p in posts if not p["pinned"]]
        row["ai_share"] = round(sum(p["kw_ai"] for p in own) / len(own), 2) if own else 0
        return row

    with ThreadPoolExecutor(max_workers=S["http"]["concurrency"]) as ex:
        rows = list(ex.map(job, todo))
    src.save_cache()
    return rows, {"sample_note": "tối đa 15 video mới nhất mỗi kênh. Chỉ có lượt xem và lượt thích.", "http": src.http.stats}
