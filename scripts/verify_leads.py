"""Read original article metadata from known publishers, never an aggregator snippet."""
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

import editorial
import evidence


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            fields = dict(attrs)
            key = fields.get("property") or fields.get("name") or ""
            self.tags[key.lower()] = (fields.get("content") or "").strip()


def allowed(url):
    p = urlsplit(url)
    return (p.scheme == "https" and p.port in (None,443) and evidence.eligible(url)
            and evidence.belongs(evidence.host(url),evidence.MEDIA_DOMAINS | evidence.OFFICIAL))


def extract(url, page, day):
    parser = Metadata()
    parser.feed(page)
    meta = parser.tags
    published = meta.get("article:published_time") or meta.get("datepublished")
    title = meta.get("og:title")
    summary = meta.get("og:description") or meta.get("description")
    author = meta.get("author") or meta.get("article:author")
    if not (allowed(url) and title and summary and author and editorial.in_window(day,published)):
        return None
    return dict(title=title[:250],url=url,source=evidence.host(url),author=author[:120],
                publishedAt=published,summary=summary[:900],kind="article")


def verify(url, day):
    try:
        # No redirects to unreviewed hosts, cookies, or provider credentials.
        html = subprocess.check_output(["curl","-q","--noproxy","*","-fsS","--max-time","9",
                 "--max-filesize","3000000","--compressed","--",url],timeout=11)
        return extract(url,html.decode("utf8",errors="replace"),day)
    except (OSError,subprocess.SubprocessError,ValueError):
        return None


def main(day):
    path = Path("tmp/leads.jsonl")
    if not path.is_file():
        return
    urls = []
    for line in path.read_text().splitlines():
        try:
            url = json.loads(line)["url"]
            if allowed(url) and url not in urls:
                urls.append(url)
        except (ValueError,TypeError,KeyError,AttributeError):
            continue
    with ThreadPoolExecutor(max_workers=4) as pool:
        articles = list(filter(None,pool.map(lambda url:verify(url,day),urls[:8])))
    out = Path("tmp/extra.jsonl")
    out.with_suffix(".part").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in articles))
    out.with_suffix(".part").replace(out)
    print(f"核对原文 {min(8,len(urls))} 篇，通过 {len(articles)} 篇")


if __name__=="__main__":
    main(dt.date.fromisoformat(sys.argv[1]))
