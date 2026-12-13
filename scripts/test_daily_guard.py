import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import daily_guard as guard


class GuardTests(unittest.TestCase):
    def test_quota_scoped_to_prompt_and_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wire = root / "session_test/agents/main/wire.jsonl"
            wire.parent.mkdir(parents=True)
            wire.write_text(json.dumps(dict(time=5000, prompt="测试",
                error=dict(name="APIProviderQuotaExhaustedError")), ensure_ascii=False))
            self.assertTrue(guard.quota(root, 4, "测试"))
            self.assertFalse(guard.quota(root, 6, "测试"))
            self.assertFalse(guard.quota(root, 4, "其他"))

    @patch("daily_guard.signal.signal")
    @patch("daily_guard.subprocess.Popen")
    def test_startup_deadline(self, popen, _signal):
        child = popen.return_value
        timeout = subprocess.TimeoutExpired("kimi", 90)
        child.wait.side_effect = [timeout, 0]
        self.assertEqual(guard.run(1200, ["kimi"], lambda: True), 0)
        child.wait.assert_called_with(timeout=1110)
        child.wait.side_effect = [timeout, 0]
        with patch("daily_guard.os.killpg", side_effect=ProcessLookupError), self.assertRaises(SystemExit) as exc:
            guard.run(1200, ["kimi"], lambda: False)
        self.assertEqual(exc.exception.code, 124)
