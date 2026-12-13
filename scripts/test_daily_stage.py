import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import daily_stage as stage
import deploy_release as release


class StageTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parent.parent
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        for directory in ("scripts", "reports", "data/items", "memory", ".kimi-code"):
            Path(directory).mkdir(parents=True)
        Path("AGENTS.md").write_text("")
        self.day = "2026-12-12"
        self.report,self.items,*_ = stage.paths(self.day)
        self.report.write_text("# 月报\n## 【2026-12-11】\n之前的新闻\n")
        self.items.write_text("incomplete")
        stage.EVENTS.write_text("[]")
        stage.TRACK.write_text("# 追踪\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            stage.prepare(self.day)
        self.work = Path(out.getvalue().strip())
        self.assertFalse((self.work/self.items).exists())
        (self.work/self.items).write_text(json.dumps(dict(
            title="新闻",selected=True,publishedAt="2026-12-11",source="媒体",url="https://theverge.com/test")) + "\n" + json.dumps(dict(
            title="研究",selected=True,publishedAt="2026-12-11",source="论文",url="https://arxiv.org/abs/2601.12345")))
        (self.work/stage.TRACK).write_text("## 2026-12-12\n")
        (self.work/self.report).write_text(self.report.read_text().replace(
            "## 【2026-12-11】","## 【2026-12-12】\n### 🔥 头条\n**新闻**\n- **来源**：[媒体](https://theverge.com/test)\n详情\n信号：若集群交付延后，云客户在迁移时可能需要额外购买其他算力服务，应关注临时租约的时长、价格及运维成本。\n"
            "### 📌 核心动态\n**研究**\n- **来源**：[论文](https://arxiv.org/abs/2601.12345)\n内容\n信号：仍需要在不同任务难度和相同成本的前提下比较人工复核时间。\n### 💡 今日洞察\n## 【2026-12-11】"))

    def test_missing_date_blocks_promotion(self):
        p = self.work/self.items
        p.write_text(p.read_text().replace("publishedAt","unknownDate"))
        with self.assertRaisesRegex(ValueError,"原文发布日期"):
            stage.promote(self.day,self.work)
        self.assertEqual(self.items.read_text(),"incomplete")

    def test_history(self):
        p = self.work/self.report
        p.write_text(p.read_text().replace("## 【2026-12-11】",""))
        with self.assertRaises(ValueError):
            stage.promote(self.day,self.work)
        self.assertEqual(self.items.read_text(),"incomplete")

    def test_interrupted(self):
        with patch.object(stage,"recover",side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                stage.promote(self.day,self.work)
        shutil.copy(stage.PENDING/self.report,self.report)
        stage.recover()
        stage.check(Path.cwd(),self.day)
        self.assertFalse(stage.PENDING.exists())

    def test_concurrent_edit(self):
        self.report.write_text("其他编辑")
        with self.assertRaises(ValueError):
            stage.promote(self.day,self.work)
        self.assertEqual(self.report.read_text(),"其他编辑")

    @patch("deploy_release.signal.signal")
    @patch("deploy_release.signal.alarm")
    def test_broken_upload_does_not_take_release_lock(self, alarm, _signal):
        live = Path("site")
        (live/"data").mkdir(parents=True)
        with patch("deploy_release.sys.stdin") as stream:
            stream.buffer = io.BytesIO(b"truncated")
            with self.assertRaisesRegex(ValueError, "上传包校验失败"):
                release.main(live, "invalid", self.day)
        alarm.assert_called_with(0)
        self.assertEqual(list(live.iterdir()), [live/"data"])

    def test_deployment(self):
        live = Path("site")
        new = live/".stage/site"
        (live/"data").mkdir(parents=True)
        (live/"index.html").write_text("old")
        (new/"data/days").mkdir(parents=True)
        (new/"index.html").write_text(self.day)
        (new/"data/manifest.json").write_text(json.dumps(dict(latest_date=self.day)))
        (new/"data/days/2026-12.json").write_text(json.dumps(
            dict(days={self.day:dict(headlines=["头条"])})))
        with patch.object(release,"verify",side_effect=ValueError), patch("time.sleep"):
            with self.assertRaises(ValueError):
                release.publish(live,new,self.day,"digest")
        self.assertEqual((live/"index.html").read_text(),"old")
        self.assertFalse((live/"data/manifest.json").exists())
        with patch.object(release,"verify"):
            release.publish(live,new,self.day,"digest")
        self.assertEqual((live/".aidaily-previous/index.html").read_text(),"old")
        self.assertEqual((live/"index.html").read_text(),self.day)
