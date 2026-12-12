"""Offline regression tests for the backup editor."""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import deepseek_daily as daily


class EditorTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parent
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        for path in ("reports", "memory", "data/items", "scripts"):
            Path(path).mkdir(parents=True)
        for helper in ("add-daily-entry.sh", "add-daily-items.sh", "aggregator-blacklist.txt"):
            shutil.copy(root/helper, "scripts")
        Path("memory/ai-news-tracker.md").write_text(
            "# 历史\n" + "x"*7000 + "\n## 2026-11-13\n| Example | 2026-11-13 | https://example.com | 有关事件 |\n")
        self.day = dt.date(2026, 12, 12)
        self.rows = [dict(url=f"https://example.com/{i}", source=source, kind="rss",
                          title=f"Example {i}", publishedAt="2026-12-11T08:00:00Z")
                     for i, source in enumerate(["The Verge", "OpenAI Blog", "TechCrunch"])]
        self.draft = dict(insight="首句。第二句。", items=[
            dict(id=0, title="产业变动", category="industry", section="头条", signal="影响", detail="详情"),
            dict(id=1, title="模型发布", category="ai-models", section="头条", signal="观察", detail="事实")])
        Path("pool").write_text("\n".join(map(json.dumps, self.rows)))

    def run_editor(self, responses):
        with patch.dict(os.environ, {"AI_DAILY_POOL":"pool", "DEEPSEEK_API_KEY":"mock", "DEEPSEEK_MODEL":""}), \
             patch.object(daily, "api", side_effect=[dict(choices=[dict(message=dict(content=c))])
                                                      for c in responses]) as api:
            out = daily.generate(self.day)
            self.assertEqual(api.call_count, len(responses))
            payload = api.call_args.args[2]
            self.assertEqual(payload["model"], "deepseek-flash")
            self.assertIn("有关事件", payload["messages"][1]["content"])
            return out

    def test_full_pool_and_official_demotion(self):
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        items = list(map(json.loads, Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertEqual([x["selected"] for x in items], [True,True,False])
        self.assertEqual(items[1]["grade"], "A")

    def test_one_repair(self):
        self.run_editor(["{}", json.dumps(self.draft)])

    def test_highlight_requires_evidence(self):
        event = dict(id="abc", status="active", updated_date="2026-12-10", title="产业变动", reason="待追踪")
        daily.HIGHLIGHTS.write_text(json.dumps([event]))
        quote = "产业变动公告正式发布，公布完整日期和地点"
        self.draft["update"] = dict(id=0, event="abc", quote=quote, reason="产业变动公告正式发布。观察后续落实。")
        items = {0: dict(selected=True, source="The Verge", title="产业变动")}
        daily.update_events(self.day, items, self.draft, self.rows)
        self.assertEqual(json.loads(daily.HIGHLIGHTS.read_text()), [event])
        self.rows[0]["summary"] = quote
        daily.update_events(self.day, items, self.draft, self.rows)
        self.assertEqual(json.loads(daily.HIGHLIGHTS.read_text())[0]["updated_date"], str(self.day))

    def test_duplicate(self):
        self.draft["items"][1]["title"] = "产业变动"
        with self.assertRaises(ValueError):
            daily.validate(self.rows, self.draft)


if __name__ == "__main__":
    unittest.main()
