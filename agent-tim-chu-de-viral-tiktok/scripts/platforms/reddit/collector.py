"""Thu thập và chấm điểm bài về AI trong các subreddit theo dõi, để lấy CHỦ ĐỀ và câu hỏi thật của người dùng.

Không mở trình duyệt, không cần API key, không đăng nhập. Nguồn dữ liệu:
  1. Kho lưu trữ công khai Arctic Shift (arctic-shift.photon-reddit.com/api): bài của từng subreddit kèm điểm upvote
     và số bình luận. Đây là dự án cộng đồng lưu dữ liệu công khai của Reddit cho nghiên cứu, miễn phí.
  2. Hacker News Algolia: bối cảnh chủ đề nóng. Miễn phí.

Vì sao không gọi thẳng Reddit: các địa chỉ không đăng nhập của Reddit nay trả về trang đòi đăng nhập hoặc 403,
và skill không vượt lớp chặn đó.

Giới hạn phải nhớ:
  - Kho lưu trữ chậm hơn Reddit. Điểm của bài dưới khoảng 36 giờ thường THẤP hơn số thật; bài trên 2 ngày mới gần đúng.
  - Mỗi lượt gọi trả 100 bài nên subreddit đông phải lật nhiều trang; quá giới hạn trang thì chỉ phủ được một phần cửa sổ.
  - Không có lượt xem, tỷ lệ upvote, nội dung bình luận. Số thành viên của subreddit có thể cũ.
  - Chỉ thấy subreddit trong danh sách theo dõi.

Chạy qua CLI chung:  viral.py collect reddit [--hours 96] [--limit-accounts 5] [--out <thư mục>]
"""
from __future__ import annotations

import html
import json
import math
import re
import statistics
import time
import urllib.parse
from datetime import datetime, timezone

from core import context
from core.http import Http
from core.store import Store, local_now
from core.util import Relevance, clamp01, log, log_scale, to_int

PLATFORM = "reddit"
API = "https://arctic-shift.photon-reddit.com/api"
FIELDS = "id,title,selftext,author,subreddit,created_utc,score,num_comments,link_flair_text,url,over_18,post_hint,crosspost_parent,spoiler"
PAGE = 100
CACHE_DAYS = 7
_GONE = ("[removed]", "[deleted]")
_NORM_RE = re.compile(r"[^a-z0-9]+")


# ───────────────────────── Nguồn dữ liệu ─────────────────────────

class Sources:
    def __init__(self, http: Http, max_pages: int = 12, cache: dict | None = None):
        self.http = http
        self.max_pages = max_pages
        self.cache = cache if cache is not None else {}
        self.used = {"arctic_shift_posts": 0, "arctic_shift_subreddit": 0}

    def _json(self, url: str) -> tuple[int, dict | None]:
        """Kho lưu trữ trả 422 ("slow down") hoặc 429 khi bận: chờ rồi thử lại, không dồn dập."""
        st = 0
        for attempt in range(3):
            st, body = self.http.get(url, retries=1)
            if st == 200:
                try:
                    return st, json.loads(body)
                except json.JSONDecodeError:
                    return st, None
            if st in (0, 422, 429, 500, 502, 503, 504):
                time.sleep(5 * (attempt + 1))
                continue
            break
        return st, None

    def posts(self, sub: str, since: float) -> tuple[list[dict], str, dict]:
        """Bài của một subreddit từ `since` tới nay, mới nhất trước. Trả về (bài thô, trạng thái, độ phủ)."""
        out: list[dict] = []
        seen: set[str] = set()
        before, complete, st = None, False, 0
        for _ in range(self.max_pages):
            url = (f"{API}/posts/search?subreddit={urllib.parse.quote(sub)}&after={int(since)}&limit={PAGE}&sort=desc"
                   f"&fields={FIELDS}" + (f"&before={int(before)}" if before else ""))
            st, d = self._json(url)
            if d is None:
                break
            self.used["arctic_shift_posts"] += 1
            rows = d.get("data") or []
            new = [r for r in rows if r.get("id") and r["id"] not in seen]
            for r in new:
                seen.add(r["id"])
            out += new
            if len(rows) < PAGE or not new:
                complete = True
                break
            before = min(r["created_utc"] for r in rows)
        oldest = min((r["created_utc"] for r in out), default=None)
        cover = {"complete": complete, "pages_cap_hit": not complete and bool(out) and st == 200,
                 "oldest_ts": oldest}
        if not out:
            return [], ("không có bài (kiểm lại tên subreddit)" if complete else f"lỗi({st or 'mạng'})"), cover
        return out, "ok" if complete or cover["pages_cap_hit"] else "ok (thiếu một phần do nguồn lỗi)", cover

    def subscribers(self, sub: str) -> int | None:
        """Số thành viên theo kho lưu trữ, nhớ lại một tuần. Con số này có thể cũ; dưới 1.000 coi như không biết."""
        key = sub.lower()
        c = self.cache.get(key)
        if c and time.time() - c.get("ts", 0) < CACHE_DAYS * 86400:
            return c.get("subs")
        st, d = self._json(f"{API}/subreddits/search?subreddit={urllib.parse.quote(sub)}")
        subs = None
        if d and isinstance(d.get("data"), list) and d["data"]:
            self.used["arctic_shift_subreddit"] += 1
            n = to_int(d["data"][0].get("subscribers"))
            subs = n if n >= 1000 else None
        if d is not None:
            self.cache[key] = {"subs": subs, "ts": time.time()}
        return subs


def norm_post(r: dict, sub: str, link_host: str) -> dict | None:
    """Chuẩn hoá một bài thô. Trả None nếu bài đã bị gỡ, bị xoá hoặc gắn nhãn người lớn."""
    title = re.sub(r"[​-‏⁠﻿]", "", html.unescape(r.get("title") or "")).strip()
    author = r.get("author") or ""
    body = html.unescape(r.get("selftext") or "").strip()
    # Tiêu đề không có chữ hay số nào (bài chỉ có ảnh) thì không rút được chủ đề: bỏ.
    if not re.search(r"\w", title) or author == "[deleted]" or title.startswith("[ Removed by") or body in _GONE or r.get("over_18"):
        return None
    link = r.get("url") or ""
    host = urllib.parse.urlparse(link).netloc.lower()
    external = link if host and not host.endswith(("reddit.com", "redd.it")) else ""
    hint = r.get("post_hint") or ""
    media = ("ảnh" if hint == "image" or host == "i.redd.it" else "video" if "video" in hint or host == "v.redd.it"
             else "link" if external else "chữ")
    body = re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", body))
    return {
        "id": r["id"],
        "url": f"https://{link_host}/r/{sub}/comments/{r['id']}/",
        "author": f"r/{sub}", "author_name": f"r/{sub}", "post_author": author,
        "verified": "",
        "title": title,
        "text": (title + ("\n" + body[:600] if body else "")).strip(),
        "flair": html.unescape(r.get("link_flair_text") or "").strip(),
        "media": media, "link": external, "is_crosspost": bool(r.get("crosspost_parent")),
        "hashtags": [], "mentions": [],
        "created_ts": int(r["created_utc"]),
        "upvotes": to_int(r.get("score")), "comments": to_int(r.get("num_comments")),
        "views": None, "likes": None, "shares": None, "saves": None,
        "video_seconds": 0, "pinned": False,
    }


def topic_key(p: dict) -> str:
    """Khoá để nhận ra cùng một bài được đăng ở nhiều subreddit: link ngoài, nếu không có thì tiêu đề đã chuẩn hoá."""
    if p["link"]:
        return "u:" + p["link"].split("?")[0].rstrip("/").lower()
    t = _NORM_RE.sub(" ", p["title"].lower()).strip()
    return "t:" + t if len(t) >= 25 else "i:" + p["id"]


# ───────────────────────── Chấm điểm ─────────────────────────

def score_post(p: dict, baseline: dict | None, now: float, S: dict) -> None:
    W, SC, T = S["weights"]["score"], S["scales"], S["tiers"]
    age_h = max((now - p["created_ts"]) / 3600, 0.5)
    up = max(p["upvotes"], 1)
    uph = up / age_h

    s_scale = log_scale(up, SC["upvotes_floor"], SC["upvotes_ceiling"]) * 100

    outlier_ratio, outlier_basis = None, "subreddit có quá ít bài đã đủ tuổi để so"
    s_out = 0.0
    if baseline and baseline["median_upvotes"] > 0:
        outlier_ratio = up / baseline["median_upvotes"]
        if baseline.get("floored"):   # subreddit nhỏ: nói thật là đang so với mức sàn, không phải trung vị
            outlier_basis = (f"điểm upvote so với mức sàn {int(baseline['median_upvotes'])} điểm, dùng cho {p['author']} vì bài nổi "
                             "thường của subreddit này thấp hơn mức sàn")
        else:
            outlier_basis = (f"điểm upvote so với trung vị {baseline['n']} bài cao điểm nhất của {p['author']} trong cửa sổ quét "
                             f"(chỉ tính bài đã đăng hơn {S['baseline_min_age_hours']} giờ)")
        s_out = clamp01(math.log10(max(outlier_ratio, 1)) / math.log10(SC["outlier_ceiling"])) * 100

    s_vel = log_scale(uph, SC["velocity_floor"], SC["velocity_ceiling"]) * 100
    s_disc = log_scale(max(p["comments"], 1), SC["comments_floor"], SC["comments_ceiling"]) * 100

    total = min(W["scale"] * s_scale + W["outlier"] * s_out + W["velocity"] * s_vel + W["fourth"] * s_disc, 100)

    o = outlier_ratio or 0
    if up >= T["mega_upvotes"]:
        tier = "mega"
    elif (up >= T["viral_upvotes"] and o >= T["viral_outlier"]) or (o >= T["viral_alt_outlier"] and up >= T["viral_alt_upvotes"]):
        tier = "viral"
    elif o >= T["breakout_outlier"] and up >= T["breakout_upvotes"]:
        tier = "breakout"
    elif age_h <= T["rising_max_age_hours"] and uph >= T["rising_upvotes_per_hour"]:
        tier = "rising"
    else:
        tier = "hot"

    sig = []
    if outlier_ratio is not None and outlier_ratio >= 3:
        sig.append("vuot-xa-muc-thuong")
    if p["comments"] >= 50 and p["comments"] >= 0.5 * up:
        sig.append("tranh-luan")
    if len(p.get("also_in", [])) >= 1:
        sig.append("lan-nhieu-sub")
    if age_h <= 24:
        sig.append("con-moi")
    if age_h < S.get("unsettled_hours", 36):
        sig.append("diem-chua-chot")   # kho lưu trữ chưa cập nhật lại điểm: số thật thường cao hơn
    if p["media"] in ("ảnh", "video"):
        sig.append("co-anh-video")
    if p["title"].rstrip().endswith("?"):
        sig.append("cau-hoi")

    p.update({
        "age_hours": round(age_h, 1), "views_estimated": False,
        "er": None, "share_rate": None, "save_rate": None,
        "views_per_hour": None, "upvotes_per_hour": round(uph, 1),
        "comment_ratio": round(p["comments"] / up, 2), "reach_ratio": None,
        "outlier_ratio": round(outlier_ratio, 2) if outlier_ratio is not None else None,
        "outlier_basis": outlier_basis,
        "baseline_posts": baseline["n"] if baseline else 0,
        "baseline_median_upvotes": int(baseline["median_upvotes"]) if baseline else None,
        "baseline_median_views": None,
        "score": round(total, 1),
        "score_parts": {"scale": round(s_scale), "outlier": round(s_out), "velocity": round(s_vel), "discussion": round(s_disc)},
        "tier": tier, "signals": sig,
    })


# ───────────────────────── Chương trình chính ─────────────────────────

def collect(args) -> int:
    """args: hours, limit_accounts, no_search, out (xem viral.py)."""
    store = Store(PLATFORM)
    S = store.settings()
    WL = store.watchlist()
    hours = args.hours or S["window_hours"]
    now = time.time()
    since = now - hours * 3600
    link_host = S.get("link_host", "www.reddit.com")

    cache_path = store.data_dir / "subreddits.json"
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    except Exception:
        cache = {}
    http = Http(S["http"])
    src = Sources(http, S.get("max_pages_per_subreddit", 12), cache)
    rel = Relevance(S["ai_keywords"], S.get("ai_keywords_weak"), S.get("exclude_keywords"))

    subs: dict[str, dict] = {}
    for g in WL["groups"]:
        for h in g["handles"]:
            name = re.sub(r"^/?r/", "", h.strip(), flags=re.I)
            subs.setdefault(name.lower(), {"handle": name, "group": g["name"], "kind": g["kind"],
                                           "filter": g.get("filter", "none"), "lang": g.get("lang", "en")})
    sub_list = list(subs.values())
    if args.limit_accounts:
        sub_list = sub_list[: args.limit_accounts]

    floors = S.get("min_upvotes_by_kind", {})
    base_min_age = S["baseline_min_age_hours"] * 3600
    posts: list[dict] = []
    baselines: dict[str, dict] = {}
    acct_report: list[dict] = []

    log(f"[1/2] Quét {len(sub_list)} subreddit qua kho lưu trữ công khai (cửa sổ {hours} giờ, tuần tự để không dồn nguồn)…")
    for i, a in enumerate(sub_list, 1):
        raw, status, cover = src.posts(a["handle"], since)
        followers = src.subscribers(a["handle"]) if raw else None
        valid = [p for p in (norm_post(r, a["handle"], link_host) for r in raw) if p]
        n_ai = 0
        for p in valid:
            is_ai = a["filter"] == "none" or rel.relevant(p["title"], p["flair"])
            n_ai += is_ai
            if not is_ai or rel.excluded(p["title"]):
                continue
            posts.append(dict(p, followers=followers, group=a["group"], kind=a["kind"], lang=a["lang"], origin=a["kind"],
                              sources=[f"arctic-shift:r/{a['handle']}"], in_watchlist=True, late=False))
        settled = sorted((p["upvotes"] for p in valid if now - p["created_ts"] >= base_min_age), reverse=True)
        if len(settled) >= S.get("baseline_min_posts", 10):
            top = settled[: S.get("baseline_top_n", 30)]
            # Sàn cho mức thường: subreddit nhỏ có trung vị vài điểm sẽ làm mức vượt bị thổi lên hàng trăm lần.
            med, floor = statistics.median(top), S.get("baseline_floor_upvotes", 25)
            baselines[a["handle"].lower()] = {"n": len(top), "median_upvotes": max(med, floor), "floored": med < floor}
        covered_h = round((now - cover["oldest_ts"]) / 3600, 1) if cover["oldest_ts"] else 0
        acct_report.append({
            "handle": a["handle"], "group": a["group"], "status": status, "followers": followers,
            "fetched": len(raw), "removed": len(raw) - len(valid), "in_window": len(valid),
            "ai_share": round(n_ai / len(valid), 2) if valid else 0,
            "covered_hours": covered_h, "window_fully_covered": cover["complete"],
            "newest_days_ago": round((now - max(p["created_ts"] for p in valid)) / 86400, 1) if valid else None,
        })
        if i % 5 == 0:
            log(f"      … {i}/{len(sub_list)} subreddit, {len(posts)} bài trong cửa sổ")
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass
    failed = sorted(r["handle"] for r in acct_report if r["fetched"] == 0)
    partial = sorted(r["handle"] for r in acct_report if r["fetched"] and not r["window_fully_covered"])
    log(f"      xong: {len(posts)} bài trong cửa sổ; {len(failed)} subreddit không lấy được; {len(partial)} subreddit chỉ phủ một phần cửa sổ")

    log("[2/2] Chấm điểm…")
    # Cùng một bài đăng ở nhiều subreddit: giữ bản cao điểm nhất, ghi lại các nơi còn lại (tín hiệu chủ đề đang lan).
    by_topic: dict[str, list[dict]] = {}
    for p in posts:
        by_topic.setdefault(topic_key(p), []).append(p)
    merged = []
    for group in by_topic.values():
        group.sort(key=lambda p: -p["upvotes"])
        best = group[0]
        others: dict[str, dict] = {}   # mỗi subreddit khác chỉ ghi một lần (bản cao điểm nhất)
        for q in group[1:]:
            if q["author"] != best["author"]:
                others.setdefault(q["author"], {"subreddit": q["author"], "upvotes": q["upvotes"], "url": q["url"]})
        best["also_in"] = list(others.values())[:5]
        merged.append(best)

    cands = [p for p in merged if p["upvotes"] >= floors.get(p["kind"], S["min_upvotes"])]
    history = store.load_history()
    for p in cands:
        score_post(p, baselines.get(p["author"][2:].lower()), now, S)
        Store.annotate_from_history(p, history, now)
    cands.sort(key=lambda p: -p["score"])

    # Hạn mức theo rổ và theo từng subreddit, để một subreddit đông không chiếm hết chỗ. Bài đã chọn lần trước thì ẩn.
    per_sub_cap = S.get("max_per_subreddit", 6)
    fresh = [p for p in cands if not p["picked_before"]]
    top, per_sub = [], {}
    for o, n in S["max_out"].items():
        kept = 0
        for p in (p for p in fresh if p["origin"] == o):
            if kept >= n:
                break
            if per_sub.get(p["author"], 0) >= per_sub_cap:
                continue
            per_sub[p["author"]] = per_sub.get(p["author"], 0) + 1
            top.append(p)
            kept += 1
    top.sort(key=lambda p: -p["score"])
    history = Store.update_history(history, cands, now)

    hn = []
    if S.get("context_sources", {}).get("hackernews"):
        hn = context.hackernews(http, int(since), S["context_sources"].get("hackernews_min_points", 150), rel.strong)

    flair_stats: dict[str, dict] = {}
    for p in cands:
        if p["flair"]:
            fs = flair_stats.setdefault(p["flair"].lower(), {"flair": p["flair"], "posts": 0, "upvotes": 0})
            fs["posts"] += 1
            fs["upvotes"] += p["upvotes"]
    top_flairs = sorted((f for f in flair_stats.values() if f["posts"] >= 2), key=lambda f: -f["upvotes"])[:15]
    multi = sorted(({"title": p["title"][:140], "url": p["url"], "subreddits": [p["author"]] + [x["subreddit"] for x in p["also_in"]],
                     "upvotes": p["upvotes"]} for p in cands if p["also_in"]), key=lambda x: -x["upvotes"])[:10]

    out_posts = []
    for i, p in enumerate(top, 1):
        out_posts.append({
            "n": i, "id": p["id"], "url": p["url"],
            "author": p["author"], "author_name": p["author_name"], "post_author": p["post_author"],
            "followers": p["followers"], "verified": "",
            "group": p["group"], "kind": p["kind"], "lang": p["lang"], "in_watchlist": True, "origin": p["origin"],
            "created_utc": datetime.fromtimestamp(p["created_ts"], timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "age_hours": p["age_hours"],
            "title": p["title"], "text": p["text"][:900], "flair": p["flair"], "media": p["media"], "link": p["link"],
            "also_in": p["also_in"], "hashtags": [], "mentions": [],
            "video_seconds": 0, "pinned": False, "late": False,
            "upvotes": p["upvotes"], "comments": p["comments"], "comment_ratio": p["comment_ratio"],
            "upvotes_per_hour": p["upvotes_per_hour"],
            "views": None, "views_estimated": False, "likes": None, "shares": None, "saves": None,
            "er": None, "share_rate": None, "save_rate": None, "views_per_hour": None, "reach_ratio": None,
            "outlier_ratio": p["outlier_ratio"], "outlier_basis": p["outlier_basis"],
            "baseline_posts": p["baseline_posts"], "baseline_median_upvotes": p["baseline_median_upvotes"],
            "baseline_median_views": None,
            "score": p["score"], "score_parts": p["score_parts"], "tier": p["tier"], "signals": p["signals"],
            "amplifiers": [], "sources": p["sources"],
            "seen_before": p["seen_before"], "picked_before": p["picked_before"],
            "views_gain_since_last_run": None, "views_per_hour_recent": None,
        })

    tiers: dict[str, int] = {}
    for p in cands:
        tiers[p["tier"]] = tiers.get(p["tier"], 0) + 1

    ln = local_now()
    result = {
        "meta": {
            "platform": PLATFORM,
            "generated_local": ln.strftime("%Y-%m-%d %H:%M %z"), "generated_ts": int(now), "date": ln.strftime("%Y-%m-%d"),
            "window_hours": hours,
            "accounts_scanned": len(sub_list), "accounts_ok": len(sub_list) - len(failed), "accounts_failed": failed,
            "accounts_partial": partial,
            "posts_in_window": len(posts), "posts_passing_floor": len(cands), "posts_out": len(out_posts),
            "picked_before_hidden": len(cands) - len(fresh),
            "discovery_posts": 0, "has_engagement_stats": True,
            "tier_counts": tiers, "sources_used": src.used, "http": http.stats,
            "settings": {"min_upvotes": S["min_upvotes"], "min_upvotes_by_kind": floors, "max_picks": S.get("max_picks", 12),
                         "weights": S["weights"], "tiers": S["tiers"], "scales": S["scales"],
                         "unsettled_hours": S.get("unsettled_hours", 36), "baseline_min_age_hours": S["baseline_min_age_hours"]},
        },
        "context": {"hackernews": hn, "top_flairs": top_flairs, "multi_subreddit": multi, "suggested_handles": []},
        "posts": out_posts,
    }
    out_dir = store.write_run(result, {"accounts": sorted(acct_report, key=lambda r: r["handle"].lower())}, args.out)
    if not args.out:
        store.save_history(history)

    print(f"\nĐÃ LƯU: {out_dir / 'candidates.json'}")
    print(f"Subreddit: {result['meta']['accounts_ok']}/{len(sub_list)} OK | Bài trong {hours}h: {len(posts)} | Đạt ngưỡng: {len(cands)} | Xuất: {len(out_posts)}")
    print(f"Phân hạng: {tiers} | HTTP: {http.stats}")
    if failed:
        print("Không lấy được:", ", ".join(failed))
    if partial:
        print("Chỉ phủ một phần cửa sổ (subreddit quá đông):",
              ", ".join(f"r/{r['handle']} ({r['covered_hours']:.0f}h)" for r in acct_report if r["handle"] in partial))
    print(f"\n{'#':>2} {'điểm':>5} {'hạng':<8} {'upvote':>7} {'b.luận':>6} {'×thường':>7} {'giờ':>5}  subreddit / tiêu đề")
    marks = {"tin": "T", "thuc-hanh": "H", "sang-tao": "S", "doi-song": "D"}
    for p in out_posts:
        o = f"{p['outlier_ratio']:.1f}" if p["outlier_ratio"] is not None else "–"
        mark = marks.get(p["origin"], "?") + ("~" if "diem-chua-chot" in p["signals"] else " ")
        print(f"{p['n']:>2} {p['score']:>5} {p['tier']:<8} {p['upvotes']:>7,} {p['comments']:>6,} {o:>7} {p['age_hours']:>5}  {mark} {p['author']}: {p['title'][:70]}")
    print("\n(T = tin và bàn luận chung; H = thực hành, công cụ; S = sáng tạo; D = công việc, đời sống; ~ = bài dưới "
          f"{S.get('unsettled_hours', 36)} giờ, điểm chưa chốt và thường thấp hơn số thật)")
    if multi:
        print("Chủ đề xuất hiện ở nhiều subreddit:", "; ".join(f"{m['title'][:50]} ({', '.join(m['subreddits'][:3])})" for m in multi[:5]))
    return 0
