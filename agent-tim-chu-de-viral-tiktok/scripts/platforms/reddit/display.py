"""Cách bày số liệu của Reddit trong báo cáo. core/report.py đọc các hằng số và hàm ở đây."""
from __future__ import annotations

from html import escape as e

from core.util import num, short, times

NAME = "Reddit"
NOUN = "bài"
TITLE = "Chủ đề AI đang được bàn nhiều trên Reddit"
PAGE_TITLE = "Chủ đề AI trên Reddit"
OPEN_LABEL = "Mở bài gốc trên Reddit"
FRESHNESS_NOTE = ("Điểm upvote và số bình luận lấy từ kho lưu trữ công khai Arctic Shift, không lấy trực tiếp từ Reddit. "
                  "Kho này cập nhật chậm: bài dưới khoảng 36 giờ thường có điểm thấp hơn số thật. Mở bài gốc để xem số mới nhất và đọc bình luận.")

# Reddit không có lượt xem: cột số chính của báo cáo là điểm upvote, và tên nguồn là r/tên (không có dấu @).
PRIMARY = ("upvotes", "Upvote", "điểm upvote")
AUTHOR_PREFIX = ""

SIGNAL = {"vuot-xa-muc-thuong": "Gấp 3 lần bài nổi thường của subreddit", "tranh-luan": "Bình luận nhiều so với upvote",
          "lan-nhieu-sub": "Xuất hiện ở nhiều subreddit", "con-moi": "Dưới 24 giờ",
          "diem-chua-chot": "Điểm chưa chốt, thường thấp hơn số thật", "co-anh-video": "Có ảnh hoặc video",
          "cau-hoi": "Tiêu đề là câu hỏi"}
WARN_SIGNALS = {"diem-chua-chot"}
ORIGIN = {"tin": "Tin và bàn luận chung về AI", "thuc-hanh": "Thực hành, công cụ", "sang-tao": "Sáng tạo bằng AI",
          "doi-song": "Công việc, kinh doanh, đời sống"}
SCORE_BARS = [("Quy mô", "scale"), ("Độ vượt trội", "outlier"), ("Tốc độ", "velocity"), ("Bàn luận", "discussion")]
QUICK_COL = ("Bình luận", lambda p: short(p["comments"]))


def metrics(p: dict) -> list[tuple[str, str, bool]]:
    return [
        (num(p["upvotes"]), "Điểm upvote", True),
        (num(p["comments"]), "Bình luận", True),
        (times(p["outlier_ratio"]) if p["outlier_ratio"] is not None else "–", "So với bài nổi thường của subreddit", True),
        (num(p.get("baseline_median_upvotes")), "Mức bài nổi thường", False),
        (f"{p['upvotes_per_hour']:.0f}/giờ".replace(".", ","), "Upvote mỗi giờ", False),
        (num(p["followers"]) if p.get("followers") else "–", "Thành viên subreddit", False),
    ]


def media_note(p: dict) -> list[str]:
    out = [f"bài {p.get('media', 'chữ')}"]
    if p.get("flair"):
        out.append(f"nhãn “{p['flair']}”")
    return out


def extra_html(p: dict) -> str:
    also = p.get("also_in") or []
    if not also:
        return ""
    items = ", ".join(f'{e(a["subreddit"])} ({num(a["upvotes"])} upvote)' for a in also)
    return f'<p class="quote">Cũng được đăng ở: {items}</p>'


def brief_source(p: dict) -> str:
    base = f", gấp {times(p['outlier_ratio'])} bài nổi thường của subreddit" if p["outlier_ratio"] is not None else ""
    return f"{p['url']} ({p['author']}, {num(p['upvotes'])} upvote, {num(p['comments'])} bình luận{base})"


def stat_tiles(meta: dict, n_picks: int, n_now: int) -> list[tuple[str, str]]:
    tc = meta["tier_counts"]
    return [
        (str(meta["accounts_ok"]), f"subreddit quét được trên {meta['accounts_scanned']}"),
        (str(meta["posts_in_window"]), f"bài trong {meta['window_hours']} giờ (sau khi lọc)"),
        (str(tc.get("mega", 0) + tc.get("viral", 0) + tc.get("breakout", 0)), f"bài nổi bật ({tc.get('mega', 0)} rất lớn, {tc.get('viral', 0)} viral, {tc.get('breakout', 0)} bứt phá)"),
        (str(n_picks), f"bài chọn làm chủ đề, {n_now} bài nên làm ngay"),
    ]


def context_sections(cand: dict) -> list[tuple[str, str]]:
    ctx = cand.get("context", {})
    out = []
    multi = ctx.get("multi_subreddit") or []
    if multi:
        rows = "".join(f'<li><a href="{e(m["url"])}" target="_blank" rel="noopener">{e(m["title"])}</a> '
                       f'<span class="muted num">{e(", ".join(m["subreddits"]))}; {num(m["upvotes"])} upvote ở nơi cao nhất</span></li>' for m in multi)
        out.append(("Chủ đề xuất hiện ở nhiều subreddit cùng lúc", f"<ul>{rows}</ul>"))
    flairs = ctx.get("top_flairs") or []
    if flairs:
        rows = "".join(f'<li><b>{e(f["flair"])}</b> <span class="muted num">{f["posts"]} bài, {num(f["upvotes"])} upvote</span></li>' for f in flairs)
        out.append(("Nhãn bài (flair) xuất hiện nhiều trong các bài đạt ngưỡng", f"<ul>{rows}</ul>"))
    return out


def method_html(meta: dict) -> str:
    S = meta["settings"]
    T, W = S["tiers"], S["weights"]["score"]
    failed = ", ".join("r/" + a for a in meta["accounts_failed"]) or "không có"
    partial = ", ".join("r/" + a for a in meta.get("accounts_partial", [])) or "không có"
    return f"""
        <p>Reddit là nơi người dùng tự kể chuyện, hỏi và cãi nhau về AI, nên đây là nguồn để <b>lấy chủ đề và câu hỏi thật</b>: người ta đang vướng gì, bực gì, khoe gì. Không phải nguồn để học công thức video.</p>
        <ul>
          <li><b>Quy mô ({int(W['scale'] * 100)}% điểm).</b> Điểm upvote (upvote trừ downvote), thang log.</li>
          <li><b>Độ vượt trội ({int(W['outlier'] * 100)}%).</b> Điểm upvote chia cho trung vị của các bài cao điểm nhất trong cùng subreddit, chỉ tính bài đã đăng hơn {S['baseline_min_age_hours']} giờ. Cách so này giúp bài của subreddit nhỏ không bị bài của subreddit lớn đè.</li>
          <li><b>Tốc độ ({int(W['velocity'] * 100)}%).</b> Upvote mỗi giờ kể từ lúc đăng.</li>
          <li><b>Bàn luận ({int(W['fourth'] * 100)}%).</b> Số bình luận. Bài nhiều bình luận là bài có điều để nói lại.</li>
        </ul>
        <ul>
          <li><span class="pill t-mega">Siêu viral</span> từ {num(T['mega_upvotes'])} upvote.</li>
          <li><span class="pill t-viral">Viral</span> từ {num(T['viral_upvotes'])} upvote và gấp {T['viral_outlier']} lần bài nổi thường, hoặc gấp {T['viral_alt_outlier']} lần với từ {num(T['viral_alt_upvotes'])} upvote.</li>
          <li><span class="pill t-breakout">Bứt phá</span> gấp {T['breakout_outlier']} lần bài nổi thường, từ {num(T['breakout_upvotes'])} upvote.</li>
          <li><span class="pill t-rising">Đang lên</span> đăng chưa quá {T['rising_max_age_hours']} giờ, từ {T['rising_upvotes_per_hour']} upvote mỗi giờ.</li>
          <li><span class="pill t-hot">Đáng chú ý</span> qua ngưỡng {num(S['min_upvotes'])} upvote nhưng chưa đạt các mức trên.</li>
        </ul>
        <p><b>Giới hạn.</b> Số liệu đến từ kho lưu trữ công khai, chậm hơn Reddit: bài dưới {S.get('unsettled_hours', 36)} giờ có điểm thấp hơn số thật, nên tin rất mới có thể bị xếp thấp hoặc sót. Không có lượt xem, tỷ lệ upvote hay nội dung bình luận. Chỉ thấy subreddit trong danh sách theo dõi. Subreddit rất đông có thể chỉ được phủ một phần cửa sổ.</p>
        <p class="foot">Nguồn: Arctic Shift ({meta['sources_used'].get('arctic_shift_posts', 0)} lượt lấy bài). Subreddit không lấy được lần này: {e(failed)}. Chỉ phủ một phần cửa sổ: {e(partial)}.</p>"""
