"""Isolate agent writes. Validate before promotion and resume interrupted promotions."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

TRACK = Path("memory/ai-news-tracker.md")
EVENTS = Path("data/ongoing-highlights.json")
PENDING = Path(".daily-pending")
DATES = re.compile(r"^## 【(\d{4}-\d\d-\d\d)】[^\n]*", re.M)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def paths(day):
    last = dt.date.fromisoformat(day).replace(day=1) - dt.timedelta(days=1)
    return (Path(f"reports/{day[:7]}.md"), Path(f"data/items/{day}.jsonl"),
            TRACK, EVENTS, Path(f"reports/{last:%Y-%m}.md"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def blocks(text):
    headings = list(DATES.finditer(text))
    result = {}
    for i, match in enumerate(headings):
        date = match[1]
        require(date not in result, f"重复日期 {date}")
        end = headings[i+1].start() if i+1 < len(headings) else len(text)
        result[date] = text[match.start():end].rstrip()
    return result


def check(root, day):
    report, items, tracker, events, _ = [root/p for p in paths(day)]
    sections = blocks(report.read_text())
    require(next(iter(sections), None) == day, "最新日期不匹配")
    body = sections[day]
    headings = ("### 🔥 头条","### 📌 核心动态","### 📌 今日重点","### 📎 其他要闻")
    require(body.count("### 💡 今日洞察")==1 and any(h in body for h in headings)
            and all(body.count(h)<=1 for h in headings), "缺失或重复精选栏目或洞察")
    rows = [json.loads(line) for line in items.read_text().splitlines() if line.strip()]
    if any("scores" in r for r in rows):
        from editorial import check_records
        check_records(dt.date.fromisoformat(day),rows)
    urls = set()
    for row in rows:
        url = row["url"]
        require(isinstance(row.get("selected"), bool) and row.get("title") and row.get("source")
                and re.fullmatch(r"https?://[^\s<>]+",url), "无效条目")
        require(url.rstrip("/") not in urls, "当日链接重复")
        urls.add(url.rstrip("/"))
        if row["selected"]:
            require(f"]({url})" in body, "精选链接未出现在正文 "+url)
    require(any(r["selected"] for r in rows), "缺少精选")
    require(re.search(rf"^## {day}\s*$",tracker.read_text(),re.M), "缺少当日追踪记录")
    require(isinstance(json.loads(events.read_text()),list), "事件线格式异常")


def prepare(day):
    report, items, _, _, last = paths(day)
    Path("tmp").mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(dir="tmp",prefix="daily-")).resolve()/"ai-daily"
    work.mkdir()
    for folder in ("data","memory","reports","scripts",".kimi-code"):
        shutil.copytree(folder, work/folder, ignore=shutil.ignore_patterns(
            "*.html","config.sh","__pycache__","*.pyc","sync-to-server.sh","sync-to-github.sh","cron-run.sh"))
    (work/"tmp").mkdir()
    (work/"logs").mkdir()
    shutil.copy("AGENTS.md",work)
    for p in [work/"AGENTS.md", *work.glob(".kimi-code/skills/*/SKILL.md")]:
        p.write_text(p.read_text().replace(str(Path.cwd()),str(work)))
    (work/"scripts/sync-to-icloud.sh").write_text("#!/bin/bash\necho '校验通过后统一同步'\n")
    (work/"scripts/sync-to-icloud.sh").chmod(0o755)
    (work.parent/"base.json").write_text(json.dumps({str(p):digest(work/p) for p in paths(day)}))
    # Remove unfinished output only in this private copy.
    (work/items).unlink(missing_ok=True)
    for path, pattern in [(report,rf"^## 【{day}】.*?(?=^## 【|\Z)"),
                          (TRACK,rf"^## {day}\b.*?(?=^## |\Z)")]:
        p = work/path
        if p.exists():
            p.write_text(re.sub(pattern,"",p.read_text(),flags=re.M|re.S))
    print(work)


def recover():
    journal = PENDING/"manifest.json"
    if not journal.exists():
        return
    entries = json.loads(journal.read_text())
    for name, (old,new) in entries.items():
        path = Path(name)
        require(digest(path) in (old,new) and digest(PENDING/path)==new,
                f"提交期间出现其他修改，请核对 {path}")
    for name, (_,new) in entries.items():
        path = Path(name)
        if digest(path)!=new:
            tmp = path.with_suffix(path.suffix+".tmp")
            shutil.copyfile(PENDING/path,tmp)
            tmp.replace(path)
    journal.unlink()
    shutil.rmtree(PENDING)


def promote(day, work):
    check(work,day)
    from evidence import gate, attach_sources
    groups = gate(day,blocks((work/paths(day)[0]).read_text())[day])
    attach_sources(work/paths(day)[1], groups)
    base = json.loads((work.parent/"base.json").read_text())
    report, _, _, _, last = paths(day)
    for path in paths(day):
        require(digest(path)==base[str(path)], f"生产文件发生变化 {path}")
    for path in (report,last):
        before = path.read_text() if path.exists() else ""
        after = (work/path).read_text() if (work/path).exists() else ""
        if path == last:
            if before:
                if after != before:
                    from monthly_format import validate
                    validate(after[:-len(before)].partition("\n")[2],last.stem,before)
                require(after.endswith(before) and f"# {last.stem} 月度总结" in after,
                        "上月未归档或原文被修改")
            else:
                require(not after,"意外新增上月文件")
        else:
            old = blocks(before)
            old.pop(day,None)
            new = blocks(after)
            new.pop(day)
            require(old==new, "历史日报被修改，拒绝发布")
            if before:
                require(DATES.split(before)[0].strip()==DATES.split(after)[0].strip(),
                        "月报前言被修改")
    require(not (PENDING/"manifest.json").exists(),"有未完成的提交")
    entries = {}
    for path in paths(day):
        new = digest(work/path)
        if new != base[str(path)]:
            (PENDING/path).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(work/path,PENDING/path)
            entries[str(path)] = (base[str(path)],new)
    if entries:
        marker = PENDING/"manifest.tmp"
        marker.write_text(json.dumps(entries))
        marker.replace(PENDING/"manifest.json")
        recover()
    # Emit quality telemetry & trim heavy staging copies (keep tiny work/tmp for audit).
    try:
        rows = [json.loads(l) for l in (Path(paths(day)[1])).read_text().splitlines() if l.strip()]
        sel = [r for r in rows if r.get("selected")]
        h_cnt = sum(1 for r in sel if r.get("section") == "头条")
        c_cnt = sum(1 for r in sel if r.get("section") == "核心动态")
        b_cnt = sum(1 for r in sel if r.get("section") == "其他要闻")
        p_cnt = sum(1 for r in sel if r.get("category") == "paper")
        print(f"QUALITY {day}: pool={len(rows)} selected={len(sel)} (头条={h_cnt} 核心={c_cnt} 要闻={b_cnt} paper={p_cnt})", flush=True)
        if len(rows) >= 60 and h_cnt == 0:
            print(f"WARN {day}: 大候选池({len(rows)}条)产出 0 条头条，请抽检评级是否偏紧", flush=True)
        if p_cnt == 0 and any(r.get("category") == "paper" for r in rows):
            print(f"WARN {day}: 候选池含论文但精选 paper=0", flush=True)
    except (OSError, ValueError, KeyError):
        pass
    for heavy in ("data", "memory", "reports", "scripts", ".kimi-code"):
        shutil.rmtree(work / heavy, ignore_errors=True)


def archive(month):
    """Monthly fallback uses compact headlines and script-derived statistics."""
    from deepseek_daily import api, credential
    from monthly_format import GUIDE
    import os
    report = Path(f"reports/{month}.md").read_text()
    if f"# {month} 月度总结" in report:
        return
    stats = subprocess.check_output(["bash","scripts/query-items.sh","--month",month,"--stats"],text=True)
    stats = stats.split("按来源")[0]
    headlines = {}
    for day, body in blocks(report).items():
        titles = re.findall(r"^(?:[^\n*]{0,5})\*\*(.+?)\*\*[ \t]*$",body,re.M)
        insight = body.partition("### 💡 今日洞察")[2].strip().split("\n")[0]
        headlines[day] = {"标题":titles[:6], "当日研判":insight[:160]}
    prior = (dt.date.fromisoformat(month+"-01")-dt.timedelta(days=1)).strftime("%Y-%m")
    last = Path(f"reports/{prior}.md")
    context = ""
    if last.exists():
        previous = last.read_text().partition("# 📰")[0]
        context = previous[:450] + previous.partition("## 延续与变化")[2][:900]
    result = api(credential(),"chat/completions",dict(
        model=os.environ.get("DEEPSEEK_MODEL") or "deepseek-flash", max_tokens=6000,
        thinking={"type":"disabled"},messages=[
            dict(role="system",content=GUIDE),
            dict(role="user",content=f"上月背景：{context}\n本月统计：{stats}\n本月日报摘录：{json.dumps(headlines,ensure_ascii=False)}")]))
    print("DeepSeek 月度归档 usage", result.get("usage"))
    text = result["choices"][0]["message"]["content"]
    require(len(text)>150 and not re.search(r"^# |[<>]|https?://(?!aidaily\.zhang\.sarl/#day/)",text,re.M),"归档内容异常")
    draft = Path("tmp/month-summary.md")
    draft.write_text(text.strip()+"\n")
    subprocess.run(["bash","scripts/archive-month.sh",month,draft],check=True)


def audit(days=None):
    from evidence import url_key
    files = sorted(Path("data/items").glob("*.jsonl"))
    if days is not None:
        files = files[-days:]
    seen = set()
    problems = 0
    for path in files:
        day = path.stem
        report = Path(f"reports/{day[:7]}.md")
        body = blocks(report.read_text()).get(day, "") if report.exists() else ""
        if not body:
            print(day, "缺少日期标题")
            problems += 1
        for i, line in enumerate(path.read_text().splitlines(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            url = row["url"].strip()
            ukey = url_key(url)
            warnings = []
            if ukey in seen:
                warnings.append("历史重复")
            seen.add(ukey)
            if row["selected"] and url not in body:
                warnings.append("精选链接不匹配")
            if not row.get("publishedAt"):
                warnings.append("缺日期")
            if not row.get("category"):
                warnings.append("缺分类")
            if warnings:
                print(f"{path}:{i}", *warnings)
                problems += 1
    scope = f"最近{days}期" if days is not None else "全量"
    print(f"需核对（{scope}）", problems)
    return problems


if __name__=="__main__":
    mode,*args=sys.argv[1:]
    if mode=="recover":
        recover()
    elif mode=="prepare":
        prepare(*args)
    elif mode=="promote":
        promote(args[0],Path(args[1]))
    elif mode=="archive":
        archive(*args)
    elif mode=="audit":
        days = None
        if len(args) >= 2 and args[0] == "--days" and args[1].isdigit():
            days = int(args[1])
        sys.exit(int(bool(audit(days=days))))
    else:
        sys.exit("未知操作")
