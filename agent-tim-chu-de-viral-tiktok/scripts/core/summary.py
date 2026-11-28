"""Báo cáo tổng hợp: từ các báo cáo X, TikTok, YouTube và Reddit (nếu có), chọn ra vài chủ đề nên làm cho từng kênh của người dùng.

Phần chọn do Claude làm và ghi vào data/tong-hop/<ngày>.json (xem định dạng bên dưới). Máy lấy tiêu đề, hook và số liệu
từ analysis.json và candidates.json của từng nền tảng theo ID, nên con số không bao giờ do AI "nhớ lại".

    {
      "date": "YYYY-MM-DD",
      "headline": "1–2 câu: hôm nay nên làm gì",
      "channels": [
        {"channel": "Tên ngắn đúng như trong kenh.md",
         "topics": [{"platform": "x | tiktok | youtube | reddit", "id": "ID bài trong candidates.json",
                     "why": "Vì sao chọn chủ đề này cho kênh này (1–2 câu)",
                     "note": "Một điều cần kiểm tra trước khi làm (tuỳ chọn, 1 câu)"}]}
      ]
    }

Chạy qua CLI chung:  viral.py tonghop [--date YYYY-MM-DD]
Kết quả: reports/tong-hop/<ngày>.html và latest.html
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from html import escape as e

from .report import CSS, PRIORITY, SLOT, TIER, order_picks
from .store import ROOT, Store
from .util import age, num, times

PLATFORM_NAME = {"x": "X", "tiktok": "TikTok", "youtube": "YouTube", "reddit": "Reddit"}
# Số chính và tiền tố tên nguồn theo nền tảng. Reddit không có lượt xem: dùng điểm upvote, và nguồn là r/tên.
PRIMARY = {"reddit": ("upvotes", "điểm upvote")}
AUTHOR_PREFIX = {"reddit": ""}

EXTRA_CSS = r"""
.chan{display:flex;flex-direction:column;gap:14px}
.chan > h2{font-size:24px;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.chan > h2 small{font-size:14px;font-weight:500;color:var(--muted)}
.topics{display:flex;flex-direction:column;gap:14px}
.topic{background:var(--surface);border:1px solid var(--line);border-left:8px solid var(--accent);border-radius:12px;padding:18px 20px;display:flex;flex-direction:column;gap:12px}
.topic.t-hot{box-shadow:0 0 0 3px var(--accent-soft)}
.topic .head{display:flex;gap:14px;align-items:flex-start}
.topic .no{font-family:var(--mono);font-size:34px;font-weight:700;line-height:1;color:var(--accent);min-width:40px}
.topic h3{font-size:20px}
.topic h3 a{color:var(--ink);text-decoration:none}
.topic h3 a:hover{color:var(--accent);text-decoration:underline}
.topic .src{font-size:14px;color:var(--muted);margin-top:4px}
.topic .why{font-size:16px}
.topic .why b{color:var(--accent)}
.row-nums{display:flex;gap:10px;flex-wrap:wrap}
.row-nums .m{border:1px solid var(--line);border-radius:8px;min-width:120px}
.topic .links{display:flex;gap:10px;flex-wrap:wrap}
.empty{color:var(--muted);font-style:italic}
"""


def _load(platform: str, date: str):
    day = Store(platform).day_dir(date)
    if not day or not (day / "candidates.json").exists() or not (day / "analysis.json").exists():
        return None
    cand = json.loads((day / "candidates.json").read_text(encoding="utf-8"))
    an = json.loads((day / "analysis.json").read_text(encoding="utf-8"))
    by_id = {p["id"]: p for p in cand["posts"]}
    picks, _, _ = order_picks(an, by_id)
    pk_by_id = {pk["id"]: (i, pk, p) for i, (pk, p) in enumerate(picks, 1)}
    return {"date": cand["meta"]["date"], "pk": pk_by_id}


def render(date: str = "") -> int:
    src = ROOT / "data" / "tong-hop"
    path = (src / f"{date}.json") if date else (sorted(src.glob("*.json"))[-1] if src.exists() and list(src.glob("*.json")) else None)
    if not path or not path.exists():
        print("Thiếu data/tong-hop/<ngày>.json. Hãy chọn chủ đề cho từng kênh rồi ghi file này (xem đầu file core/summary.py).", file=sys.stderr)
        return 1
    T = json.loads(path.read_text(encoding="utf-8"))
    day = T["date"]
    plat = {n: _load(n, day) for n in PLATFORM_NAME}
    d = datetime.strptime(day, "%Y-%m-%d")

    sections, problems = [], []
    for ch in T["channels"]:
        cards = []
        for n, tp in enumerate(ch.get("topics", []), 1):
            P = plat.get(tp["platform"])
            hit = P["pk"].get(str(tp["id"])) if P else None
            if not hit:
                problems.append(f"{tp['platform']}:{tp['id']}")
                continue
            rank, pk, p = hit
            tk = pk.get("tiktok") or {}
            pkey, plabel = PRIMARY.get(tp["platform"], ("views", "lượt xem"))
            nums = [(num(p.get(pkey)), plabel)]
            if tp["platform"] == "reddit":
                nums.append((num(p.get("comments")), "bình luận"))
            if p.get("baseline_posts") and p.get("outlier_ratio") is not None:
                nums.append((times(p["outlier_ratio"]), "so với bài nổi thường của subreddit" if tp["platform"] == "reddit"
                             else "so với mức thường của kênh"))
            nums.append((age(p["age_hours"]), "kể từ lúc đăng"))
            nums_html = "".join(f'<div class="m key"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in nums)
            detail = f'../{tp["platform"]}/{day}.html#p{rank}'
            prio = pk.get("priority", "nen-lam")
            cards.append(f"""
      <article class="topic{' t-hot' if prio == 'lam-ngay' else ''}">
        <div class="head">
          <div class="no">{n}</div>
          <div>
            <div class="tags">
              <span class="prio p-{e(prio)}">{e(PRIORITY.get(prio, prio))}</span>
              <span class="chip">{e(PLATFORM_NAME[tp['platform']])}</span>
              {f'<span class="chip">{e(SLOT.get(pk["slot"], pk["slot"]))}</span>' if pk.get('slot') else ''}
              <span class="pill t-{e(p['tier'])}">{e(TIER.get(p['tier'], p['tier']))}</span>
            </div>
            <h3><a href="{e(p['url'])}" target="_blank" rel="noopener">{e(pk.get('title_vi', ''))} ↗</a></h3>
            <div class="src">{AUTHOR_PREFIX.get(tp['platform'], '@')}{e(p['author'])}</div>
          </div>
        </div>
        <p class="why"><b>Vì sao chọn.</b> {e(tp.get('why', ''))}</p>
        {f'<p class="hook">{e(tk.get("hook", ""))}</p>' if tk.get('hook') else ''}
        <div class="row-nums">{nums_html}</div>
        {f'<p class="risk"><b>Kiểm trước</b> {e(tp["note"])}</p>' if tp.get('note') else ''}
        <div class="links">
          <a class="btn primary" href="{e(p['url'])}" target="_blank" rel="noopener">Mở bài gốc</a>
          <a class="btn" href="{e(detail)}">Xem kịch bản chi tiết</a>
        </div>
      </article>""")
        body = "".join(cards) or '<p class="empty">Hôm nay chưa có chủ đề nào đủ chuẩn cho kênh này.</p>'
        sub = f"<small>{e(ch['sub'])}</small>" if ch.get("sub") else ""
        sections.append(f'<section class="chan"><h2>{e(ch.get("full_name") or ch["channel"])}{sub}</h2><div class="topics">{body}</div></section>')

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nên làm nội dung nào {d.strftime('%d-%m-%Y')}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>{CSS}{EXTRA_CSS}</style>
</head>
<body>
<div class="wrap">
  <header class="mast">
    <span class="eyebrow">Tổng hợp · {d.strftime('%d/%m/%Y')}</span>
    <h1>Nên làm nội dung nào hôm nay</h1>
    {f'<p class="lede">{e(T["headline"])}</p>' if T.get('headline') else ''}
  </header>
  {"".join(sections)}
</div>
</body>
</html>
"""
    out_dir = ROOT / "reports" / "tong-hop"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{day}.html").write_text(html, encoding="utf-8")
    (out_dir / "latest.html").write_text(html, encoding="utf-8")
    print(f"ĐÃ LƯU: {out_dir / (day + '.html')}")
    if problems:
        print("CẢNH BÁO: các chủ đề sau không khớp ý tưởng nào trong analysis.json của nền tảng đó (bị bỏ qua):", ", ".join(problems), file=sys.stderr)
        return 1
    return 0
