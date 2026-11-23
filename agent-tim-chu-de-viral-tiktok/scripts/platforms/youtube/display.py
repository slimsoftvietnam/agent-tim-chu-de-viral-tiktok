"""Cách bày số liệu của YouTube trong báo cáo. core/report.py đọc các hằng số và hàm ở đây."""
from __future__ import annotations

from html import escape as e

from core.util import num, pct, short, times

NAME = "YouTube"
NOUN = "video"
TITLE = "Video về AI đang nổi trên YouTube hôm nay"
PAGE_TITLE = "Chủ đề AI trên YouTube"
OPEN_LABEL = "Mở video gốc trên YouTube"
FRESHNESS_NOTE = "Lượt xem và lượt thích lấy từ nguồn cấp công khai của kênh tại thời điểm quét. YouTube cập nhật chậm hơn số hiển thị trên trang, mở video gốc để xem số mới nhất và bình luận."

SIGNAL = {"vuot-tep-dang-ky": "Lượt xem vượt số người đăng ký", "tk-nho-bung-no": "Kênh nhỏ bùng nổ",
          "vuot-xa-muc-thuong": "Gấp 5 lần mức thường trở lên", "con-moi": "Dưới 24 giờ", "dang-tang-toc": "Đang tăng tốc",
          "thich-nhieu": "Tỷ lệ thích cao", "shorts": "YouTube Shorts", "thieu-so-tuong-tac": "Chưa có số lượt thích"}
WARN_SIGNALS: set = set()
ORIGIN = {"brand": "Kênh hãng", "creator": "Nhà sáng tạo quốc tế", "vn": "Nhà sáng tạo Việt"}
SCORE_BARS = [("Quy mô", "scale"), ("Độ vượt trội", "outlier"), ("Tốc độ", "velocity"),
              ("Lan ngoài tệp", "reach"), ("Chất lượng", "quality")]
QUICK_COL = ("Xem/giờ", lambda p: short(p["views_per_hour"]))


def metrics(p: dict) -> list[tuple[str, str, bool]]:
    has_base = p["outlier_ratio"] is not None
    cells = [
        (num(p["views"]), "Lượt xem", True),
        (times(p["outlier_ratio"]) if has_base else "–", "So với mức thường", True),
        (f"{short(p['views_per_hour'])}/giờ", "Tốc độ xem", True),
        (num(p.get("baseline_median_views")), "Mức thường của kênh", False),
        (times(p["reach_ratio"]) if p["followers"] else "–", "Xem / người đăng ký", False),
        (num(p["followers"]) if p["followers"] else "–", "Người đăng ký", False),
    ]
    if p["likes"] is not None:
        cells += [(num(p["likes"]), "Thích", False), (pct(p["er"]), "Tỷ lệ thích", False)]
    return cells


def media_note(p: dict) -> list[str]:
    out = ["YouTube Shorts" if p.get("format") == "short" else "video dài"]
    if p.get("lang") == "vi":
        out.append("tiếng Việt")
    return out


def extra_html(p: dict) -> str:
    tags = " ".join("#" + t for t in p.get("hashtags", [])[:8])
    return f'<p class="quote">Hashtag gốc: {e(tags)}</p>' if tags else ""


def brief_source(p: dict) -> str:
    base = f", gấp {times(p['outlier_ratio'])} mức thường của kênh" if p["outlier_ratio"] is not None else ""
    return f"{p['url']} (@{p['author']}, {num(p['views'])} lượt xem{base})"


def stat_tiles(meta: dict, n_picks: int, n_now: int) -> list[tuple[str, str]]:
    tc = meta["tier_counts"]
    return [
        (str(meta["accounts_ok"]), f"kênh quét được trên {meta['accounts_scanned']}"),
        (str(meta["posts_in_window"]), f"video về AI đăng trong {meta['window_hours']} giờ"),
        (str(tc.get("mega", 0) + tc.get("viral", 0) + tc.get("breakout", 0)), f"video vượt mức thường ({tc.get('mega', 0)} siêu viral, {tc.get('viral', 0)} viral, {tc.get('breakout', 0)} bứt phá)"),
        (str(n_picks), f"video chọn làm chủ đề, {n_now} video nên làm ngay"),
    ]


def context_sections(cand: dict) -> list[tuple[str, str]]:
    ctx = cand.get("context", {})
    out = []
    tags = ctx.get("top_hashtags") or []
    if tags:
        rows = "".join(f'<li><b>#{e(t["tag"])}</b> <span class="muted num">{t["videos"]} video, {num(t["views"])} lượt xem</span></li>' for t in tags[:15])
        out.append(("Hashtag xuất hiện nhiều trong các video đạt ngưỡng", f"<ul>{rows}</ul>"))
    return out


def method_html(meta: dict) -> str:
    S = meta["settings"]
    T, W, SC = S["tiers"], S["weights"]["score"], S["scales"]
    failed = ", ".join("@" + a for a in meta["accounts_failed"]) or "không có"
    fourth = ("Tỷ lệ lượt thích trên lượt xem." if meta.get("has_engagement_stats")
              else "Lượt xem chia cho số người đăng ký.")
    return f"""
        <p>YouTube không công bố ngưỡng viral. Một video được coi là nổi khi nó <b>vượt xa mức thường của chính kênh đó</b>. YouTube tìm kiếm và đề xuất kéo lượt xem dài hơn TikTok, nên cửa sổ quét dài hơn (mặc định 72 giờ) và đây là nguồn để <b>lấy chủ đề</b>: xem kênh lớn đang nói gì về AI, không phải để học công thức video ngắn.</p>
        <ul>
          <li><b>Quy mô ({int(W['scale'] * 100)}% điểm).</b> Lượt xem, thang log từ {num(SC['views_floor'])} đến {num(SC['views_ceiling'])}.</li>
          <li><b>Độ vượt trội ({int(W['outlier'] * 100)}%).</b> Lượt xem chia cho trung vị lượt xem các video khác cùng dạng (Shorts hoặc video dài) của kênh, chỉ tính video đã đăng hơn một ngày.</li>
          <li><b>Tốc độ ({int(W['velocity'] * 100)}%).</b> Lượt xem mỗi giờ kể từ lúc đăng.</li>
          <li><b>Phần thứ tư ({int(W['fourth'] * 100)}%).</b> {fourth}</li>
        </ul>
        <ul>
          <li><span class="pill t-mega">Siêu viral</span> từ {num(T['mega_views'])} lượt xem.</li>
          <li><span class="pill t-viral">Viral</span> từ {num(T['viral_views'])} lượt xem và gấp {T['viral_outlier']} lần mức thường, hoặc gấp {T['viral_alt_outlier']} lần với từ {num(T['viral_alt_views'])} lượt xem.</li>
          <li><span class="pill t-breakout">Bứt phá</span> gấp {T['breakout_outlier']} lần mức thường, từ {num(T['breakout_views'])} lượt xem.</li>
          <li><span class="pill t-rising">Đang lên</span> đăng chưa quá {T['rising_max_age_hours']} giờ, từ {num(T['rising_views_per_hour'])} lượt xem mỗi giờ.</li>
          <li><span class="pill t-hot">Đáng chú ý</span> qua ngưỡng {num(S['min_views'])} lượt xem nhưng chưa đạt các mức trên.</li>
        </ul>
        <p><b>Giới hạn.</b> Chỉ thấy 15 video mới nhất của các kênh trong danh sách theo dõi. Không có bình luận, chia sẻ, thời lượng. Tiêu đề và hashtag quyết định video có "về AI" hay không (mô tả không được dùng), nên có thể sót video nói về AI mà tiêu đề không nhắc.</p>
        <p class="foot">Nguồn: nguồn cấp công khai của kênh ({meta['sources_used'].get('youtube_feed', 0)} lượt), trang kênh ({meta['sources_used'].get('youtube_page', 0)} lượt). Kênh không lấy được lần này: {e(failed)}.</p>"""
