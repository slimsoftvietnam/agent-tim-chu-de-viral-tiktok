import json
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "agent-tim-chu-de-viral-tiktok"
sys.path.insert(0, str(ROOT / "scripts"))
from platforms import OPTIONAL, PLATFORMS  # noqa: E402
from platforms.reddit import display  # noqa: E402
from platforms.reddit.collector import norm_post, score_post, topic_key  # noqa: E402

SETTINGS = json.loads((ROOT / "assets/config-mau/reddit/settings.json").read_text(encoding="utf-8"))


def raw(**kw):
    base = {"id": "abc1", "title": "I used Claude to plan my week", "selftext": "Here is how.", "author": "someone",
            "created_utc": int(time.time()) - 50 * 3600, "score": 800, "num_comments": 120,
            "url": "https://www.reddit.com/r/ClaudeAI/comments/abc1/", "over_18": False}
    return {**base, **kw}


class RedditCollectorTests(unittest.TestCase):
    def test_reddit_is_registered_as_optional(self):
        self.assertIn("reddit", PLATFORMS)
        self.assertIn("reddit", OPTIONAL)

    def test_removed_deleted_and_adult_posts_are_dropped(self):
        self.assertIsNone(norm_post(raw(author="[deleted]"), "ClaudeAI", "www.reddit.com"))
        self.assertIsNone(norm_post(raw(title="[ Removed by moderator ]"), "ClaudeAI", "www.reddit.com"))
        self.assertIsNone(norm_post(raw(selftext="[removed]"), "ClaudeAI", "www.reddit.com"))
        self.assertIsNone(norm_post(raw(over_18=True), "ClaudeAI", "www.reddit.com"))
        self.assertIsNone(norm_post(raw(title="​"), "ClaudeAI", "www.reddit.com"))

    def test_post_has_no_views_and_uses_configured_link_host(self):
        p = norm_post(raw(), "ClaudeAI", "old.reddit.com")
        self.assertIsNone(p["views"])
        self.assertEqual(p["upvotes"], 800)
        self.assertEqual(p["author"], "r/ClaudeAI")
        self.assertEqual(p["url"], "https://old.reddit.com/r/ClaudeAI/comments/abc1/")

    def test_same_external_link_in_two_subreddits_shares_a_topic_key(self):
        a = norm_post(raw(id="a1", title="News A", url="https://example.com/story?utm=1"), "artificial", "www.reddit.com")
        b = norm_post(raw(id="b1", title="Different wording", url="https://example.com/story"), "technology", "www.reddit.com")
        self.assertEqual(topic_key(a), topic_key(b))

    def test_scoring_marks_young_posts_as_unsettled_and_ranks_outliers(self):
        now = time.time()
        old = norm_post(raw(), "ClaudeAI", "www.reddit.com")
        young = norm_post(raw(id="y1", created_utc=int(now) - 5 * 3600, score=90), "ClaudeAI", "www.reddit.com")
        for p in (old, young):
            score_post(p, {"n": 30, "median_upvotes": 200}, now, SETTINGS)
        self.assertEqual(old["outlier_ratio"], 4.0)
        self.assertEqual(old["tier"], "viral")
        self.assertNotIn("diem-chua-chot", old["signals"])
        self.assertIn("diem-chua-chot", young["signals"])
        self.assertIsNone(old["views_per_hour"])

    def test_display_labels_primary_number_as_upvotes(self):
        self.assertEqual(display.PRIMARY[0], "upvotes")
        self.assertEqual(display.AUTHOR_PREFIX, "")
        p = norm_post(raw(), "ClaudeAI", "www.reddit.com")
        p["followers"] = None
        score_post(p, None, time.time(), SETTINGS)
        self.assertEqual(display.metrics(p)[0][1], "Điểm upvote")


if __name__ == "__main__":
    unittest.main()
