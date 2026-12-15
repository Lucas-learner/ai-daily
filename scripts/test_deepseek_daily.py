"""Offline regression tests for the shared editorial harness and backup editor."""
import datetime as dt
import json
import os
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch

import deepseek_daily as daily
import editorial
import verify_leads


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
            shutil.copy(root / helper, "scripts")
        Path("memory/ai-news-tracker.md").write_text(
            "# 历史\n" + "x" * 7000 + "\n## 2026-11-13\n| Example | 2026-11-13 | https://example.com | 有关事件 |\n")
        self.day = dt.date(2026, 12, 12)
        self.rows = [
            dict(url=f"https://{domain}/{i}", source=source, kind="rss",
                 title=f"Example headline {i}", publishedAt="2026-12-11T08:00:00Z")
            for i, (source, domain) in enumerate([
                ("The Verge", "theverge.com"),
                ("OpenAI Blog", "openai.com"),
                ("TechCrunch", "techcrunch.com"),
            ])
        ]
        self.draft = dict(
            reviews={
                "0": [26, 22, 18, 13, 9, "独立采编", "已落地执行，影响云厂商采购"],
                "1": [26, 22, 18, 13, 9, "官方原件", "官方正式发布新模型"],
                "2": [10, 10, 10, 10, 5, "独立采编", "次要更新，留档"],
            },
            insight="首句。第二句。",
            items=[
                dict(id=0, event="甲公司调整云供货框架", title="产业变动", category="industry",
                     evidence="Example headline 0",
                     signal="如果资源供应继续收紧，已经签约的云客户可能需要提前预订下一批设备，并承担机房尚未交付的等待成本。",
                     detail="详情"),
                dict(id=1, event="OpenAI 发布新模型", title="模型发布", category="ai-models",
                     signal="企业需要比较相同质量要求下的调用成本和失败重试带来的额外开支。",
                     detail="事实"),
            ],
            updates=[],
        )
        Path("pool").write_text("\n".join(map(json.dumps, self.rows)))

    def run_editor(self, responses):
        with patch.dict(os.environ, {"AI_DAILY_POOL": "pool", "DEEPSEEK_API_KEY": "mock", "DEEPSEEK_MODEL": ""}), \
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
        self.assertEqual([x["selected"] for x in items], [True, True, False])
        # Event 1 is S-grade by score (88), but official-only so demoted to 核心动态.
        self.assertEqual(items[0]["grade"], "S")
        self.assertEqual(items[0]["section"], "头条")
        self.assertEqual(items[1]["grade"], "S")
        self.assertEqual(items[1]["section"], "核心动态")
        self.assertEqual(items[2]["grade"], "C")

    def test_zero_headline_uses_today_focus(self):
        self.draft["reviews"]["0"] = [20, 18, 16, 12, 8, "独立采编", "重要产业信号但未达S级"]
        self.draft["reviews"]["1"] = [18, 15, 14, 10, 7, "官方原件", "常规产品更新"]
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        md = Path("reports/2026-12.md").read_text()
        self.assertNotIn("### 🔥 头条", md)
        self.assertIn("### 📌 今日重点", md)
        items = list(map(json.loads, Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertEqual(items[0]["grade"], "A")
        self.assertEqual(items[0]["section"], "核心动态")
        self.assertEqual(items[1]["grade"], "B")
        self.assertEqual(items[1]["section"], "其他要闻")

    def test_promote_english_original_over_chinese_relay(self):
        self.rows[0] = dict(
            url="https://www.ithome.com/1/041/068.htm", source="IT之家", kind="rss",
            title="据外媒报道，得州数据中心申请三分之二无客户",
            summary="据外媒报道，ERCOT 审计显示三分之二拟建项目无实际客户。",
            publishedAt="2026-12-11T08:00:00Z",
        )
        self.rows[2] = dict(
            url="https://www.tomshardware.com/tech-industry/data-centers/texas-audit",
            source="Tom's Hardware", kind="rss",
            title="Two-thirds of planned Texas data centers have no customers",
            summary="ERCOT Batch Zero review shows two-thirds of planned data centers have no customers.",
            publishedAt="2026-12-11T08:00:00Z",
        )
        Path("pool").write_text("\n".join(map(json.dumps, self.rows)))
        self.draft["reviews"]["0"] = [22, 18, 16, 12, 8, "转述", "中文转述得州电网审计"]
        self.draft["reviews"]["2"] = [22, 18, 16, 12, 8, "独立分析", "英文媒体分析ERCOT报告"]
        self.draft["items"] = [
            dict(id=0, also=[2], event="ERCOT 得州数据中心审计", title="得州电网审计",
                 category="industry", evidence="ERCOT Batch Zero review",
                 signal="直接影响公用事业与电网容量规划，检验后续批次重新分类比例与电价拍卖结果。",
                 detail="ERCOT 对首批拟建大型负荷项目审计。"),
        ]
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        md = Path("reports/2026-12.md").read_text()
        self.assertIn("[Tom's Hardware](https://www.tomshardware.com/tech-industry/data-centers/texas-audit) / [IT之家]", md)
        self.assertNotIn("据IT之家转述", md)

    def test_unconfirmed_rumor_capped_out_of_core(self):
        self.rows[0] = dict(
            url="https://techcrunch.com/2026/12/12/openai-reportedly-sees-slowdown/",
            source="TechCrunch", kind="rss",
            title="OpenAI reportedly sees major revenue slowdown",
            summary="OpenAI reportedly missed most of its revenue targets in November.",
            publishedAt="2026-12-11T08:00:00Z",
        )
        Path("pool").write_text("\n".join(map(json.dumps, self.rows)))
        self.draft["reviews"]["0"] = [22, 18, 12, 12, 8, "独立采编", "收入不及预期传闻"]
        self.draft["items"] = [
            dict(id=0, event="OpenAI 收入放缓传闻", title="OpenAI 收入不及预期",
                 category="industry", evidence="OpenAI reportedly sees",
                 signal="若属实将削弱IPO叙事，检验公司后续官方财务口径披露。",
                 detail="TechCrunch 援引消息称 OpenAI 11 月收入落空，尚未公开确认。"),
        ]
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        items = list(map(json.loads, Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertEqual(items[0]["role"], "转述")
        self.assertEqual(items[0]["section"], "其他要闻")

    def test_combined_sources(self):
        self.draft["items"][0]["also"] = [2]
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        items = list(map(json.loads, Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertFalse(items[2]["selected"])
        self.assertEqual(items[2]["related_to"], items[0]["url"])
        self.assertEqual(items[0]["sources"][1]["url"], items[2]["url"])
        self.assertIn("[TechCrunch](https://techcrunch.com/2)", Path("reports/2026-12.md").read_text())

    def test_duplicate_evidence(self):
        editorial.assess(self.rows, self.draft, {})
        self.draft["items"][0]["also"] = [1]
        with self.assertRaisesRegex(ValueError, "id=1 与 id=0"):
            daily.validate(self.rows, self.draft)

    def test_shared_roundup_is_archive_only(self):
        self.rows[2]["title"] = "IT早报 1213：甲公司；乙公司"
        for item in self.draft["items"]:
            item["also"] = [2]
        editorial.assess(self.rows, self.draft, {})
        daily.consolidate(self.rows, self.draft)
        daily.validate(self.rows, self.draft)
        self.assertEqual([x["also"] for x in self.draft["items"]], [[], []])

    def test_primary_wins_over_cross_reference(self):
        first, second = self.draft["items"]
        first["also"], second["also"] = [1, 2], [2]
        editorial.assess(self.rows, self.draft, {})
        daily.consolidate(self.rows, self.draft)
        daily.validate(self.rows, self.draft)
        self.assertEqual((first["also"], second["also"]), ([], []))

    def test_merge_event_keeps_primary_and_pool(self):
        first = self.draft["items"][0]
        first.update(event="甲公司发布新模型", also=[0, 2, 2])
        self.draft["reviews"]["2"] = [20, 18, 16, 12, 8, "独立采编", "同事件报道"]
        self.draft["items"].insert(0, dict(first, id=2, also=[0]))
        daily.install(self.day, self.run_editor([json.dumps(self.draft)]))
        rows = list(map(json.loads, Path("data/items/2026-12-12.jsonl").read_text().splitlines()))
        self.assertEqual(len(rows), 3)
        selected = [r for r in rows if r["selected"] and r["title"] == "产业变动"]
        self.assertEqual(len(selected), 1)
        self.assertEqual(len(selected[0]["sources"]), 2)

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
        self.draft["updates"] = [dict(action="update", id=0, event="abc", quote=quote, reason="产业变动公告正式发布。观察后续落实。")]
        items = {0: dict(selected=True, role="独立采编", url=self.rows[0]["url"], source="The Verge", title="产业变动")}
        daily.update_events(self.day, items, self.draft, self.rows)
        self.assertEqual(json.loads(daily.HIGHLIGHTS.read_text()), [event])
        self.rows[0]["summary"] = quote
        daily.update_events(self.day, items, self.draft, self.rows)
        self.assertEqual(json.loads(daily.HIGHLIGHTS.read_text())[0]["updated_date"], str(self.day))

    def test_duplicate(self):
        editorial.assess(self.rows, self.draft, {})
        self.draft["items"][1]["title"] = "产业变动"
        with self.assertRaises(ValueError):
            daily.validate(self.rows, self.draft)

    def test_verify_leads_extract_and_allowlist(self):
        html = (
            '<meta property="og:title" content="ERCOT audit"/>'
            '<meta property="og:description" content="Audit shows two thirds lack customers."/>'
            '<meta name="author" content="Jane Doe"/>'
            '<meta property="article:published_time" content="2026-12-11T12:00:00Z"/>'
        )
        ok = verify_leads.extract("https://www.tomshardware.com/news/ercot", html, self.day)
        self.assertIsNotNone(ok)
        self.assertEqual(ok["source"], "tomshardware.com")
        # Unknown domain rejected
        self.assertIsNone(verify_leads.extract("https://unknown-blog.example/post", html, self.day))

    def test_build_site_parses_official_note_headline(self):
        mod = runpy.run_path(str(Path(__file__).resolve().with_name("build-site.py")))
        block = (
            "*本期覆盖 11月20日 08:00 至 11月21日 08:00（北京时间）。*\n\n"
            "### 🔥 头条\n\n"
            "🔥 **某公司发布重大模型更新**（官方口径）\n\n"
            "- **来源**：[OpenAI](https://openai.com/news/x) | **时间**：11月21日\n\n"
            "详情内容。\n\n信号：信号分析。\n\n"
            "### 💡 今日洞察\n\n一句话总结。"
        )
        parsed = mod["parse_day_block"]("2026-11-21", "2026-11", block)
        self.assertEqual(len(parsed["headlines"]), 1)
        self.assertIn("某公司发布重大模型更新", parsed["headlines"][0]["title"])

    def test_consolidate_caps_also_at_three(self):
        extra_rows = [
            dict(url=f"https://example{i}.com/story", source=f"Media{i}", kind="rss",
                 title=f"Followup {i}", publishedAt="2026-12-11T08:00:00Z")
            for i in range(3, 7)
        ]
        self.rows.extend(extra_rows)
        for i in range(3, 7):
            self.draft["reviews"][str(i)] = [15, 10, 10, 8, 5, "转述", "同事件转述"]
        self.draft["items"] = [dict(self.draft["items"][0], also=[2, 3, 4, 5, 6])]
        editorial.assess(self.rows, self.draft, {})
        daily.consolidate(self.rows, self.draft)
        daily.validate(self.rows, self.draft)
        self.assertEqual(len(self.draft["items"][0]["also"]), 3)
        self.assertEqual(self.draft["items"][0]["also"][0], 2)

    def test_load_pool_ignores_same_day_items(self):
        Path(f"data/items/{self.day}.jsonl").write_text(
            "\n".join(json.dumps(dict(url=r["url"])) for r in self.rows) + "\n"
        )
        with patch.dict(os.environ, {"AI_DAILY_POOL": "pool"}):
            loaded = daily.load_pool(self.day)
        self.assertEqual(len(loaded), len(self.rows))


if __name__ == "__main__":
    unittest.main()
