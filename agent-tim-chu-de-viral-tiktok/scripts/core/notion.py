"""Prepare full Notion rows from a completed report. No network writes or credentials."""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
from collections import Counter
from datetime import date as calendar_date
from pathlib import Path

from . import store

PLATFORMS = {"x": "X", "tiktok": "TikTok", "youtube": "YouTube", "reddit": "Reddit"}
OPTIONAL = {"reddit"}   # nền tảng tuỳ chọn: ngày nào không quét thì bỏ qua, không coi là lỗi
PRIORITIES = {"lam-ngay": "Làm ngay", "nen-lam": "Nên làm", "theo-doi": "Theo dõi"}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def page_content(day: str, channel: str, platform: str, pick: dict, source: dict) -> str:
    tk, video = pick["tiktok"], pick.get("video") or {}
    priority = PRIORITIES[pick["priority"]]
    lines = [f'Báo cáo <date start="{day}" /> · {channel} · {priority}.',
             f'[Bài nguồn: {source["author"]} trên {PLATFORMS[platform]}]({source["url"]})']
    if platform == "reddit":
        lines += [f'Lúc quét: {source.get("upvotes")} điểm upvote, {source.get("comments")} bình luận '
                  "(số từ kho lưu trữ công khai, bài mới thường thấp hơn số thật)."]
    if pick.get("content_area"):
        lines += ["Mảng nội dung: " + pick["content_area"] + "."]
    lines += ["", "## Bài nguồn nói gì", "", pick["summary_vi"], "", "## Tín hiệu và lý do chọn", ""]
    lines += [f'- **{why["factor"]}:** {why["evidence"]}' for why in pick["why_viral"]]
    basis = source.get("outlier_basis") or ("tương tác có trọng số" if platform == "x" else "lượt xem")
    lines += ["", "Số liệu là ảnh chụp lúc quét. Cơ sở mức vượt nền: " + basis +
              ". Không phải cam kết video làm lại sẽ viral.", "", "## Góc kể cho kênh", "", pick["vn_angle"],
              "", "## Khung video TikTok", "", f'**Định dạng:** {tk["format"]}. **Độ dài:** {tk["length"]}.',
              "", "**Hook:** " + tk["hook"], ""]
    lines += [f"{i}. {beat}" for i, beat in enumerate(tk["beats"], 1)]
    lines += ["", "**Caption:** " + tk["caption"], "", " ".join(tk["hashtags"])]
    if pick.get("format_lesson"):
        lines += ["", "## Điều có thể học từ cách đặt vấn đề", "", pick["format_lesson"]]
    if video:
        lines += ["", "## Nếu làm video dài", "", video.get("fit", ""), "",
                  "**Độ dài:** " + video.get("length", ""), "", "**Tên gợi ý:** " + video.get("title", ""), ""]
        lines += [f"- {beat}" for beat in video.get("outline", [])]
        if video.get("note"):
            lines += ["", video["note"]]
    lines += ["", "## Thực thi và phần cần kiểm", "",
              f'**Công sức:** {pick["effort"]}. **Thời điểm:** {pick["deadline"]}. **Mức hợp kênh:** {pick["fit"]}/5.',
              "", pick["risk"]]
    if pick.get("verification_sources"):
        lines += ["", "## Tài liệu đã đối chiếu", ""]
        lines += [f'- [{r["title"]}]({r["url"]})' for r in pick["verification_sources"]]
    return "\n".join(lines)


def build_payload(root: Path, day: str) -> dict:
    if calendar_date.fromisoformat(day).isoformat() != day:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD.")
    config = read_json(root / "config/notion-export.json")
    if not str(config.get("data_source_id", "")).startswith("collection://"):
        raise ValueError("Chưa có data_source_id collection:// trong config/notion-export.json.")
    summary = read_json(root / "data/tong-hop" / f"{day}.json")
    if summary["date"] != day:
        raise ValueError("Ngày báo cáo tổng hợp không khớp.")
    profile = (root / "config/kenh.md").read_text(encoding="utf-8")
    limit = re.search(r"Số ý tưởng mỗi kênh mỗi lần quét\D*(\d+)", profile)
    per_channel = int(limit.group(1)) if limit else 3
    date_property = config.get("date_property", "Ngày báo cáo")
    group_property = config.get("group_property", "Nhóm ngày")
    key_property = config.get("dedupe_property", "Khóa nhập")
    # Nền tảng tuỳ chọn chỉ được tính khi ngày đó có đủ dữ liệu, phân tích và báo cáo của nó.
    active = [p for p in PLATFORMS if p not in OPTIONAL or all(
        f.exists() for f in (root / "data" / p / day / "candidates.json", root / "data" / p / day / "analysis.json",
                             root / "reports" / p / f"{day}.html"))]
    report_paths = {p: root / "reports" / p / f"{day}.html" for p in (*active, "tong-hop")}
    reports = {p: html.unescape(path.read_text(encoding="utf-8")) for p, path in report_paths.items()}
    sources, picks = {}, {}
    for platform in active:
        path = root / "data" / platform / day / "candidates.json"
        candidates = read_json(path)
        analysis = read_json(path.parent / "analysis.json")
        if candidates["meta"]["date"] != day or analysis["date"] != day:
            raise ValueError("Ngày snapshot/phân tích không khớp: " + platform)
        expected_hash = analysis.get("candidate_sha256")
        if expected_hash and hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
            raise ValueError("Snapshot đã đổi sau phân tích: " + platform)
        sources[platform] = {str(p["id"]): p for p in candidates["posts"]}
        for pick in analysis["picks"]:
            key = (platform, pick["channel"], str(pick["id"]))
            if key in picks:
                raise ValueError("Phân tích có lựa chọn trùng: " + str(key))
            picks[key] = pick
    pages, seen, channel_counts = [], set(), Counter()
    for channel in summary["channels"]:
        name = channel["channel"]
        for rank, topic in enumerate(channel["topics"], 1):
            platform, source_id = topic["platform"], str(topic["id"])
            if platform not in active:
                raise ValueError("Báo cáo tổng hợp chọn một ý từ nền tảng chưa có đủ dữ liệu trong ngày: " + platform)
            source_key = (platform, source_id)
            if source_key in seen:
                raise ValueError("Một nguồn bị chọn lặp trong báo cáo tổng hợp: " + str(source_key))
            seen.add(source_key)
            channel_counts[name] += 1
            if channel_counts[name] > per_channel:
                raise ValueError("Số ý vượt cấu hình của kênh: " + name)
            pick = picks[platform, name, source_id]
            source = sources[platform][source_id]
            title = pick["title_vi"]
            if not title.strip() or any(title not in reports[p] for p in (platform, "tong-hop")):
                raise ValueError("Tiêu đề không khớp HTML: " + title)
            key = "|".join([day, name, platform, source_id])
            properties = {
                "Ý tưởng": title, f"date:{date_property}:start": day,
                f"date:{date_property}:is_datetime": 0, group_property: day,
                "Kênh": name, "Nền tảng": PLATFORMS[platform], "Ưu tiên": PRIORITIES[pick["priority"]],
                # Reddit không có lượt xem; cột này để trống thay vì ghi điểm upvote vào nhầm chỗ (điểm có trong nội dung trang).
                "Lượt xem nguồn": source.get("views"), "Vượt nền (lần)": source.get("outlier_ratio"),
                "Nguồn": source["url"], "Tác giả nguồn": source["author"], "Cần kiểm": pick["risk"],
                "Thứ tự": rank, key_property: key,
            }
            pages.append({"properties": properties, "content": page_content(day, name, platform, pick, source),
                          "full_width": True, "icon": "💡"})
    return {"parent": {"data_source_id": config["data_source_id"]}, "pages": pages}


def prepare(day: str = "") -> int:
    root = store.ROOT
    try:
        if not day:
            paths = sorted((root / "data/tong-hop").glob("????-??-??.json"))
            if not paths:
                raise ValueError("Chưa có báo cáo tổng hợp để xuất.")
            day = paths[-1].stem
        payload = build_payload(root, day)
        dest = root / "data/notion" / f"{day}-payload.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"ĐÃ CHUẨN BỊ: {dest}")
        print(f'{len(payload["pages"])} dòng, tiêu đề khớp HTML. CHƯA ghi lên Notion; dùng công cụ Notion để chống trùng, ghi và kiểm lại.')
        return 0
    except (OSError, ValueError, KeyError, TypeError) as ex:
        print(f"Không chuẩn bị được Notion: {ex}", file=sys.stderr)
        return 1
