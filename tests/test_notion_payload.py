import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent-tim-chu-de-viral-tiktok/scripts"))
from core.notion import build_payload


class NotionPayloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.day = "2026-11-27"
        self.title = "⭐ Giữ tiêu đề & dấu sao"
        self.write("config/notion-export.json", {"data_source_id": "collection://test"})
        self.profile("7")
        self.pick = {
            "id": "a", "channel": "Kênh thử", "title_vi": self.title, "priority": "lam-ngay",
            "summary_vi": "Tóm tắt nguồn", "why_viral": [{"factor": "Số liệu", "evidence": "Có dữ liệu nguồn"}],
            "vn_angle": "Góc riêng", "tiktok": {"format": "Người dẫn", "length": "45 giây", "hook": "Câu mở riêng",
            "beats": ["Nhịp đầu", "Nhịp cuối"], "caption": "Caption riêng", "hashtags": ["#AI"]},
            "video": {"fit": "Nên làm", "outline": ["Mở rộng"], "note": "Chưa thử"},
            "effort": "thấp", "deadline": "hôm nay", "fit": 4, "risk": "Cần kiểm nguồn"
        }
        for p in ("x", "tiktok", "youtube"):
            self.write(f"data/{p}/{self.day}/candidates.json", {"meta": {"date": self.day}, "posts": [{
                "id": "a", "author": "test", "url": "https://example.com/source", "views": None, "outlier_ratio": None
            }]})
            self.write(f"data/{p}/{self.day}/analysis.json", {"date": self.day, "picks": [self.pick] if p == "x" else []})
            self.text(f"reports/{p}/{self.day}.html", "<h1>⭐ Giữ tiêu đề &amp; dấu sao</h1>")
        self.text(f"reports/tong-hop/{self.day}.html", "<h1>⭐ Giữ tiêu đề &amp; dấu sao</h1>")
        self.summary = {"date": self.day, "channels": [{"channel": "Kênh thử", "topics": [{"platform": "x", "id": "a"}]}]}
        self.save_summary()

    def text(self, path, content):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")

    def write(self, path, content):
        self.text(path, json.dumps(content, ensure_ascii=False))

    def profile(self, limit):
        self.text("config/kenh.md", "Số ý tưởng mỗi kênh mỗi lần quét: " + limit)

    def save_summary(self):
        self.write(f"data/tong-hop/{self.day}.json", self.summary)

    def test_partial_report_preserves_title_missing_metrics_and_full_plan(self):
        result = build_payload(self.root, self.day)
        self.assertEqual(len(result["pages"]), 1)  # Does not invent six missing ideas.
        page = result["pages"][0]
        self.assertEqual(page["properties"]["Ý tưởng"], self.title)
        self.assertIsNone(page["properties"]["Lượt xem nguồn"])
        self.assertIsNone(page["properties"]["Vượt nền (lần)"])
        self.assertEqual(page["properties"]["Khóa nhập"], self.day + "|Kênh thử|x|a")
        self.assertEqual(page["properties"]["Nhóm ngày"], self.day)
        for field in ("Tóm tắt nguồn", "Câu mở riêng", "Nhịp đầu", "Nhịp cuối", "Caption riêng", "#AI", "Cần kiểm nguồn"):
            self.assertIn(field, page["content"])

    def test_rejects_title_drift_in_consolidated_html(self):
        self.text(f"reports/tong-hop/{self.day}.html", "Một tiêu đề được diễn giải lại")
        with self.assertRaisesRegex(ValueError, "Tiêu đề"):
            build_payload(self.root, self.day)

    def test_reddit_export_preserves_upvotes_without_inventing_views(self):
        self.write(f"data/reddit/{self.day}/candidates.json", {
            "meta": {"date": self.day}, "posts": [{
                "id": "a", "author": "r/ClaudeAI", "url": "https://www.reddit.com/r/ClaudeAI/comments/a/",
                "views": None, "upvotes": 800, "comments": 120, "outlier_ratio": 4,
                "outlier_basis": "điểm upvote so với bài nổi thường của subreddit"
            }]
        })
        self.write(f"data/reddit/{self.day}/analysis.json", {"date": self.day, "picks": [self.pick]})
        self.text(f"reports/reddit/{self.day}.html", "<h1>⭐ Giữ tiêu đề &amp; dấu sao</h1>")
        self.summary["channels"][0]["topics"] = [{"platform": "reddit", "id": "a"}]
        self.save_summary()

        page = build_payload(self.root, self.day)["pages"][0]
        self.assertEqual(page["properties"]["Ý tưởng"], self.title)
        self.assertEqual(page["properties"]["Nền tảng"], "Reddit")
        self.assertIsNone(page["properties"]["Lượt xem nguồn"])
        self.assertEqual(page["properties"]["Vượt nền (lần)"], 4)
        self.assertTrue(page["properties"]["Khóa nhập"].endswith("|reddit|a"))
        self.assertIn("800 điểm upvote, 120 bình luận", page["content"])
        self.assertIn("Câu mở riêng", page["content"])

    def test_unfinished_optional_reddit_does_not_block_core_export(self):
        self.write(f"data/reddit/{self.day}/candidates.json", {"meta": {"date": self.day}, "posts": []})
        pages = build_payload(self.root, self.day)["pages"]
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0]["properties"]["Nền tảng"], "X")

    def test_rejects_selected_reddit_without_completed_report(self):
        self.write(f"data/reddit/{self.day}/candidates.json", {"meta": {"date": self.day}, "posts": []})
        self.write(f"data/reddit/{self.day}/analysis.json", {"date": self.day, "picks": []})
        self.summary["channels"][0]["topics"] = [{"platform": "reddit", "id": "a"}]
        self.save_summary()
        with self.assertRaisesRegex(ValueError, "chưa có đủ dữ liệu"):
            build_payload(self.root, self.day)

    def test_rejects_duplicate_source(self):
        self.summary["channels"][0]["topics"] *= 2
        self.save_summary()
        with self.assertRaisesRegex(ValueError, "lặp"):
            build_payload(self.root, self.day)

    def test_rejects_snapshot_changed_after_analysis(self):
        path = self.root / f"data/x/{self.day}/candidates.json"
        analysis = {"date": self.day, "picks": [self.pick], "candidate_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        self.write(f"data/x/{self.day}/analysis.json", analysis)
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Snapshot"):
            build_payload(self.root, self.day)

    def test_rejects_more_ideas_than_profile_allows(self):
        second = copy.deepcopy(self.pick)
        second["id"] = "b"
        self.write(f"data/x/{self.day}/analysis.json", {"date": self.day, "picks": [self.pick, second]})
        self.summary["channels"][0]["topics"].append({"platform": "x", "id": "b"})
        self.save_summary()
        self.profile("1")
        with self.assertRaisesRegex(ValueError, "vượt cấu hình"):
            build_payload(self.root, self.day)

    def test_rejects_mixed_dates(self):
        self.write(f"data/youtube/{self.day}/analysis.json", {"date": "2026-11-26", "picks": []})
        with self.assertRaisesRegex(ValueError, "Ngày"):
            build_payload(self.root, self.day)

    def test_date_and_group_columns_can_follow_existing_schema(self):
        self.write("config/notion-export.json", {"data_source_id": "collection://test", "date_property": "Ngày quét",
                   "group_property": "Đợt", "dedupe_property": "Mã nhập"})
        props = build_payload(self.root, self.day)["pages"][0]["properties"]
        self.assertEqual(props["date:Ngày quét:start"], self.day)
        self.assertEqual(props["Đợt"], self.day)
        self.assertTrue(props["Mã nhập"].endswith("|x|a"))


if __name__ == "__main__":
    unittest.main()
