#!/usr/bin/env python3
"""Tests for the content critic. Stdlib only: python3 -m unittest discover."""
import unittest
from critic import analyse


class TestLength(unittest.TestCase):
    def test_over_hard_limit_is_blocking(self):
        issues, _, _ = analyse("word " * 100, "x")  # ~500 chars, X caps at 280
        self.assertTrue(any("exceeds" in i for i in issues))

    def test_over_visible_is_advisory_not_blocking(self):
        issues, notes, _ = analyse("a" * 400 + "?", "linkedin")
        self.assertEqual(issues, [])
        self.assertTrue(any("truncation" in n for n in notes))

    def test_empty_draft_is_blocking(self):
        issues, _, _ = analyse("   ", "tiktok")
        self.assertTrue(issues)


class TestHook(unittest.TestCase):
    def test_filler_opener_flagged(self):
        issues, _, _ = analyse("In this video I explain pricing. What do you charge?", "tiktok")
        self.assertTrue(any("filler" in i for i in issues))

    def test_strong_opener_clean(self):
        issues, _, _ = analyse("Most freelancers underprice by 40%. What do you charge?", "tiktok")
        self.assertEqual(issues, [])


class TestSuppressors(unittest.TestCase):
    def test_link_in_bio_flagged(self):
        issues, _, _ = analyse("Great tool. Link in bio. Worth it?", "instagram")
        self.assertTrue(any("link in bio" in i for i in issues))

    def test_case_insensitive(self):
        issues, _, _ = analyse("Get it now. BUY NOW. Thoughts?", "tiktok")
        self.assertTrue(any("buy now" in i for i in issues))

    def test_url_flagged_where_links_penalised(self):
        issues, _, _ = analyse("Read it at https://example.com — useful?", "linkedin")
        self.assertTrue(any("link" in i.lower() for i in issues))

    def test_url_allowed_where_links_are_fine(self):
        issues, _, _ = analyse("Full guide: https://example.com. Useful?", "pinterest")
        self.assertEqual(issues, [])


class TestHashtags(unittest.TestCase):
    def test_x_rejects_any_hashtag(self):
        issues, _, _ = analyse("Shipped it. Worth it? #buildinpublic", "x")
        self.assertTrue(any("does not reward hashtags" in i for i in issues))

    def test_too_many_is_blocking(self):
        text = "Real hook here. Thoughts? " + " ".join(f"#tag{i}" for i in range(9))
        issues, _, _ = analyse(text, "tiktok")
        self.assertTrue(any("exceeds" in i for i in issues))

    def test_dead_tags_noted(self):
        _, notes, _ = analyse("Real hook. Thoughts? #fyp #viral #pricing", "tiktok")
        self.assertTrue(any("target no one" in n for n in notes))

    def test_tags_excluded_from_length_count(self):
        # 8 short tags must not push a short caption over the visible limit.
        text = "Short punchy hook. Agree? " + " ".join(f"#t{i}" for i in range(8))
        issues, notes, _ = analyse(text, "instagram")
        self.assertFalse(any("truncation" in n for n in notes))


class TestClose(unittest.TestCase):
    def test_missing_question_noted(self):
        _, notes, _ = analyse("Most freelancers underprice by 40%.", "tiktok")
        self.assertTrue(any("question" in n.lower() for n in notes))

    def test_question_satisfies(self):
        _, notes, _ = analyse("Most freelancers underprice by 40%. What do you charge?", "tiktok")
        self.assertFalse(any("question" in n.lower() for n in notes))


class TestCleanDraft(unittest.TestCase):
    def test_fully_clean_draft_has_nothing_flagged(self):
        text = ("Most freelance developers underprice by 40%. Here is the math. "
                "What do you charge? #freelance #pricing #devlife")
        issues, notes, tags = analyse(text, "tiktok")
        self.assertEqual(issues, [])
        self.assertEqual(notes, [])
        self.assertEqual(len(tags), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
