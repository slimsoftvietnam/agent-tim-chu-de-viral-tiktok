"""Thu thập và chấm điểm video về AI trên YouTube trong N giờ gần nhất, để lấy CHỦ ĐỀ.

Không mở trình duyệt, không cần API key. Nguồn dữ liệu:
  1. Nguồn cấp (RSS) công khai của từng kênh: youtube.com/feeds/videos.xml?channel_id=...
     15 video mới nhất, kèm tiêu đề, mô tả, thời điểm đăng, lượt xem và lượt thích. Đây là nguồn YouTube công bố
     cho trình đọc tin, không có lớp chặn.
  2. Trang kênh công khai (youtube.com/@tên) chỉ để đổi @tên thành mã kênh và đọc số người đăng ký.
     Kết quả được nhớ lại trong data/youtube/channels.json, mỗi tuần mới hỏi lại số người đăng ký.
  3. Hacker News Algolia: bối cảnh chủ đề nóng. Miễn phí.

Giới hạn: không có bình luận, chia sẻ, thời lượng; không tìm theo từ khoá, chỉ thấy kênh trong danh sách theo dõi.
Không dùng API nội bộ của YouTube và không vượt lớp chống bot.

Bài về AI được nhận ra qua TIÊU ĐỀ và hashtag trong mô tả (không dùng cả mô tả vì mô tả hay chứa lời quảng cáo chung).

Chạy qua CLI chung:  viral.py collect youtube [--hours 72] [--limit-accounts 20] [--out <thư mục>]
"""
from __future__ import annotations

import json
import math
import re
import statistics
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

from core import context
from core.http import Http
from core.store import Store, local_now
from core.util import Relevance, clamp01, log, log_scale, to_int

PLATFORM = "youtube"
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id="
CHANNEL_PAGE = "https://www.youtube.com/@"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "m": "http://search.yahoo.com/mrss/"}
_CANON_RE = re.compile(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"')
_SUBS_RE = re.compile(r"([\d][\d.,]*)\s*([KMB]?)\s+subscribers", re.I)
_TAG_RE = re.compile(r"#([^\s#@]+)")
_PAGE_HEADERS = {"Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}
CACHE_DAYS = 7


def parse_subs(html: str, handle: str = "") -> int | None:
    """Số người đăng ký của CHÍNH kênh. Trang kênh còn liệt kê kênh liên quan nên không lấy con số đầu tiên:
    ưu tiên dòng '@tên • 1.04M subscribers' của đúng kênh đó."""
    m = None
    if handle:
        m = re.search(r"@" + re.escape(handle) + r"\W{1,12}([\d][\d.,]*)\s*([KMB]?)\s+subscribers", html, re.I)
    m = m or _SUBS_RE.search(html)
    if not m:
        return None
    raw, unit = m.group(1).replace(",", ""), m.group(2).upper()
    try:
        if unit:   # "1.04M": dấu chấm là dấu thập phân
            return int(float(raw) * {"K": 1e3, "M": 1e6, "B": 1e9}[unit])
        return int(raw.replace(".", ""))
    except ValueError:
        return None


# ───────────────────────── Nguồn dữ liệu ─────────────────────────

class Sources:
    def __init__(self, http: Http, cache: dict, cache_path=None):
        self.http = http
        self.cache = cache
        self.cache_path = cache_path
        self._lock = threading.Lock()
        self.used = {"youtube_feed": 0, "youtube_page": 0}

    def _count(self, k: str) -> None:
        with self._lock:
            self.used[k] = self.used.get(k, 0) + 1

    def save_cache(self) -> None:
        if self.cache_path:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json.dumps(self.cache, ensure_ascii=False, indent=1), encoding="utf-8")

    def channel(self, handle: str) -> tuple[dict | None, str]:
        """Trả về ({id, name, subs}, trạng thái). Dùng bộ nhớ nếu còn mới."""
        key = handle.lower()
        with self._lock:
            c = self.cache.get(key)
        if c and c.get("id") and time.time() - c.get("ts", 0) < CACHE_DAYS * 86400:
            return c, "ok"
        if re.fullmatch(r"UC[\w-]{22}", handle):
            c = {"id": handle, "name": c.get("name", "") if c else "", "subs": c.get("subs") if c else None, "ts": time.time()}
            with self._lock:
                self.cache[key] = c
            return c, "ok"
        st, body = self.http.get(CHANNEL_PAGE + handle.lstrip("@"), headers=_PAGE_HEADERS)
        if st != 200:
            if c and c.get("id"):   # trang lỗi nhưng đã biết mã kênh: vẫn dùng được
                return c, "ok"
            return None, f"lỗi({st})" if st else "lỗi(mạng)"
        m = _CANON_RE.search(body)
        if not m:
            if c and c.get("id"):
                return c, "ok"
            return None, "lỗi(không tìm thấy mã kênh, kiểm tra lại @tên)"
        self._count("youtube_page")
        nm = re.search(r'<meta property="og:title" content="([^"]*)"', body)
        c = {"id": m.group(1), "name": (nm.group(1) if nm else (c or {}).get("name", "")),
             "subs": parse_subs(body, handle.lstrip("@")) or (c or {}).get("subs"), "ts": time.time()}
        with self._lock:
            self.cache[key] = c
        return c, "ok"

    def videos(self, handle: str) -> tuple[dict | None, list[dict], str]:
        """Trả về (thông tin kênh, danh sách video đã chuẩn hoá, trạng thái)."""
        ch, status = self.channel(handle)
        if not ch:
            return None, [], status
        st, body = self.http.get(FEED + ch["id"])
        if st != 200:
            return None, [], f"lỗi({st})"
        try:
            root = ET.fromstring(body)
        except ET.ParseError:
            return None, [], "lỗi(parse)"
        title = root.findtext("a:title", default="", namespaces=NS) or ch.get("name") or handle
        user = {"handle": handle.lstrip("@"), "name": title, "followers": to_int(ch.get("subs")), "channel_id": ch["id"]}
        vids = []
        for e in root.findall("a:entry", NS):
            vid = e.findtext("yt:videoId", default="", namespaces=NS)
            if not vid:
                continue
            link = (e.find("a:link", NS).attrib.get("href") if e.find("a:link", NS) is not None else "") or ""
            pub = e.findtext("a:published", default="", namespaces=NS)
            try:
                ts = int(datetime.fromisoformat(pub).timestamp())
            except ValueError:
                continue
            ttl = (e.findtext("m:group/m:title", default="", namespaces=NS) or e.findtext("a:title", default="", namespaces=NS)).strip()
            desc = (e.findtext("m:group/m:description", default="", namespaces=NS) or "").strip()
            stats = e.find("m:group/m:community/m:statistics", NS)
            rating = e.find("m:group/m:community/m:starRating", NS)
            views = to_int(stats.attrib.get("views")) if stats is not None else 0
            likes = to_int(rating.attrib.get("count")) if rating is not None else None
            vids.append(norm_video(vid, link, ttl, desc, user, ts, views, likes))
        self._count("youtube_feed")
        return user, vids, "ok"


def norm_video(vid: str, link: str, title: str, desc: str, user: dict, ts: int, views: int, likes: int | None) -> dict:
    tags = [t.lower() for t in _TAG_RE.findall(title + " " + desc)][:15]
    is_short = "/shorts/" in link
    return {
        "id": vid,
        "url": link or f"https://www.youtube.com/watch?v={vid}",
        "author": user["handle"], "author_name": user["name"], "followers": user["followers"],
        "verified": "",
        "title": title,
        "text": (title + ("\n" + re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", desc))[:350] if desc else "")).strip(),
        "hashtags": tags,
        "mentions": [],
        "created_ts": ts,
        "views": views,
        "likes": likes, "comments": None, "shares": None, "saves": None,
        "format": "short" if is_short else "dai",
        "video_seconds": 0,
        "pinned": False,
    }


def relevance_blob(v: dict) -> str:
    """Chỉ tiêu đề và hashtag: mô tả YouTube hay chứa lời quảng cáo chung nên không dùng để quyết định chủ đề."""
    return v["title"] + " " + " ".join("#" + t for t in v["hashtags"])


# ───────────────────────── Chấm điểm ─────────────────────────

def score_video(p: dict, baseline: dict | None, now: float, S: dict) -> None:
    W, SC, T = S["weights"]["score"], S["scales"], S["tiers"]
    age_h = max((now - p["created_ts"]) / 3600, 0.5)
    views = max(p["views"], 1)
    vph = views / age_h
    subs = p["followers"]
    reach_ratio = views / max(subs, 1) if subs else 0

    s_scale = log_scale(views, SC["views_floor"], SC["views_ceiling"]) * 100

    outlier_ratio, outlier_basis = None, ""
    if baseline and baseline["n"] >= S["baseline_min_videos"] and baseline["median_views"] > 0:
        outlier_ratio = views / baseline["median_views"]
        kind_txt = "cùng dạng (Shorts)" if p["format"] == "short" and baseline.get("same_format") else ("cùng dạng (video dài)" if baseline.get("same_format") else "")
        outlier_basis = f"so với trung vị lượt xem {baseline['n']} video {kind_txt + ' ' if kind_txt else ''}gần đây của @{p['author']}"
        s_out = clamp01(math.log10(max(outlier_ratio, 1)) / math.log10(SC["outlier_ceiling"])) * 100
    else:
        outlier_basis = "ước lượng theo lượt xem / số người đăng ký (kênh có quá ít video để so)"
        s_out = log_scale(reach_ratio, SC["reach_ratio_floor"], SC["reach_ratio_ceiling"]) * 100 if subs else 0

    s_vel = log_scale(vph, SC["velocity_floor"], SC["velocity_ceiling"]) * 100

    has_eng = p["likes"] is not None
    er = p["likes"] / views if has_eng else None
    if has_eng:
        s_4, fourth = clamp01(er / SC["like_rate_excellent"]) * 100, "quality"
    else:
        s_4, fourth = (log_scale(reach_ratio, SC["reach_ratio_floor"], SC["reach_ratio_ceiling"]) * 100 if subs else 0), "reach"

    total = min(W["scale"] * s_scale + W["outlier"] * s_out + W["velocity"] * s_vel + W["fourth"] * s_4, 100)

    o = outlier_ratio if outlier_ratio is not None else (reach_ratio if reach_ratio >= 1 else 0)
    if views >= T["mega_views"]:
        tier = "mega"
    elif (views >= T["viral_views"] and o >= T["viral_outlier"]) or (o >= T["viral_alt_outlier"] and views >= T["viral_alt_views"]):
        tier = "viral"
    elif o >= T["breakout_outlier"] and views >= T["breakout_views"]:
        tier = "breakout"
    elif age_h <= T["rising_max_age_hours"] and vph >= T["rising_views_per_hour"]:
        tier = "rising"
    else:
        tier = "hot"

    sig = []
    if subs and reach_ratio >= 1:
        sig.append("vuot-tep-dang-ky")
    if subs and subs < 50000 and views >= 100000:
        sig.append("tk-nho-bung-no")
    if outlier_ratio is not None and outlier_ratio >= 5:
        sig.append("vuot-xa-muc-thuong")
    if age_h <= 24:
        sig.append("con-moi")
    if has_eng and er >= SC["like_rate_excellent"]:
        sig.append("thich-nhieu")
    if p["format"] == "short":
        sig.append("shorts")
    if not has_eng:
        sig.append("thieu-so-tuong-tac")

    p.update({
        "age_hours": round(age_h, 1), "views_estimated": False,
        "er": round(er, 4) if er is not None else None, "share_rate": None, "save_rate": None,
        "views_per_hour": int(vph), "reach_ratio": round(reach_ratio, 2),
        "outlier_ratio": round(outlier_ratio, 2) if outlier_ratio is not None else None,
        "outlier_basis": outlier_basis,
        "baseline_posts": baseline["n"] if baseline else 0,
        "baseline_median_views": int(baseline["median_views"]) if baseline else None,
        "score": round(total, 1),
        "score_parts": {"scale": round(s_scale), "outlier": round(s_out), "velocity": round(s_vel), fourth: round(s_4)},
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

    cache_path = store.data_dir / "channels.json"
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    except Exception:
        cache = {}
    http = Http(S["http"])
    src = Sources(http, cache, cache_path)
    rel = Relevance(S["ai_keywords"], S.get("ai_keywords_weak"), S.get("exclude_keywords"))
    strict = bool(S.get("strict_ai", True))

    accounts: dict[str, dict] = {}
    for g in WL["groups"]:
        for h in g["handles"]:
            accounts.setdefault(h.lower().lstrip("@"), {"handle": h.lstrip("@"), "group": g["name"], "kind": g["kind"],
                                                       "filter": g.get("filter", "keyword"), "lang": g.get("lang", "en")})
    acc_list = list(accounts.values())
    if args.limit_accounts:
        acc_list = acc_list[: args.limit_accounts]

    posts: dict[str, dict] = {}
    baselines: dict[str, list[dict]] = {}
    acct_report: list[dict] = []
    lock = threading.Lock()
    base_min_age = S["baseline_min_age_hours"] * 3600
    floors = S.get("min_views_by_kind", {})

    def floor_of(p: dict) -> int:
        return floors.get(p["kind"], S["min_views"])

    def make_baseline(vids: list[dict], fmt: str, exclude_id: str = "") -> dict | None:
        """Mức thường = trung vị lượt xem các video khác cùng dạng (Shorts hoặc dài) đã đăng đủ lâu; thiếu mẫu thì lấy cả hai dạng."""
        settled = [v for v in vids if v["id"] != exclude_id and now - v["created_ts"] >= base_min_age]
        same = [v["views"] for v in settled if v["format"] == fmt]
        if len(same) >= S["baseline_min_videos"]:
            return {"n": len(same), "median_views": statistics.median(same), "same_format": True}
        vals = [v["views"] for v in settled]
        return {"n": len(vals), "median_views": statistics.median(vals), "same_format": False} if vals else None

    def ingest(a: dict, user: dict, vids: list[dict]) -> dict:
        n_window = n_ai = 0
        for v in vids:
            is_ai = (a["filter"] == "none" and not strict) or rel.relevant(relevance_blob(v))
            n_ai += is_ai
            if not is_ai or rel.excluded(v["title"]) or v["created_ts"] < since:
                continue
            n_window += 1
            v = dict(v, group=a["group"], kind=a["kind"], lang=a["lang"], origin=a["kind"],
                     sources=[f"feed:@{a['handle']}"], in_watchlist=True, late=False)
            with lock:
                posts[v["id"]] = v
        with lock:
            baselines[a["handle"].lower()] = vids
        newest = max((v["created_ts"] for v in vids), default=0)
        return {"handle": a["handle"], "group": a["group"], "status": "ok", "followers": user["followers"],
                "fetched": len(vids), "in_window": n_window, "ai_share": round(n_ai / len(vids), 2) if vids else 0,
                "newest_days_ago": round((now - newest) / 86400, 1) if newest else None}

    log(f"[1/2] Quét {len(acc_list)} kênh YouTube (cửa sổ {hours} giờ)…")

    def job(a: dict) -> dict:
        user, vids, status = src.videos(a["handle"])
        if not user or not vids:
            return {"handle": a["handle"], "group": a["group"], "status": status if not user else "không có video công khai",
                    "followers": user["followers"] if user else None, "fetched": 0, "in_window": 0, "ai_share": 0, "newest_days_ago": None}
        return ingest(a, user, vids)

    with ThreadPoolExecutor(max_workers=S["http"]["concurrency"]) as ex:
        futs = [ex.submit(job, a) for a in acc_list]
        for i, f in enumerate(as_completed(futs), 1):
            acct_report.append(f.result())
            if i % 15 == 0:
                log(f"      … {i}/{len(acc_list)} kênh, {len(posts)} video trong cửa sổ")
    src.save_cache()
    failed = sorted(r["handle"] for r in acct_report if r["fetched"] == 0)
    log(f"      xong: {len(posts)} video về AI trong cửa sổ; {len(failed)} kênh không lấy được")

    log("[2/2] Chấm điểm…")
    cands = [p for p in posts.values() if p["views"] >= floor_of(p)]
    history = store.load_history()
    for p in cands:
        vids = baselines.get(p["author"].lower(), [])
        base = make_baseline(vids, p["format"], exclude_id=p["id"]) if vids else None
        score_video(p, base, now, S)
        Store.annotate_from_history(p, history, now)
        if p.get("views_per_hour_recent") and p["views_per_hour_recent"] > p["views_per_hour"] * 1.3 and p["age_hours"] > 6:
            p["signals"].append("dang-tang-toc")
    cands.sort(key=lambda p: -p["score"])

    top = []
    for o, n in S["max_out"].items():
        top += [p for p in cands if p["origin"] == o][:n]
    top.sort(key=lambda p: -p["score"])
    history = Store.update_history(history, cands, now)

    hn = []
    if S.get("context_sources", {}).get("hackernews"):
        hn = context.hackernews(http, int(since), S["context_sources"].get("hackernews_min_points", 150), rel.strong)

    tag_stats: dict[str, dict] = {}
    for p in cands:
        for t in set(p["hashtags"]):
            ts = tag_stats.setdefault(t, {"tag": t, "videos": 0, "views": 0})
            ts["videos"] += 1
            ts["views"] += p["views"]
    generic = set(S.get("generic_hashtags", []))
    top_tags = sorted((t for t in tag_stats.values() if t["tag"] not in generic and t["videos"] >= 2), key=lambda t: -t["views"])[:20]

    out_posts = []
    for i, p in enumerate(top, 1):
        out_posts.append({
            "n": i, "id": p["id"], "url": p["url"],
            "author": p["author"], "author_name": p["author_name"], "followers": p["followers"], "verified": p["verified"],
            "group": p["group"], "kind": p["kind"], "lang": p["lang"], "in_watchlist": p["in_watchlist"], "origin": p["origin"],
            "created_utc": datetime.fromtimestamp(p["created_ts"], timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "age_hours": p["age_hours"], "format": p["format"],
            "title": p["title"], "text": p["text"][:900], "hashtags": p["hashtags"], "mentions": [],
            "video_seconds": 0, "pinned": False, "late": False,
            "views": p["views"], "views_estimated": False,
            "likes": p["likes"], "comments": None, "shares": None, "saves": None,
            "er": p["er"], "share_rate": None, "save_rate": None,
            "views_per_hour": p["views_per_hour"], "reach_ratio": p["reach_ratio"],
            "outlier_ratio": p["outlier_ratio"], "outlier_basis": p["outlier_basis"],
            "baseline_posts": p["baseline_posts"], "baseline_median_views": p["baseline_median_views"],
            "score": p["score"], "score_parts": p["score_parts"], "tier": p["tier"], "signals": p["signals"],
            "amplifiers": [], "sources": p["sources"],
            "seen_before": p["seen_before"], "picked_before": p["picked_before"],
            "views_gain_since_last_run": p.get("views_gain_since_last_run"),
            "views_per_hour_recent": p.get("views_per_hour_recent"),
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
            "accounts_scanned": len(acc_list), "accounts_ok": len(acc_list) - len(failed), "accounts_failed": failed,
            "posts_in_window": len(posts), "posts_passing_floor": len(cands), "posts_out": len(out_posts),
            "discovery_posts": 0, "has_engagement_stats": any(p["likes"] is not None for p in cands),
            "tier_counts": tiers, "sources_used": src.used, "http": http.stats,
            "settings": {"min_views": S["min_views"], "max_picks": S["max_picks"], "weights": S["weights"], "tiers": S["tiers"],
                         "scales": S["scales"]},
        },
        "context": {"hackernews": hn, "top_hashtags": top_tags, "suggested_handles": []},
        "posts": out_posts,
    }
    out_dir = store.write_run(result, {"accounts": sorted(acct_report, key=lambda r: r["handle"].lower())}, args.out)
    if not args.out:
        store.save_history(history)

    print(f"\nĐÃ LƯU: {out_dir / 'candidates.json'}")
    print(f"Kênh: {result['meta']['accounts_ok']}/{len(acc_list)} OK | Video AI trong {hours}h: {len(posts)} | Đạt ngưỡng: {len(cands)} | Xuất: {len(out_posts)}")
    print(f"Phân hạng: {tiers} | HTTP: {http.stats}")
    if failed:
        print("Không lấy được:", ", ".join(failed))
    print(f"\n{'#':>2} {'điểm':>5} {'hạng':<8} {'views':>10} {'×thường':>7} {'v/giờ':>8} {'giờ':>5}  kênh / tiêu đề")
    for p in out_posts:
        o = f"{p['outlier_ratio']:.1f}" if p["outlier_ratio"] is not None else "–"
        mark = {"brand": "H", "creator": "C", "vn": "V"}.get(p["origin"], "?") + ("S" if p["format"] == "short" else " ")
        print(f"{p['n']:>2} {p['score']:>5} {p['tier']:<8} {p['views']:>10,} {o:>7} {p['views_per_hour']:>8,} {p['age_hours']:>5}  {mark} @{p['author']}: {re.sub(chr(10), ' ', p['title'])[:70]}")
    print("\n(H = kênh hãng; C = nhà sáng tạo quốc tế; V = kênh Việt; S = YouTube Shorts)")
    if top_tags:
        print("Hashtag nổi:", ", ".join(f"#{t['tag']}({t['videos']})" for t in top_tags[:12]))
    return 0
