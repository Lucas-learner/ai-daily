"""Bound cron subprocesses and classify Kimi failures by this invocation's wire log."""
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def matching_logs(root, started, prompt):
    for file in root.glob("session_*/agents/main/wire.jsonl"):
        try:
            if file.stat().st_mtime < started:
                continue
            data = file.read_text(errors="replace")
        except OSError:
            continue
        if prompt not in data and json.dumps(prompt,ensure_ascii=False)[1:-1] not in data:
            continue
        yield data


def quota(root, started, prompt):
    for data in matching_logs(root, started, prompt):
        for line in data.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("time",0) >= started*1000 and (event.get("error") or {}).get("name")=="APIProviderQuotaExhaustedError":
                return True
    return False


def run(seconds, cmd, startup=None):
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
    if startup and seconds > 90:
        try:
            return child.wait(timeout=90)
        except subprocess.TimeoutExpired:
            if not startup():
                print("Kimi 90 秒内未记录本次请求，终止并切换备用", flush=True)
                stop()
            seconds -= 90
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
        from daily_stage import check
        try:
            check(Path.cwd(), args[0])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            sys.exit(str(exc))
        sys.exit(0)
    start=time.time()
    root=Path.home()/".kimi-code/sessions"
    def started():
        return any(data for p in root.glob("wd_ai-daily_*")
                   for data in matching_logs(p,start,args[3]))
    rc=run(int(args[0]),args[1:],started if mode=="kimi" else None)
    if rc and mode=="kimi":
        if any(quota(p,start,args[3]) for p in root.glob("wd_ai-daily_*")):
            sys.exit(78)
    sys.exit(rc)
