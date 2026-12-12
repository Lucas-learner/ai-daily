"""Bound cron subprocesses and classify Kimi failures by this invocation's wire log."""
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def quota(root, started, prompt):
    for file in root.glob("session_*/agents/main/wire.jsonl"):
        if file.stat().st_mtime < started:
            continue
        data = file.read_text(errors="replace")
        if prompt not in data:
            continue
        for line in data.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("time",0) >= started*1000 and (event.get("error") or {}).get("name")=="APIProviderQuotaExhaustedError":
                return True
    return False


def run(seconds, cmd):
    child = subprocess.Popen(cmd,start_new_session=True)
    def stop(*_):
        for sig in (signal.SIGTERM,signal.SIGKILL):
            try:
                os.killpg(child.pid,sig)
            except PermissionError:
                child.send_signal(sig)
            except ProcessLookupError:
                break
            if sig == signal.SIGTERM:
                time.sleep(2)
        child.wait()
        sys.exit(124)
    signal.signal(signal.SIGTERM,stop)
    try:
        return child.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        print("超时，终止进程组",cmd[0],flush=True)
        stop()


if __name__=="__main__":
    mode,*args=sys.argv[1:]
    if mode=="lock":
        try:
            fcntl.flock(9,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit(75)
        sys.exit(0)
    if mode=="check":
        day=args[0]
        report=Path(f"reports/{day[:7]}.md").read_text()
        if report.count(f"## 【{day}】") != 1:
            sys.exit(1)
        block=report.split(f"## 【{day}】")[1].split("\n## 【")[0]
        entries=Path(f"data/items/{day}.jsonl").read_text().splitlines()
        selected=[json.loads(s) for s in entries if json.loads(s)["selected"]]
        ok=selected and all(s in block for s in ("### 🔥 头条","### 💡 今日洞察")) and all(a["url"] in block for a in selected)
        sys.exit(0 if ok and f"## {day}" in Path("memory/ai-news-tracker.md").read_text() else 1)
    start=time.time()
    rc=run(int(args[0]),args[1:])
    if rc and mode=="kimi":
        root=Path.home()/".kimi-code/sessions"
        if any(quota(p,start,args[3]) for p in root.glob("wd_ai-daily_*")):
            sys.exit(78)
    sys.exit(rc)
