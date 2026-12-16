import datetime as dt
from pathlib import Path
import runpy
import unittest

import evidence
import aihot_leads


class EvidenceTests(unittest.TestCase):
    def test_discovery_window_and_duplicates(self):
        def lead(time, url):
            return f"1. [标题](https://aihot.news/items/abcdef) 发布于 {time}\n原文：https://{url}\n"
        raw = (lead("12-31 07:59","example.org/old") + lead("12-31 08:00","example.org/start")
               + lead("12-31 10:00","example.org/start/?utm_source=feed")
               + lead("01-01 07:59","example.org/end") + lead("01-01 08:00","example.org/late")
               + lead("01-01 07:59","news.aihot.news/items/other"))
        leads = list(aihot_leads.extract(raw,dt.date(2027,1,1),set()))
        self.assertEqual([r["url"] for r in leads],["https://example.org/start","https://example.org/end"])
        self.assertTrue(leads[0]["reported_time"].startswith("2026-12-31"))

    def test_reporting(self):
        self.assertFalse(evidence.reporting("https://www.ithome.com/a","据路透报道"))
        self.assertFalse(evidence.reporting("https://openai.com/a","The Verge"))
        self.assertFalse(evidence.eligible("https://aihot.news./items/a"))
        self.assertEqual(evidence.family("https://claude.com/x"),evidence.family("https://anthropic.com/y"))

    def test_paper(self):
        row = dict(source="HF",url="https://huggingface.co/papers/2611.38688")
        self.assertEqual(evidence.references([row],dict(id=0))[0]["url"],"https://arxiv.org/abs/2611.38688")
        for ids in [[0],[2],[-1]]:
            with self.assertRaises(ValueError):
                evidence.references([row],dict(id=0,also=ids))

    def test_signal(self):
        with self.assertRaises(ValueError):
            evidence.check_signal("值得期待。","标题","事实",True)
        with self.assertRaises(ValueError):
            evidence.check_signal("重复"*40,"标题","重复"*40,False)

    def test_feed(self):
        feed=runpy.run_path(str(Path(__file__).with_name("fetch-rss.py")))
        self.assertEqual(feed["parse_date"]("2026-12-12 10:30:10  +0800").utcoffset(),dt.timedelta(hours=8))
        pattern=feed["AI_KEYWORD_RE"]
        self.assertFalse(pattern.search("additional storage volumes"))
        self.assertTrue(pattern.search("RAG 检索"))
        self.assertTrue(pattern.search("新AI模型"))
        site=runpy.run_path(str(Path(__file__).with_name("build-site.py")))
        for group in site["load_rss_feeds"]().values():
            for row in group:
                self.assertNotIn("|",row["url"])

    def test_canonical_url_key_and_hf_daily_papers_window(self):
        self.assertEqual(
            evidence.url_key("https://www.36kr.com/newsflashes/123?f=rss&utm_source=feed"),
            evidence.url_key("https://36kr.com/newsflashes/123/"),
        )
        feed = runpy.run_path(str(Path(__file__).with_name("fetch-rss.py")))
        self.assertEqual(
            feed["normalize_url"]("https://www.36kr.com/newsflashes/123?f=rss&utm_medium=x"),
            feed["normalize_url"]("https://36kr.com/newsflashes/123/"),
        )
        # HF Daily Papers: arXiv publishedAt is 4 days old, but submittedOnDailyAt is in window.
        sample = [{
            "publishedAt": "2026-12-10T19:00:00.000Z",
            "paper": {
                "id": "2612.18501",
                "title": "Test World Model Paper",
                "upvotes": 142,
                "publishedAt": "2026-12-11T00:00:00.000Z",
                "submittedOnDailyAt": "2026-12-15T00:00:00.000Z",
                "summary": "A world model summary.",
            },
        }]
        cutoff = dt.datetime(2026, 12, 15, 0, 0, tzinfo=dt.timezone.utc)
        end = dt.datetime(2026, 12, 16, 0, 0, tzinfo=dt.timezone.utc)
        import json
        from unittest.mock import patch
        with patch.dict(feed["fetch_hf_papers"].__globals__, {"fetch_bytes": lambda _u: json.dumps(sample).encode()}):
            _, papers, err = feed["fetch_hf_papers"](cutoff, end, "2026-12-16")
        self.assertIsNone(err)
        self.assertEqual(len(papers), 1)
        self.assertIn("142↑", papers[0]["title"])
        self.assertEqual(papers[0]["publishedAt"], "2026-12-15T00:00:00+00:00")
