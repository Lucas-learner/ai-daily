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
        self.rows = [dict(url=f"https://{domain}/{i}", source=source, kind="rss",
                          title=f"Example headline {i}", publishedAt="2026-12-11T08:00:00Z")
                     for i, (source,domain) in enumerate([("The Verge","theverge.com"),("OpenAI Blog","openai.com"),("TechCrunch","techcrunch.com")])]
        self.draft = dict(insight="首句。第二句。", items=[
            dict(id=0, title="产业变动", category="industry", section="头条", role="报道",evidence="Example headline 0",signal="如果资源供应继续收紧，已经签约的云客户可能需要提前预订下一批设备，并承担机房尚未交付的等待成本。", detail="详情"),
            dict(id=1, title="模型发布", category="ai-models", section="头条", signal="企业需要比较相同质量要求下的调用成本和失败重试带来的额外开支。", detail="事实")])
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

    def test_combined_sources(self):
        self.draft["items"][0]["also"] = [2]
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        items = list(map(json.loads, Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertFalse(items[2]["selected"])
        self.assertEqual(items[0]["sources"][1]["url"],items[2]["url"])
        self.assertIn("[TechCrunch](https://techcrunch.com/2)",Path("reports/2026-12.md").read_text())

    def test_duplicate_evidence(self):
        self.draft["items"][0]["also"] = [1]
        with self.assertRaisesRegex(ValueError, "id=1 与 id=0"):
            daily.validate(self.rows,self.draft)

    def test_shared_roundup_is_archive_only(self):
        self.rows[2]["title"] = "IT早报 1213：甲公司；乙公司"
        for item in self.draft["items"]:
            item["also"] = [2]
        daily.consolidate(self.rows, self.draft)
        daily.validate(self.rows, self.draft)
        self.assertEqual([x["also"] for x in self.draft["items"]], [[], []])

    def test_primary_wins_over_cross_reference(self):
        first, second = self.draft["items"]
        first["also"], second["also"] = [1,2], [2]
        daily.consolidate(self.rows, self.draft)
        daily.validate(self.rows, self.draft)
        self.assertEqual((first["also"], second["also"]), ([], []))

    def test_merge_event_keeps_primary_and_pool(self):
        first = self.draft["items"][0]
        first.update(event="甲公司发布新模型", also=[0,2,2])
        self.draft["items"].insert(0,dict(first, id=2, section="核心动态", also=[0]))
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        rows = list(map(json.loads,Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertEqual(len(rows), 3)
        self.assertFalse(rows[0]["selected"])
        self.assertEqual(len(rows[1]["sources"]), 2)

    def test_one_repair(self):
        self.run_editor(["{}", json.dumps(self.draft)])

    def test_prior_release_does_not_hide_new_variant(self):
        Path("data/items/2026-12-11.jsonl").write_text(json.dumps(
            dict(title="OpenAI 开始推出 GPT-6.3 Astra，原生处理音频", selected=True)))
        keys = daily.recent_releases(self.day)
        self.assertIn(daily.release_key("OpenAI时隔24天发布GPT-6.3，CEO致歉"), keys)
        for title in ("发布 GPT-6.3 Mini", "推出 GPT-6.3 API", "GPT-6.3 降价", "发布 GPT-6.4"):
            self.assertNotIn(daily.release_key(title), keys)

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
