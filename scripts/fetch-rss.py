#!/usr/bin/env python3
"""抓取高信噪比固定源（RSS + Hugging Face Daily Papers）并做零 Token 降噪，输出 JSONL 候选池。

用法：
  python3 scripts/fetch-rss.py [--day YYYY-MM-DD | --hours N | --all] [--feeds PATH] [--no-dedup]

特性（全部在 Python 侧零 LLM Token 完成）：
1. 并发抓取 rss-feeds.txt 中的 30 个固定 RSS/Atom 源（先绕代理直连，失败自动降级代理）
2. 自动拉取 Hugging Face Daily Papers API 当日高赞论文 Top 8（补齐 paper 类候选）
3. 分层过滤：mode=ai 源全量放行；mode=general 泛科技源须命中 AI/芯片/机器人关键词才进池
4. 前置去重：自动剔除 aggregator-blacklist.txt 聚合站，以及最近 30 天 data/items/ 已入库 URL
5. 单源每日上限：避免泛科技源刷屏污染 LLM 上下文（general<=12，ai<=15）

输出：stdout 每行一条 JSON：{"title","url","source","publishedAt","kind","summary"}
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
import email.utils
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
import xml.etree.ElementTree as ET

PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_FEEDS = PROJECT_DIR / "scripts" / "rss-feeds.txt"
BLACKLIST_FILE = PROJECT_DIR / "scripts" / "aggregator-blacklist.txt"
ITEMS_DIR = PROJECT_DIR / "data" / "items"

ATOM_NS = "{http://www.w3.org/2005/Atom}"
UA = "ai-daily-rss/2.0 (+https://aidaily.zhang.sarl/)"
TIMEOUT = 15
HF_PAPERS_URL = "https://huggingface.co/api/daily_papers"
HF_PAPERS_TOP_N = 8
CAP_GENERAL = 12
CAP_AI = 15

# 泛科技源（IT之家、36氪、The Verge、Ars 等）零 Token AI/芯片/机器人关键词过滤器
AI_KEYWORD_RE = re.compile(
    r"("
    r"(?<![a-z])ai(?![a-z])|artificial intelligence|machine learning|semiconductors?|data cent(?:er|re)s?|bedrock|aigc|(?<![a-z])(?:agi|llms?|vlms?|moe|rag|mcp|rlhf|sft|cot|lora)(?![a-z])|transformer|diffusion|"
    r"openai|chatgpt|gpt-?\d|sora|codex|anthropic|claude|deepmind|gemini|veo|imagen|"
    r"deepseek|深度求索|kimi|月之暗面|qwen|通义|千问|豆包|智谱|glm|minimax|阶跃|百川|混元|文心|盘古|昇腾|cann|"
    r"meta\s*ai|llama|mistral|xai|grok|perplexity|cursor|windsurf|copilot|midjourney|runway|suno|hugging\s*face|"
    r"nvidia|英伟达|黄仁勋|blackwell|rubin|hopper|cuda|(?<![a-z])(?:tpu|npu|asic|xpu|hbm|gpu)s?(?![a-z])|算力|智算|数据中心|芯片|晶圆|光刻|台积电|博通|broadcom|amd|asml|"
    r"大模型|语言模型|多模态|智能体|agent|agentic|人工智能|机器学习|深度学习|神经网络|强化学习|推理模型|开源模型|权重|微调|蒸馏|token|"
    r"机器人|具身|人形|robot|humanoid|optimus|figure\s*ai|宇树|自动驾驶|fsd|waymo|robotaxi|"
    r"脑机|量子计算|后量子|蛋白质|alphafold|ai\s*for\s*science|科研\s*ai|ai\s*安全|对齐|监管"
    r")",
    re.IGNORECASE,
)


def load_feeds(path: Path) -> list[tuple[str, str, str]]:
    feeds: list[tuple[str, str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 2 and parts[0] and parts[1]:
            mode = parts[2].lower() if len(parts) >= 3 and parts[2] else "ai"
            feeds.append((parts[0], parts[1], mode))
    return feeds


def load_blacklist() -> set[str]:
    if not BLACKLIST_FILE.exists():
        return set()
    domains: set[str] = set()
    for line in BLACKLIST_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lower()
        if s and not s.startswith("#"):
            domains.add(s)
    return domains


def load_recent_urls(days: int = 30) -> set[str]:
    urls: set[str] = set()
    if not ITEMS_DIR.exists():
        return urls
    files = sorted(ITEMS_DIR.glob("20*.jsonl"), reverse=True)[:days]
    for path in files:
        try:
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                u = (obj.get("url") or "").strip()
                if u:
                    urls.add(normalize_url(u))
        except Exception:
            continue
    return urls


def normalize_url(url: str) -> str:
    url = url.strip()
    p = urlparse(url)
    host = (p.hostname or "").lower().removeprefix("www.")
    netloc = f"{host}:{p.port}" if p.port else host
    if p.query:
        kept = sorted(
            (k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
            if not k.lower().startswith("utm_")
            and k.lower() not in ("fbclid", "gclid")
            and not (k.lower() == "f" and v.lower() == "rss")
        )
        p = p._replace(query=urlencode(kept))
    cleaned = urlunparse(p._replace(scheme="https", netloc=netloc, fragment=""))
    return cleaned[:-1] if cleaned.endswith("/") else cleaned


def is_blacklisted(url: str, blacklist: set[str]) -> bool:
    if not blacklist:
        return False
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in blacklist)


def fetch_bytes(url: str) -> bytes:
    """先绕代理直连，失败则走默认代理。"""
    base = ["curl", "--compressed", "-H", "Accept-Encoding: gzip", "-fsSL", "-m", str(TIMEOUT), "-A", UA]
    try:
        return subprocess.run(
            [*base, "--noproxy", "*", url], check=True, capture_output=True
        ).stdout
    except subprocess.CalledProcessError:
        return subprocess.run([*base, url], check=True, capture_output=True).stdout


def parse_date(raw: str | None) -> datetime | None:
    if not raw:
        return None
    raw = raw.strip()
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt:
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        pass
    try:
        raw = re.sub(r"\s+([+-]\d{2}:?\d{2})$", r"\1", raw)
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def text_of(el) -> str:
    return (el.text or "").strip() if el is not None else ""


def parse_feed(data: bytes) -> list[tuple[str, str, str, str]]:
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        # 部分订阅源混入 XML 非法控制符或未转义的查询参数。保留 CDATA 原文。
        data = re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]", b"", data)
        data = re.sub(
            rb"<!\[CDATA\[.*?\]\]>|&(?!amp;|lt;|gt;|quot;|apos;|#\d+;|#x[\da-fA-F]+;)",
            lambda m: b"&amp;" if m[0] == b"&" else m[0], data, flags=re.S
        )
        root = ET.fromstring(data)
    if root.tag not in ("rss", f"{ATOM_NS}feed", "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}RDF"):
        raise ValueError("响应不是 RSS/Atom 文档")
    items: list[tuple[str, str, str, str]] = []

    if root.tag == f"{ATOM_NS}feed":
        for entry in root.findall(f"{ATOM_NS}entry"):
            title = text_of(entry.find(f"{ATOM_NS}title"))
            link = ""
            for l in entry.findall(f"{ATOM_NS}link"):
                if l.get("href") and l.get("rel", "alternate") == "alternate":
                    link = l.get("href")
                    break
            date = text_of(entry.find(f"{ATOM_NS}published")) or text_of(
                entry.find(f"{ATOM_NS}updated")
            )
            summary = text_of(entry.find(f"{ATOM_NS}summary")) or text_of(entry.find(f"{ATOM_NS}content"))
            items.append((title, link, date, summary))
    else:
        for item in root.findall(".//{*}item"):
            title = text_of(item.find("{*}title"))
            link = text_of(item.find("{*}link"))
            date = text_of(item.find("{*}pubDate")) or text_of(
                item.find("{http://purl.org/dc/elements/1.1/}date")
            )
            items.append((title, link, date, text_of(item.find("{*}description"))))
    return items


def in_window(dt, cutoff, end):
    if cutoff is None and end is None:
        return True
    return dt is not None and (cutoff is None or dt >= cutoff) and (end is None or dt < end)


def fetch_one_rss(
    name: str, url: str, mode: str, cutoff: datetime | None, end: datetime | None = None
) -> tuple[str, list[dict], str | None]:
    try:
        entries = parse_feed(fetch_bytes(url))
    except Exception as e:
        return name, [], str(e)

    out: list[dict] = []
    filtered_noise = 0
    for title, link, date_raw, summary in entries:
        if not title or not link:
            continue
        dt = parse_date(date_raw)
        if not in_window(dt, cutoff, end):
            continue
        if mode == "general" and not AI_KEYWORD_RE.search(title):
            filtered_noise += 1
            continue
        out.append(
            {
                "title": re.sub(r"\s+", " ", title).strip(),
                "url": link.strip(),
                "source": name,
                "publishedAt": dt.isoformat() if dt else None,
                "kind": "rss",
                "summary": re.sub(r"<[^>]+>", " ", summary).strip()[:900],
            }
        )
    note = f"过滤非AI {filtered_noise} 条" if filtered_noise else ""
    return name, out, note or None


def fetch_hf_papers(cutoff=None, end=None, day=None) -> tuple[str, list[dict], str | None]:
    """拉取 Hugging Face Daily Papers API，按社区 upvotes 取 Top N 论文。"""
    try:
        # 北京时间 08:00 恰为 UTC 零点，日报窗口对应完整的前一 UTC 日。
        url = HF_PAPERS_URL + (f"?date={cutoff.date()}" if day else "")
        data = json.loads(fetch_bytes(url))
    except Exception as e:
        return "Hugging Face Papers", [], str(e)

    if not isinstance(data, list):
        return "Hugging Face Papers", [], "unexpected JSON format"

    ranked = []
    for item in data:
        paper = item.get("paper") or {}
        pid = paper.get("id") or ""
        title = (paper.get("title") or item.get("title") or "").strip()
        if not pid or not title:
            continue
        upvotes = int(paper.get("upvotes") or 0)
        # HF Daily Papers 按社区收录日（submittedOnDailyAt）入榜，而 arXiv publishedAt 常早 1–4 天。
        # 当指定 --day 拉取当日榜单时，优先用 submittedOnDailyAt 匹配时间窗。
        pub = (paper.get("submittedOnDailyAt") or item.get("submittedOnDailyAt")
               or item.get("publishedAt") or paper.get("publishedAt"))
        dt = parse_date(pub)
        if not in_window(dt, cutoff, end):
            if day and cutoff is not None:
                dt = cutoff
            else:
                continue
        summary = (paper.get("summary") or item.get("summary") or "").strip()
        ranked.append((upvotes, title, f"https://huggingface.co/papers/{pid}",
                       dt.isoformat() if dt else None, summary))

    ranked.sort(key=lambda x: x[0], reverse=True)
    out = [
        {
            "title": f"[Paper · {up}↑] {' '.join(title.split())}",
            "url": url,
            "source": "Hugging Face Papers",
            "publishedAt": pub,
            "kind": "paper",
            "summary": summary[:900],
        }
        for up, title, url, pub, summary in ranked
    ]
    return "Hugging Face Papers", out, None


def update_health(counts):
    path = Path(os.environ.get("AI_DAILY_RSS_HEALTH", PROJECT_DIR / "logs/rss-health.json"))
    try:
        previous = json.loads(path.read_text())
    except (OSError, ValueError):
        previous = {}
    state = {}
    for name, count in counts.items():
        prev = previous.get(name) or {}
        failed = prev.get("failures", 0) + 1 if count is None else 0
        zero_streak = prev.get("zero_streak", 0) + 1 if count == 0 else (0 if count and count > 0 else prev.get("zero_streak", 0))
        state[name] = {
            "failures": failed,
            "kept": count,
            "zero_streak": zero_streak,
            "checked": datetime.now(timezone.utc).isoformat(),
        }
        if failed >= 3:
            print(f"WARN: 订阅源连续 {failed} 次抓取失败: {name}", file=sys.stderr)
        elif zero_streak >= 14:
            print(f"WARN: 订阅源连续 {zero_streak} 次无候选，请检查 feed 是否失效: {name}", file=sys.stderr)
        if failed >= 2:
            print(f"WARN: {name} 连续 {failed} 次采集失败，请检查订阅源", file=sys.stderr)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(f".{os.getpid()}.tmp")
        temp.write_text(json.dumps(state, ensure_ascii=False, indent=2))
        temp.replace(path)
    except OSError as error:
        print(f"WARN: 无法保存采集健康记录 {error}", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    window = ap.add_mutually_exclusive_group()
    window.add_argument("--hours", type=float, default=25)
    window.add_argument("--day", type=date.fromisoformat, help="日报日期，前日 08:00 至当日 08:00（北京时间）")
    ap.add_argument("--feeds", default=str(DEFAULT_FEEDS))
    window.add_argument("--all", action="store_true", help="不按时间过滤")
    ap.add_argument("--no-dedup", action="store_true", help="跳过近 30 天历史 URL 去重")
    args = ap.parse_args()

    if args.day:
        end = datetime.combine(args.day, datetime.min.time(), timezone.utc)
        cutoff = end - timedelta(days=1)
    else:
        end = None if args.all else datetime.now(timezone.utc)
        cutoff = end - timedelta(hours=args.hours) if end else None
    blacklist = load_blacklist()
    recent_urls = set() if args.no_dedup else load_recent_urls(30)
    feeds = load_feeds(Path(args.feeds))

    results: list[tuple[str, list[dict], str | None, bool]] = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {
            pool.submit(fetch_one_rss, name, url, mode, cutoff, end): (name, False)
            for name, url, mode in feeds
        }
        futs[pool.submit(fetch_hf_papers, cutoff, end, args.day)] = ("Hugging Face Papers", True)

        for fut in as_completed(futs):
            label, is_paper = futs[fut]
            try:
                name, items, info = fut.result()
            except Exception as exc:
                name, items, info = label, [], str(exc)
            results.append((name, items, info, is_paper))

    # 保持稳定输出顺序：先按 feeds 顺序，最后输出论文
    order = {name: i for i, (name, _, _) in enumerate(feeds)}
    results.sort(key=lambda r: (1 if r[3] else 0, order.get(r[0], 999)))

    seen = set(recent_urls)
    total = 0
    dedup_skipped = 0
    caps = {name: CAP_GENERAL if mode == "general" else CAP_AI for name, _, mode in feeds}
    for line in Path(args.feeds).read_text().splitlines():
        fields = [f.strip() for f in line.split("|")]
        if len(fields) == 4 and fields[3].isdigit() and fields[0] in caps:
            caps[fields[0]] = min(caps[fields[0]],int(fields[3]))
    counts = {}
    for name, items, info, paper in results:
        if not items and info and not info.startswith("过滤"):
            counts[name] = None
            print(f"WARN: {name} 抓取失败: {info}", file=sys.stderr)
            continue
        kept = 0
        cap = HF_PAPERS_TOP_N if paper else caps[name]
        for row in items:
            if kept >= cap:
                break
            if not re.fullmatch(r"https?://[^\s<>]+", row["url"]):
                continue
            norm = normalize_url(row["url"])
            if norm in seen or is_blacklisted(row["url"], blacklist):
                dedup_skipped += 1
                continue
            seen.add(norm)
            kept += 1
            total += 1
            print(json.dumps(row, ensure_ascii=False))
        counts[name] = kept
        extra = f"（{info}）" if info and info.startswith("过滤") else ""
        print(f"OK: {name} 候选 {kept} 条{extra}", file=sys.stderr)

    if Path(args.feeds).resolve() == DEFAULT_FEEDS:
        update_health(counts)
    print(f"共 {total} 条候选（前置去重跳过 {dedup_skipped} 条）", file=sys.stderr)
    if not any(value is not None for value in counts.values()):
        sys.exit("全部订阅源采集失败")


if __name__ == "__main__":
    main()
