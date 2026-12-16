"""Daily discovery only. Never mix aggregator text with the evidence pool."""
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
import json
import re
import subprocess
import sys
from evidence import eligible, host, url_key

ENDPOINT = 'https://aihot.news/api/v1/agent/latest?limit=30'


def extract(text, day, known):
    end = datetime.combine(day, datetime.min.time(), timezone.utc)
    for block in re.split(r'(?m)^\d+\. \[', text)[1:]:
        link = re.search(r'(?m)^\s*原文：(https://[^\s<>]+)',block)
        canonical = re.search(r'\]\((https://aihot\.news/items/[\w-]+)\)',block)
        stamp = re.search(r'发布于 (\d\d-\d\d \d\d:\d\d)',block)
        if not (link and canonical and stamp):
            continue
        try:
            t = datetime.fromisoformat(f'{day.year}-{stamp[1]}+08:00')
            if t.month==12 and day.month==1:
                t=t.replace(year=day.year-1)
            url=link[1]
            domain=host(url)
            if not eligible(url) or '@' in url.split('/')[2]:
                continue
        except ValueError:
            continue
        if not end-timedelta(days=1)<=t<end or url_key(url) in known:
            continue
        if not re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}',domain):
            continue
        known.add(url_key(url))
        yield dict(via='AIHOT', canonical=canonical[1], url=url, reported_time=t.isoformat())


def main(day):
    dest = Path(f'tmp/leads-{day}.jsonl')
    if dest.exists():
        return
    pool = Path(f'tmp/pool-{day}.jsonl')
    known = {url_key(json.loads(x)['url']) for x in pool.read_text().splitlines()} if pool.exists() else set()
    raw = None
    for extra in (['--noproxy', '*'], []):
        try:
            raw = subprocess.check_output(
                ['curl', *extra, '--max-time', '12', '-fsS', '--compressed',
                 '-A', 'ai-daily/1.0 (+https://aidaily.zhang.sarl/)', ENDPOINT],
                text=True, stderr=subprocess.DEVNULL)
            break
        except subprocess.SubprocessError:
            continue
    if raw is None:
        raise RuntimeError('AIHOT 线索拉取失败')
    leads=list(extract(raw,day,known))
    dest.write_text(''.join(json.dumps(r)+'\n' for r in leads))
    print('AIHOT 原文待核线索',len(leads))


if __name__=='__main__':
    main(date.fromisoformat(sys.argv[1]))
