import datetime as dt
import evidence
import editorial
from collections import Counter
from difflib import SequenceMatcher
from urllib.parse import urlsplit
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.request
import urllib.error


def credential():
    if os.getenv("DEEPSEEK_API_KEY"):
        return os.environ["DEEPSEEK_API_KEY"]
    raw = subprocess.check_output([Path.home()/".opencode/bin/opencode", "auth", "export", "deepseek"], timeout=20)
    return next(a["value"]["key"] for a in json.loads(raw) if a["active"])


def api(key, endpoint, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request("https://api.deepseek.com/"+endpoint, data,
        {"Authorization": "Bearer "+key, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=150) as res:
                return json.load(res)
        except urllib.error.HTTPError as exc:
            if exc.code == 402:
                sys.exit("DeepSeek 余额不足，请充值（HTTP 402）")
            if exc.code < 500 and exc.code != 429 or attempt == 2:
                raise
        except OSError:
            if attempt == 2:
                raise
        time.sleep(3 ** (attempt+1))


CATEGORIES = {"industry", "ai-models", "ai-products", "tip", "paper"}


def check_balance(key):
    """Best-effort advisory only. Never delay or prevent writing a report."""
    try:
        threshold = float(os.getenv("DEEPSEEK_LOW_CNY") or "10")
        if threshold <= 0:
            return
        req = urllib.request.Request("https://api.deepseek.com/user/balance",
            headers={"Authorization":"Bearer "+key})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=5) as res:
            info = json.load(res)
        for row in info["balance_infos"]:
            if row["currency"]=="CNY" and float(row["total_balance"]) < threshold:
                Path("tmp").mkdir(exist_ok=True)
                Path("tmp/low-balance").touch()
    except (OSError, ValueError, KeyError, TypeError):
        print("DeepSeek 余额查询失败，继续生成日报")


def terms(text):
    return set(re.findall(r"[a-z][a-z0-9.]{2,}", text.lower())) | set(re.findall(r"(?=([\u4e00-\u9fff]{2}))", text))


def relevant_history(day, rows):
    # Search across the full window, weighting rarer terms above generic company names.
    start = str(day - dt.timedelta(days=30))
    records = []
    for line in Path("memory/ai-news-tracker.md").read_text().splitlines():
        fields = [v.strip() for v in line.strip("|").split("|")]
        if len(fields) == 4 and start <= fields[1] < str(day):
            text = f"{fields[1]} {fields[0][:65]} {fields[3][:65]}"
            records.append((text, terms(text)))
    freq = Counter(t for _, words in records for t in words)
    ranked = {}
    for row in rows:
        words = terms(row["title"])
        scores = [(sum(1/freq[t] for t in words & tokens), text) for text, tokens in records]
        for score, text in sorted(scores, reverse=True)[:2]:
            if score:
                ranked[text] = max(score, ranked.get(text, 0))
    return "\n".join(sorted(ranked, key=ranked.get, reverse=True))[:4700]


def event_key(item):
    return re.sub(r"\W", "", (item.get("event") or "").lower())


DIGEST = re.compile(r"^(?:IT早报|\d+点\d*氪|早报[丨｜：:]|新闻汇总|每日速览)", re.I)
RELEASE = re.compile(r"(?:发布|推出|上线|releases?\b|launches?\b)\s*"
                     r"([a-z][a-z0-9]*(?:[- ]+[a-z]+)*[- ]?\d+\.\d+(?:\.\d+)*[a-z]*)"
                     r"(?![\w.\-])", re.I | re.ASCII)


def release_key(title):
    match = RELEASE.search(title)
    if not match:
        return None
    # A new variant or a later API rollout can be a distinct event.
    suffix = title[match.end():].split("，")[0].split(",")[0]
    if re.search(r"\b(?:pro|mini|lite|max|ultra|api|preview|beta)\b|接口|降价|开源", suffix, re.I):
        return None
    return re.sub("[- ]", "", match[1].lower())


def recent_releases(day):
    keys = set()
    for offset in range(1, 31):
        file = Path("data/items") / f"{day-dt.timedelta(days=offset)}.jsonl"
        if file.exists():
            for row in map(json.loads, filter(str.strip, file.read_text().splitlines())):
                if row.get("selected") and (key := release_key(row["title"])):
                    keys.add(key)
    return keys


def consolidate(rows, draft):
    """Merge explicit duplicate events before validation. Keep every pool row."""
    owners = {}
    rank = {"头条":0, "核心动态":1, "其他要闻":2}
    for a in sorted(draft["items"], key=lambda x: rank.get(x.get("section"), 3)):
        if a.get("section") not in rank:
            continue
        i = int(a["id"])
        ids = a.get("also", [])
        if not isinstance(ids, list):
            raise ValueError(f"第{i}条 also 须为数组")
        if not 0 <= i < len(rows):
            raise ValueError(f"候选序号 {i} 越界")
        if DIGEST.search(rows[i]["title"]):
            a["section"] = "未选"
            continue
        extra = []
        for j in map(int, ids):
            if not 0 <= j < len(rows):
                raise ValueError(f"第{i}条佐证编号 {j} 越界")
            if j != i and j not in extra and not DIGEST.search(rows[j]["title"]):
                extra.append(j)
        a["also"] = extra[:3] if a["section"] != "其他要闻" else []
        key = event_key(a)
        if not key:
            a["event"] = a["title"]
            continue
        main = owners.setdefault(key, a)
        if main is a:
            continue
        if main["section"] != "其他要闻":
            combined = [*main["also"], i, *a["also"]]
            main["also"] = list(dict.fromkeys(j for j in combined if j != int(main["id"])))[:3]
        a["section"] = "未选"
        print(f"合并同一事件 id={i} 至 id={main['id']}", flush=True)

    # Primary sources take precedence. Ambiguous secondary links remain in the
    # archive, without attributing them to an arbitrary event.
    selected = [a for a in draft["items"] if a.get("section") in rank]
    primary = {int(a["id"]) for a in selected}
    counts = Counter(j for a in selected for j in a["also"])
    for a in selected:
        for j in a["also"][:]:
            if j in primary or counts[j] > 1:
                print(f"移除冲突佐证 id={a['id']} also={j}", flush=True)
                a["also"].remove(j)


def validate(rows, draft):
    seen, titles, sections = set(), [], set()
    used, event_keys = {}, {}
    for a in draft["items"]:
        i = int(a["id"])
        if not 0 <= i < len(rows) or i in seen:
            raise ValueError(f"候选序号 {i} 越界或重复")
        seen.add(i)
        sec = a.get("section", "未选")
        if sec == "未选":
            continue
        if sec not in {"头条","核心动态","其他要闻"} or a["category"] not in CATEGORIES:
            raise ValueError(f"第{i}条分类或栏目无效")
        r = rows[i]
        refs = evidence.references(rows,a)
        keys = {evidence.url_key(v["url"]) for v in refs}
        event = event_key(a) or re.sub(r"\W", "", a["title"].lower())
        if event in event_keys:
            raise ValueError(f"id={i} 与 id={event_keys[event]} 事件重复，请合并并仅保留一个精选")
        if len(keys) != len(refs):
            raise ValueError(f"id={i} 内部来源重复，请去除 also 中重复链接")
        for key in keys:
            if key in used:
                raise ValueError(f"id={i} 与 id={used[key]} 重复引用 {key}，同一事件只选一条，另一条改未选；不同事件删除重复 also")
            used[key] = i
        event_keys[event] = i
        if sec == "头条" and (not evidence.reporting(r["url"], r["source"]+" "+r["title"]) or r["kind"] == "paper"):
            sec = a["section"] = "核心动态"
        if sec == "头条":
            quote = a.get("evidence","").strip()
            raw = r["title"]+" "+(r.get("summary") or "")[:500]
            if len(quote)<12 or quote not in raw or a.get("role") not in editorial.INDEPENDENT:
                raise ValueError(f"id={i} 证据无效。检查所有头条，须为独立媒体原始报道，role=独立采编或独立分析，evidence 逐字摘取标题或摘要至少12字符")
        sections.add(sec)
        title = re.sub(r"\W", "", clean(a["title"]).lower())
        if not title or any(SequenceMatcher(None, title, old).ratio() >= .86 for old in titles):
            raise ValueError(f"第{i}条标题重复或为空")
        titles.append(title)
        clean(a["signal"])
        if sec != "其他要闻":
            evidence.check_signal(a["signal"],a["title"],clean(a["detail"]),sec=="头条")
    if not sections:
        raise ValueError("没有合格精选，不得为凑数提升评级")
    if not re.match(r"^[^。]{1,59}。", clean(draft["insight"])):
        raise ValueError("洞察首句须在60字内以句号结束")


def valid_url(url):
    try:
        return (urlsplit(url).hostname and re.fullmatch(r'https?://[^\s<>"|\\]+', url)
                and url.count("(") == url.count(")"))
    except ValueError:
        return False


HIGHLIGHTS = Path("data/ongoing-highlights.json")


def recent_events(day):
    if not HIGHLIGHTS.exists():
        return {}
    start = str(day - dt.timedelta(days=7))
    return {e["id"]: e for e in json.loads(HIGHLIGHTS.read_text())
            if e.get("status") == "active" and start <= e["updated_date"] < str(day)}


def update_events(day, items, draft, rows):
    proposals = draft.get("updates") or []
    if not isinstance(proposals,list) or not proposals:
        return
    events = json.loads(HIGHLIGHTS.read_text()) if HIGHLIGHTS.exists() else []
    existing = {e["id"]:e for e in events}
    changed = set()
    for proposal in proposals:
        try:
            action, key = proposal["action"], proposal["event"]
            i = int(proposal["id"])
            record, row = items[i], rows[i]
            quote, reason = proposal["quote"].strip(), clean(proposal["reason"])
            authoritative_media = (
                record["role"] == "转述"
                and record.get("grade") in ("S", "A")
                and evidence.reporting(row["url"], row["title"])
                and not evidence.belongs(evidence.host(row["url"]), editorial.CN_MEDIA)
            )
            role_ok = record["role"] in editorial.INDEPENDENT | {"官方原件"} or authoritative_media
            if key in changed or not re.fullmatch(r"[a-z0-9-]{3,90}", key):
                print(f"SKIP ongoing update {key!r}: 重复或 id 格式无效", flush=True)
                continue
            if not record["selected"] or not role_ok:
                print(f"SKIP ongoing update {key}: 关联条目未入选或信源角色不符 ({record.get('role')})", flush=True)
                continue
            if len(quote) < 12 or quote not in (row.get("summary") or "")[:500]:
                print(f"SKIP ongoing update {key}: quote 未在主来源摘要中逐字匹配", flush=True)
                continue
            if not 2 <= reason.count("。") <= 3 or len(reason) > 160 or "\n" in reason:
                print(f"SKIP ongoing update {key}: reason 须 2–3 句且不超过 160 字（当前 {len(reason)} 字 / {reason.count('。')} 句）", flush=True)
                continue
            if record["role"] == "官方原件" and not re.search(
                    r"财报|监管|公告|法案|生效|判决|裁定|禁令|filing|quarterly|regulation|court|order", row["title"] + " " + quote, re.I):
                print(f"SKIP ongoing update {key}: 官方原件非公告/监管/财报类文件", flush=True)
                continue
            if action == "add" and key not in existing:
                title = clean(proposal["title"])
                if not terms(record["title"]) & terms(title + reason):
                    print(f"SKIP ongoing add {key}: 标题/分析与主条目无词汇交集", flush=True)
                    continue
                active = [e for e in events if e["status"] == "active" and
                          (day - dt.date.fromisoformat(e["updated_date"])).days < 7]
                if len(active) >= 4 or any(e["title"] == title for e in active):
                    print(f"SKIP ongoing add {key}: 已达 4 条上限或标题重复", flush=True)
                    continue
                event = dict(id=key, title=title, first_date=str(day))
                events.append(event)
                existing[key] = event
            elif action in ("update", "close") and key in existing:
                event = existing[key]
                if event["status"] != "active" or event["reason"] == reason:
                    print(f"SKIP ongoing {action} {key}: 事件未处于 active 或无实质改写", flush=True)
                    continue
                if not terms(record["title"]) & terms(event["title"] + event["reason"]):
                    print(f"SKIP ongoing {action} {key}: 与原事件线无词汇交集", flush=True)
                    continue
            else:
                print(f"SKIP ongoing {action} {key}: 动作与现有事件状态不匹配", flush=True)
                continue
            event.update(reason=reason, updated_date=str(day), report_date=str(day),
                         status="closed" if action == "close" else "active", source_url=record["url"])
            changed.add(key)
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            print(f"SKIP ongoing update: 字段异常 ({exc})", flush=True)
            continue
    if changed:
        HIGHLIGHTS.write_text(json.dumps(events, ensure_ascii=False, indent=2) + "\n")


def load_pool(day):
    pool = os.getenv("AI_DAILY_POOL")
    raw = Path(pool).read_bytes() if pool else subprocess.check_output(
        [sys.executable, "scripts/fetch-rss.py", "--day", str(day)], timeout=120)
    extra = Path("tmp/extra.jsonl")
    if extra.exists():
        raw += b"\n"+extra.read_bytes()
    rows = [r for r in map(json.loads,filter(bytes.strip,raw.splitlines()))
            if editorial.in_window(day,r.get("publishedAt"))
            and valid_url(r["url"]) and evidence.eligible(r["url"])]
    known = set()
    for f in Path("data/items").glob("*.jsonl"):
        if f.stem == str(day):
            continue
        for line in f.read_text().splitlines():
            if line.strip():
                known.add(evidence.url_key(json.loads(line)["url"]))
    unique = []
    for r in rows:
        url = evidence.url_key(r["url"])
        if url not in known:
            known.add(url)
            unique.append(r)
    rows = unique
    if not rows:
        sys.exit("窗口内无有效候选")
    return rows


def prepare_editor(day):
    rows = load_pool(day)
    history = relevant_history(day,rows)
    events = recent_events(day)
    prior = recent_releases(day)
    excluded = {}
    for i,r in enumerate(rows):
        if DIGEST.search(r["title"]):
            excluded[i] = "新闻合集，仅归档"
        elif release_key(r["title"]) in prior:
            excluded[i] = "过去30天已报同版本发布"
    materials = {i:[r["source"],r["title"],(r.get("summary") or "")[:500],r["publishedAt"],evidence.host(r["url"])]
                 for i,r in enumerate(rows) if i not in excluded}
    prompt = editorial.PROMPT+"\n候选编号可能不连续，禁止重排编号。"
    content = "历史："+history+"\n持续关注："+json.dumps(events,ensure_ascii=False)+"\n候选："+json.dumps(materials,ensure_ascii=False)
    return rows,excluded,prompt,content


def process(day,rows,excluded,draft):
    editorial.assess(rows,draft,excluded)
    consolidate(rows,draft)
    editorial.finalize(rows,draft)
    validate(rows,draft)
    Path("tmp").mkdir(exist_ok=True)
    out = Path("tmp")/str(day)
    out.with_suffix(".json").write_text(json.dumps([rows,draft],ensure_ascii=False))
    return out


def generate(day):
    rows,excluded,prompt,materials = prepare_editor(day)
    payload = dict(model=os.getenv("DEEPSEEK_MODEL") or "deepseek-flash", thinking={"type":"disabled"}, max_tokens=16000,
        response_format={"type":"json_object"}, messages=[dict(role="system",content=prompt),
        dict(role="user",content=materials)])
    key = credential()
    if __name__ == "__main__":
        check_balance(key)
    for attempt in range(2):
        result = api(key, "chat/completions", payload)
        print(f"DeepSeek {day} model={payload['model']} attempt={attempt+1} "
              f"usage={json.dumps(result.get('usage', {}))}", flush=True)
        content = result["choices"][0]["message"]["content"]
        try:
            return process(day,rows,excluded,json.loads(content))
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            print(f"第 {attempt+1} 次校验失败：{exc}", flush=True)
            Path("tmp").mkdir(exist_ok=True)
            Path(f"tmp/{day}-rejected-{attempt+1}.json").write_text(content or "{}")
            if attempt:
                sys.exit(f"DeepSeek 修复后校验仍失败：{exc}")
            payload["messages"].extend([
                dict(role="assistant", content=content or "{}"),
                dict(role="user", content=f"仅修复校验问题（{exc}），返回完整 JSON，其他内容保留。")
            ])

def clean(s):
    if not s.strip() or re.search(r'https?://|[<>\[\]]|^\s*#',s,re.M):
        raise ValueError("稿件字段无效")
    return s.strip().replace("|","、").replace("**","")


def category(row, label):
    """Fallback for unselected records omitted by the editor."""
    if row["kind"] == "paper":
        return "paper"
    if isinstance(label, str) and label in CATEGORIES:
        return label
    title = row["title"].lower()
    if re.search(r"论文|研究团队|arxiv|benchmark|researchers", title):
        return "paper"
    if re.search(r"融资|估值|财报|监管|出口|ipo|funding|raises", title):
        return "industry"
    if re.search(r"教程|上手|入门|how to|guide", title):
        return "tip"
    if re.search(r"模型|language model|llm|gpt-\d", title):
        return "ai-models"
    if re.search(r"上线|客户端|应用|app\b|assistant|agent", title):
        return "ai-products"
    return "industry"


def format_insight(raw):
    text = clean(raw)
    if "\n" not in text:
        m = re.match(r"^([^。]{1,59}。)\s*(.+)$", text)
        if m:
            return f"{m.group(1)}\n\n{m.group(2)}"
    return text


def format_emoji(raw, fallback):
    s = (raw or "").strip()
    if s and len(s) <= 4 and not re.search(r"[\sA-Za-z0-9*_#<>[\]()]", s):
        return s
    return fallback


def format_brief(entry):
    if isinstance(entry.get("brief"), str) and entry["brief"].strip():
        return clean(entry["brief"])
    detail = clean(entry["detail"]) if (entry.get("detail") or "").strip() else ""
    signal = clean(entry["signal"]) if (entry.get("signal") or "").strip() else ""
    if not detail:
        return signal
    if not signal or signal in detail:
        return detail
    if detail in signal:
        return signal
    sep = "" if detail[-1] in "。！？；" else "。"
    return f"{detail}{sep}{signal}"


def install(day,out):
    rows,draft = json.loads(out.with_suffix(".json").read_text())
    validate(rows, draft)
    sections = {"头条":[],"核心动态":[],"其他要闻":[]}
    items = {}
    tracker = Path("memory/ai-news-tracker.md")
    head,*blocks = re.split(r"^## (?=\d{4}-\d{2}-\d{2}\s*$)", tracker.read_text(), flags=re.M)
    lines = [f"{day}", "| 话题关键词 | 首次报道日期 | 来源 URL | 简要描述 |","|---|---|---|---|"]
    prev = day-dt.timedelta(days=1)
    body = [f"*本期覆盖 {prev.month}月{prev.day}日 08:00 至 {day.month}月{day.day}日 08:00（北京时间）。*"]
    # The editor can select records, but cannot silently remove candidates.
    indexed = {int(a["id"]): a for a in draft["items"]}
    for i, r in enumerate(rows):
        indexed.setdefault(i, {})
    for i, a in indexed.items():
        r = rows[i]
        sec = a.get("section")
        chosen = sec in sections
        title = clean(a["title"]) if chosen else r["title"]
        url = r["url"]
        items[i] = dict(title=title,url=url,source=r["source"],selected=chosen,
            publishedAt=r["publishedAt"],
            category=category(r, a.get("category")),
            **draft["ratings"][str(i)])
        if not chosen:
            continue
        items[i].update(section=sec,event=a["event"],evidence=a.get("evidence",""))
        refs = evidence.references(rows,a)
        if sec != "其他要闻":
            items[i]["sources"] = refs
        signal = clean(a["signal"])
        detail_clean = clean(a["detail"]) if (a.get("detail") or "").strip() else signal
        tracker_topic = clean(a.get("event") or title)[:55]
        tracker_desc = re.sub(r"\s+", " ", detail_clean)[:95]
        lines.append(f"| {tracker_topic} | {day} | {url} | {tracker_desc} |")
        if sec == "其他要闻":
            entry = f"- **[{title}]({url})**：{format_brief(a)}"
        else:
            icon = format_emoji(a.get("emoji"), "🔥" if sec=="头条" else "📌")
            published = dt.datetime.fromisoformat(r["publishedAt"].replace("Z","+00:00")).astimezone(dt.timezone(dt.timedelta(hours=8)))
            sources = " / ".join("[{}]({})".format(v["source"], v["url"]) for v in refs)
            entry = f"{icon} **{title}**\n\n- **来源**：{sources} | **时间**：{published.month}月{published.day}日\n\n{detail_clean}\n\n信号：{signal}"
        sections[sec].append(entry)
    editorial.check_records(day,list(items.values()))
    for icon, (name, entries) in zip("🔥📌📎",sections.items()):
        if not entries:
            continue
        if not sections["头条"] and name == "核心动态":
            name = "今日重点"
        body += [f"### {icon} {name}", ("\n" if name=="其他要闻" else "\n\n---\n\n").join(entries)]
    body += ["### 💡 今日洞察", format_insight(draft["insight"])]
    out.with_suffix(".md").write_text("\n\n".join(body)+"\n")
    out.with_suffix(".jsonl").write_text("".join(json.dumps(a,ensure_ascii=False)+"\n" for a in items.values()))
    report = Path(f"reports/{str(day)[:7]}.md")
    target = Path(f"data/items/{day}.jsonl")
    if target.exists() or report.exists() and f"## 【{day}】" in report.read_text():
        sys.exit("已有当日数据，停止覆盖")
    subprocess.run(["scripts/add-daily-items.sh",str(day),out.with_suffix(".jsonl")],check=True)
    kept = {json.loads(s)["url"] for s in target.read_text().splitlines()}
    if kept != {a["url"] for a in items.values()}:
        target.unlink()
        sys.exit("完整候选池未通过校验")
    subprocess.run(["scripts/add-daily-entry.sh",str(day),out.with_suffix(".md")],check=True)
    cutoff = str(day-dt.timedelta(days=29))
    tracker.write_text(head+"## "+"\n".join(lines)+"\n\n"+"".join("## "+b for b in blocks if cutoff<=b[:10] and b[:10]!=str(day)))
    update_events(day, items, draft, rows)


if __name__=="__main__":
    day = dt.date.fromisoformat(sys.argv[1])
    mode = sys.argv[2] if len(sys.argv)>2 else "api"
    if mode=="api":
        install(day,generate(day))
    elif mode in ("brief","render"):
        rows,excluded,prompt,content = prepare_editor(day)
        if mode=="brief":
            Path("tmp/editor-brief.txt").write_text(prompt+"\n"+content)
        else:
            draft = json.loads(Path("tmp/editor.json").read_text())
            install(day,process(day,rows,excluded,draft))
    else:
        sys.exit("未知编辑模式")
