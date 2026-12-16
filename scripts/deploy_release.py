"""Run on the server via SSH. Keep the public directory intact until verification."""
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time


def exchange(left, right):
    # Exchange even non-empty directories in one filesystem operation.
    libc = ctypes.CDLL(None, use_errno=True)
    a, b = os.fsencode(left), os.fsencode(right)
    if sys.platform == "darwin":
        rc = libc.renamex_np(a, b, 2)  # RENAME_SWAP
    else:
        rc = libc.renameat2(-100, a, -100, b, 2)  # AT_FDCWD, RENAME_EXCHANGE
    if rc:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def verify(live, date, digest):
    # Check public responses, including the data loaded separately by the JS client.
    for path in ("", "data/manifest.json", f"data/days/{date[:7]}.json"):
        url = f"https://aidaily.zhang.sarl/{path}?release={digest}"
        content = subprocess.check_output([
            "curl", "-fsS", "--max-time", "10", "--noproxy", "*", url
        ])
        if not path:
            if date.encode() not in content:
                raise ValueError("首页日期与新版本不符")
        elif content != (live / path).read_bytes():
            raise ValueError(f"线上数据与新版本不符: {path}")


def publish(live, stage, date, digest):
    previous = live / ".aidaily-previous"
    if previous.is_symlink() or (previous.exists() and not previous.is_dir()):
        raise ValueError("备份目录类型异常")
    names = ("data", "index.html")
    for root in (stage, live):
        if any((root/name).is_symlink() for name in names) or not (
                (root/"index.html").is_file() and (root/"data").is_dir()):
            raise ValueError("站点结构异常")
    manifest = json.loads((stage / "data/manifest.json").read_bytes())
    days = json.loads((stage / f"data/days/{date[:7]}.json").read_bytes())["days"]
    if (manifest["latest_date"] != date or not any(days[date].get(k) for k in ("headlines","core","briefs"))
            or date not in (stage / "index.html").read_text()):
        raise ValueError("待发布版本缺少当期日报或头条")
    # The deployment user owns the document root but cannot rename it.
    # Swap whole data directories first, then the HTML entry point.
    swapped = []
    try:
        for name in names:
            exchange(live/name, stage/name)
            swapped.append(name)
        try:
            verify(live, date, digest)
        except (ValueError, subprocess.CalledProcessError):
            time.sleep(2)
            verify(live, date, digest)
    except BaseException:
        for name in reversed(swapped):
            exchange(live/name, stage/name)
        print("线上检查未通过，已恢复上一版", file=sys.stderr)
        raise
    for extra in ("feed.xml", "sitemap.xml"):
        src = stage / extra
        if src.is_file() and not src.is_symlink():
            tmp_dst = live / f".{extra}.tmp"
            shutil.copyfile(src, tmp_dst)
            tmp_dst.replace(live / extra)
    if previous.exists():
        exchange(stage, previous)
    else:
        stage.rename(previous)


def interrupted(*_):
    raise SystemExit("SSH 中断")


def main(live, digest, date):
    signal.signal(signal.SIGHUP, interrupted)
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGALRM, interrupted)
    original = (live/"data").stat().st_ino
    # Uploads have private directories. A stalled connection must not hold the
    # publication lock while a retry is transferring a complete release.
    temp = Path(tempfile.mkdtemp(prefix=".aidaily-stage-", dir=live))
    archive = temp / "upload.tar.gz"
    stage = temp / "site"
    stage.mkdir()
    inode = None
    try:
        signal.alarm(270)
        try:
            with archive.open("wb") as output:
                shutil.copyfileobj(sys.stdin.buffer, output)
        finally:
            signal.alarm(0)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise ValueError("上传包校验失败")
        subprocess.run(["tar", "-xzf", archive, "-C", stage], check=True)
        with (live / ".aidaily-release.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit("另一次发布正在切换站点") from None
            if (live/"data").stat().st_ino != original:
                raise SystemExit("上传期间站点已更新，拒绝覆盖")
            inode = original
            publish(live, stage, date, digest)
    except BaseException:
        # Keep recovery data if rollback itself failed.
        if inode is None or (live/"data").stat().st_ino == inode:
            shutil.rmtree(temp)
        raise
    else:
        shutil.rmtree(temp)


if __name__ == "__main__":
    main(Path("/var/www/aidaily"), *sys.argv[1:])
