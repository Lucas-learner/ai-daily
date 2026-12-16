"""Keep discoveries separate from citations and group coverage by event, not URL."""
import json
import re
from collections import Counter
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode

BLACKLIST = {s.strip() for s in Path(__file__).with_name("aggregator-blacklist.txt").read_text().splitlines()
             if s.strip() and not s.startswith("#")}
OFFICIAL = set(("openai.com anthropic.com claude.com deepmind.google blog.google google.com aws.amazon.com "
                "microsoft.com github.blog nvidia.com apple.com cloudflare.com huggingface.co arxiv.org "
                "ftc.gov nist.gov sec.gov europa.eu gov.uk whitehouse.gov congress.gov "
                "deepseek.com kimi.com qwen.ai meta.com ai.meta.com x.ai mistral.ai "
                "alibaba.com alibabacloud.com baidu.com tencent.com huawei.com "
                "tsmc.com amd.com intel.com broadcom.com oracle.com").split())
MEDIA_DOMAINS = set(("theverge.com techcrunch.com qbitai.com leiphone.com 36kr.com ithome.com infoq.cn "
                     "infoq.com arstechnica.com technologyreview.com semianalysis.com spectrum.ieee.org "
                     "eetimes.com tomshardware.com reuters.com bloomberg.com ft.com wsj.com nature.com "
                     "science.org theinformation.com caixin.com cnbc.com wired.com nytimes.com theguardian.com "
                     "apnews.com bbc.com politico.com scmp.com semafor.com theregister.com venturebeat.com "
                     "axios.com forbes.com economist.com siliconangle.com the-decoder.com").split())
RELAY = re.compile(r"转载|据(?:路透|彭博|华尔街日报|金融时报)|转引|编译|援引|据外媒|综合报道|早报|新闻汇总|press release|syndicated",re.I)


def host(url):
    return (urlsplit(url).hostname or "").lower().rstrip(".").removeprefix("www.")


def belongs(domain, names):
    return any(domain == n or domain.endswith("."+n) for n in names)


def url_key(url):
    p = urlsplit(url.strip())
    query = urlencode(sorted(
        (k, v) for k, v in parse_qsl(p.query)
        if not k.lower().startswith("utm_")
        and k.lower() not in ("fbclid", "gclid")
        and not (k.lower() == "f" and v.lower() == "rss")
    ))
    return host(url)+p.path.rstrip("/")+("?"+query if query else "")


def eligible(url):
    p = urlsplit(url)
    return (p.scheme in ("http","https") and host(url) and not p.username and p.path.strip("/")
            and not belongs(host(url), BLACKLIST) and not re.search(r'[\s<>|\\]',url))


def family(url):
    h = host(url)
    for group in (("anthropic.com","claude.com"),("google.com","blog.google","deepmind.google"),
                  ("microsoft.com","github.blog"),("arxiv.org","huggingface.co"),("infoq.com","infoq.cn")):
        if belongs(h,group):
            return group[0]
    return next((n for n in MEDIA_DOMAINS | OFFICIAL if belongs(h,{n})),h)


def reporting(url, label):
    return bool(eligible(url) and belongs(host(url),MEDIA_DOMAINS) and not RELAY.search(label))


def check_signal(signal, title, detail, headline):
    clean = lambda s: re.sub(r"[^\w]+","",s.lower())
    s = clean(signal)
    if len(s)<(45 if headline else 25) or any(
            s in clean(t) or SequenceMatcher(None,s,clean(t)).ratio()>.83 for t in (title,detail)):
        raise ValueError("信号过短或复述正文，补充具体受影响对象、影响机制或验证条件")
    if re.search(r"必将|注定|毫无疑问|铁定|必然导致",signal):
        raise ValueError("信号中存在过度确定的推断")


def primary_links(row):
    # HF's paper identifier is the arXiv identifier, not a second independent paper.
    hit=re.fullmatch(r'https://huggingface\.co/papers/(\d{4}\.\d{4,5})(?:v\d+)?/?',row["url"])
    if hit:
        return [dict(source="arXiv",url="https://arxiv.org/abs/"+hit[1])]
    return []


def references(rows, entry):
    """Only allow additional sources by ID in the same pool. No model-generated URLs."""
    i=int(entry["id"])
    ids=entry.get("also",[])
    if not isinstance(ids,list) or len(ids)>3:
        raise ValueError("also 须为不超过三个候选编号的数组")
    chosen=[i]+[int(v) for v in ids]
    if len(set(chosen))!=len(chosen) or any(not 0<=v<len(rows) for v in chosen):
        raise ValueError("佐证编号重复或越界")
    refs=[]
    for j in chosen:
        r=rows[j]
        if not eligible(r["url"]):
            raise ValueError("来源不可引用")
        refs.extend(primary_links(r))
        refs.append(dict(source=r["source"],url=r["url"]))
    return refs


def gate(day, body):
    """Check actual Markdown for both writers, before promotion to live files."""
    import runpy
    parser=runpy.run_path(str(Path(__file__).with_name("build-site.py")))
    parsed=parser["parse_day_block"](day,day[:7],body)
    if not any(parsed[k] for k in ("headlines","core","briefs")):
        raise ValueError("缺可解析的精选事件")
    seen=set()
    groups=[]
    for url in re.findall(r'\]\(([^)]+)',body):
        if not eligible(url):
            raise ValueError("正文出现无效或聚合链接 "+url[:90])
    for group in ("headlines","core","briefs"):
        for card in parsed[group]:
            refs=card["sources"]
            headline=group=="headlines"
            if not refs or not all(eligible(r["url"]) for r in refs):
                raise ValueError("缺少有效原文 "+card["title"])
            if headline and not any(reporting(r["url"],r["name"]) for r in refs):
                raise ValueError("头条缺少可识别的独立媒体报道 "+card["title"])
            keys={url_key(r["url"]) for r in refs}
            if seen & keys or len(keys)!=len(refs):
                raise ValueError("同一报道重复引用，请按事件合并")
            seen.update(keys)
            groups.append([dict(source=r["name"],url=r["url"]) for r in refs])
            if group != "briefs":
                check_signal(card["signal_html"],card["title"],card["body_html"],headline)
            if headline and len({family(r["url"]) for r in refs})<2:
                print("WARN: 头条仅一组来源，不能视为交叉验证",card["title"])

    return groups


def attach_sources(path, groups):
    rows = [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
    for row in rows:
        if belongs(host(row["url"]), BLACKLIST):
            raise ValueError("候选含聚合站链接 "+row["url"])
        if row["selected"]:
            try:
                date.fromisoformat(str(row.get("publishedAt"))[:10])
            except ValueError as exc:
                raise ValueError("精选缺少有效的原文发布日期 "+row["url"]) from exc
    selected = {url_key(r["url"]): r for r in rows if r["selected"]}
    if len(selected) != sum(r["selected"] for r in rows):
        raise ValueError("精选存在重复链接，请合并同一进展")
    for refs in groups:
        matches = [selected[url_key(r["url"])] for r in refs if url_key(r["url"]) in selected]
        if len(matches) != 1:
            raise ValueError("每个精选事件必须对应一个精选主链接 "+refs[0]["url"])
        matches[0]["sources"] = refs
    path.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))


def audit(root=Path(".")):
    files=sorted((root/"data/items").glob("20*.jsonl"))[-30:]
    counts=Counter(host(r["url"]) for f in files for r in map(json.loads,f.read_text().splitlines()) if r["selected"])
    total=sum(counts.values())
    if not total:
        return
    top=counts.most_common(3)
    print("最近30期精选主域名",total,top)
    if top[0][1]>.2*total or sum(n for _,n in top)>.5*total:
        print("WARN: 主域名集中，单域超过20%或前三超过50%，优先查找独立原文")


if __name__=="__main__":
    audit()
