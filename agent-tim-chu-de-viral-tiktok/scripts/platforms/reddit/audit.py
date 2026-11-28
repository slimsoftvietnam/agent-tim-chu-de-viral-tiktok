"""Kiểm định danh sách Reddit: lấy bài 72 giờ gần nhất của từng subreddit từ kho lưu trữ công khai."""
from __future__ import annotations

import re
import time

from core.audit import summarize
from core.http import Http
from core.util import Relevance, log

from .collector import Sources, norm_post

PROFILE_URL = "https://www.reddit.com/r/{}"
# Reddit không có lượt xem: bản kiểm định dùng điểm upvote ở chỗ lượt xem.
AUDIT_DEFAULTS = {"hit_floor": 300, "hit_floor_by_kind": {"thuc-hanh": 100}, "base_min_age_hours": 24}


def sample(args, store, A: dict) -> tuple[list[dict], dict]:
    S, WL = store.settings(), store.watchlist()
    src = Sources(Http(S["http"]), min(S.get("max_pages_per_subreddit", 12), 4))
    rel = Relevance(S["ai_keywords"], S.get("ai_keywords_weak"), S.get("exclude_keywords"))
    now = time.time()
    accts: dict[str, dict] = {}
    for g in WL["groups"]:
        for h in g["handles"]:
            name = re.sub(r"^/?r/", "", h.strip(), flags=re.I)
            accts.setdefault(name.lower(), {"handle": name, "group": g["name"], "kind": g["kind"],
                                            "lang": g.get("lang", "en"), "candidate": False})
    for h in getattr(args, "extra", None) or []:
        name = re.sub(r"^/?r/", "", h.strip(), flags=re.I)
        accts.setdefault(name.lower(), {"handle": name, "group": "Ứng viên", "kind": "tin", "lang": "en", "candidate": True})
    todo = list(accts.values())[: args.limit_accounts or None]
    log(f"Kiểm định {len(todo)} subreddit (tuần tự)…")

    rows = []
    for a in todo:
        raw, status, _ = src.posts(a["handle"], now - 72 * 3600)
        row = {k: a[k] for k in ("handle", "group", "kind", "lang", "candidate")}
        row.update(status=status, followers=src.subscribers(a["handle"]) if raw else None)
        posts = []
        for p in (norm_post(r, a["handle"], "www.reddit.com") for r in raw):
            if not p:
                continue
            is_ai = rel.relevant(p["title"], p["flair"]) and not rel.excluded(p["title"])
            posts.append({"created_ts": p["created_ts"], "views": p["upvotes"], "ai": is_ai, "kw_ai": is_ai,
                          "url": p["url"], "text": p["title"], "pinned": False})
        floor = A.get("hit_floor_by_kind", {}).get(a["kind"], A["hit_floor"])
        row.update(summarize(posts, now, floor, A["base_min_age_hours"]))
        row["ai_share"] = round(sum(p["kw_ai"] for p in posts) / len(posts), 2) if posts else 0
        rows.append(row)
    return rows, {"sample_note": "bài trong 72 giờ gần nhất, tối đa 400 bài mỗi subreddit. Cột lượt xem là điểm upvote; bài mới dưới 36 giờ có điểm thấp hơn số thật.",
                  "http": src.http.stats}
