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
        self.jsonld = []
        self._in_jsonld = False
        self._in_title = False
        self._buf = []
        self.page_title = ""

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "meta":
            key = fields.get("property") or fields.get("name") or ""
            if key:
                self.tags[key.lower()] = (fields.get("content") or "").strip()
        elif tag == "script" and "ld+json" in (fields.get("type") or "").lower():
            self._in_jsonld = True
            self._buf = []
        elif tag == "title" and not self.page_title:
            self._in_title = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            raw = "".join(self._buf).strip()
            if raw:
                try:
                    self.jsonld.append(json.loads(raw))
                except ValueError:
                    pass
        elif tag == "title" and self._in_title:
            self._in_title = False
            self.page_title = " ".join("".join(self._buf).split())

    def handle_data(self, data):
        if self._in_jsonld or self._in_title:
            self._buf.append(data)


def _walk_jsonld(nodes):
    for node in nodes:
        if isinstance(node, list):
            yield from _walk_jsonld(node)
        elif isinstance(node, dict):
            yield node
            if isinstance(node.get("@graph"), list):
                yield from _walk_jsonld(node["@graph"])


def _jsonld_author(value):
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        return (value.get("name") or "").strip()
    if isinstance(value, list):
        names = [_jsonld_author(v) for v in value]
        return ", ".join(n for n in names if n)
    return ""


def allowed(url):
    p = urlsplit(url)
    return (p.scheme == "https" and p.port in (None,443) and evidence.eligible(url)
            and evidence.belongs(evidence.host(url),evidence.MEDIA_DOMAINS | evidence.OFFICIAL))


def extract(url, page, day):
    parser = Metadata()
    parser.feed(page)
    meta = parser.tags
    ld_title = ld_summary = ld_published = ld_author = ""
    for obj in _walk_jsonld(parser.jsonld):
        if not ld_title and isinstance(obj.get("headline"), str):
            ld_title = obj["headline"].strip()
        if not ld_summary and isinstance(obj.get("description"), str):
            ld_summary = obj["description"].strip()
        if not ld_published and isinstance(obj.get("datePublished"), str):
            ld_published = obj["datePublished"].strip()
        if not ld_author and obj.get("author"):
            ld_author = _jsonld_author(obj["author"])
    published = (meta.get("article:published_time") or meta.get("datepublished")
                 or meta.get("og:article:published_time") or ld_published)
    title = meta.get("og:title") or ld_title or parser.page_title
    summary = meta.get("og:description") or meta.get("description") or ld_summary
    author = meta.get("author") or meta.get("article:author") or ld_author
    host = evidence.host(url)
    if not author and evidence.belongs(host, evidence.OFFICIAL):
        author = host
    if not (allowed(url) and title and summary and author and editorial.in_window(day, published)):
        return None
    return dict(title=title[:250], url=url, source=host, author=author[:120],
                publishedAt=published, summary=summary[:900], kind="article")


def verify(url, day):
    # Direct first (bypass broken local proxy), then fall back to default proxy.
    # No redirects to unreviewed hosts, cookies, or provider credentials.
    base = ["curl", "-q", "-fsS", "--max-time", "9", "--max-filesize", "3000000", "--compressed",
            "-A", "ai-daily-verifier/2.0 (+https://aidaily.zhang.sarl/)"]
    for extra in (["--noproxy", "*"], []):
        try:
            html = subprocess.check_output(base + extra + ["--", url], timeout=11, stderr=subprocess.DEVNULL)
            return extract(url, html.decode("utf8", errors="replace"), day)
        except (OSError, subprocess.SubprocessError, ValueError):
            continue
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
