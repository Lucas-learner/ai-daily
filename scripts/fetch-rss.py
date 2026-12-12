#!/usr/bin/env python3
"""抓取高信噪比固定源（RSS + Hugging Face Daily Papers）并做零 Token 降噪，输出 JSONL 候选池。

用法：
  python3 scripts/fetch-rss.py [--hours N] [--feeds PATH] [--all] [--no-dedup]

特性（全部在 Python 侧零 LLM Token 完成）：
1. 并发抓取 rss-feeds.txt 中的 20 个固定 RSS/Atom 源（先绕代理直连，失败自动降级代理）
2. 自动拉取 Hugging Face Daily Papers API 当日高赞论文 Top 8（补齐 paper 类候选）
3. 分层过滤：mode=ai 源全量放行；mode=general 泛科技源须命中 AI/芯片/机器人关键词才进池
4. 前置去重：自动剔除 aggregator-blacklist.txt 聚合站，以及最近 30 天 data/items/ 已入库 URL
5. 单源每日上限：避免泛科技源刷屏污染 LLM 上下文（general<=12，ai<=15）

输出：stdout 每行一条 JSON：{"title","url","source","publishedAt","kind"}
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
import email.utils
import json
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
    r"\bai\b|aigc|agi|llm|vlm|moe|rag|mcp|rlhf|sft|cot|lora|transformer|diffusion|"
    r"openai|chatgpt|gpt-?\d|sora|codex|anthropic|claude|deepmind|gemini|veo|imagen|"
    r"deepseek|深度求索|kimi|月之暗面|qwen|通义|千问|豆包|智谱|glm|minimax|阶跃|百川|混元|文心|盘古|昇腾|cann|"
    r"meta\s*ai|llama|mistral|xai|grok|perplexity|cursor|windsurf|copilot|midjourney|runway|suno|hugging\s*face|"
    r"nvidia|英伟达|黄仁勋|blackwell|rubin|hopper|cuda|tpu|npu|asic|xpu|hbm|gpu|算力|智算|数据中心|芯片|晶圆|光刻|台积电|博通|broadcom|amd|asml|"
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
    if p.query:
        kept = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
        p = p._replace(query=urlencode(kept))
    cleaned = urlunparse(p._replace(fragment=""))
    return cleaned[:-1] if cleaned.endswith("/") else cleaned


def is_blacklisted(url: str, blacklist: set[str]) -> bool:
    if not blacklist:
        return False
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in blacklist)


def fetch_bytes(url: str) -> bytes:
    """先绕代理直连，失败则走默认代理。"""
    base = ["curl", "-fsSL", "-m", str(TIMEOUT), "-A", UA]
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
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def text_of(el) -> str:
    return (el.text or "").strip() if el is not None else ""


def parse_feed(data: bytes) -> list[tuple[str, str, str, str]]:
    root = ET.fromstring(data)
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
            items.append((title, link, date, text_of(entry.find(f"{ATOM_NS}summary"))))
    else:
        for item in root.iter("item"):
            title = text_of(item.find("title"))
            link = text_of(item.find("link"))
            date = text_of(item.find("pubDate")) or text_of(
                item.find("{http://purl.org/dc/elements/1.1/}date")
            )
            items.append((title, link, date, text_of(item.find("description"))))
    return items


def fetch_one_rss(
    name: str, url: str, mode: str, cutoff: datetime | None
) -> tuple[str, list[dict], str | None]:
    try:
        entries = parse_feed(fetch_bytes(url))
    except Exception as e:
        return name, [], str(e)

    cap = CAP_GENERAL if mode == "general" else CAP_AI
    out: list[dict] = []
    filtered_noise = 0
    for title, link, date_raw, summary in entries:
        if not title or not link:
            continue
        dt = parse_date(date_raw)
        if cutoff and dt and dt < cutoff:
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
        if len(out) >= cap:
            break
    note = f"过滤非AI {filtered_noise} 条" if filtered_noise else ""
    return name, out, note or None


def fetch_hf_papers() -> tuple[str, list[dict], str | None]:
    """拉取 Hugging Face Daily Papers API，按社区 upvotes 取 Top N 论文。"""
    try:
        data = json.loads(fetch_bytes(HF_PAPERS_URL))
    except Exception as e:
        return "Hugging Face Daily Papers", [], str(e)

    if not isinstance(data, list):
        return "Hugging Face Daily Papers", [], "unexpected JSON format"

    ranked = []
    for item in data:
        paper = item.get("paper") or {}
        pid = paper.get("id") or ""
        title = (paper.get("title") or item.get("title") or "").strip()
        if not pid or not title:
            continue
        upvotes = int(paper.get("upvotes") or 0)
        pub = item.get("publishedAt") or paper.get("publishedAt")
        ranked.append((upvotes, title, f"https://huggingface.co/papers/{pid}", pub, paper.get("summary") or ""))

    ranked.sort(key=lambda x: x[0], reverse=True)
    out = [
        {
            "title": f"[Paper · {up}↑] {re.sub(r'\\s+', ' ', title)}",
            "url": url,
            "source": "Hugging Face Papers",
            "publishedAt": pub,
            "kind": "paper",
            "summary": summary[:900],
        }
        for up, title, url, pub, summary in ranked[:HF_PAPERS_TOP_N]
    ]
    return "Hugging Face Papers", out, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=25)
    ap.add_argument("--feeds", default=str(DEFAULT_FEEDS))
    ap.add_argument("--all", action="store_true", help="不按时间过滤")
    ap.add_argument("--no-dedup", action="store_true", help="跳过近 30 天历史 URL 去重")
    args = ap.parse_args()

    cutoff = None if args.all else datetime.now(timezone.utc) - timedelta(hours=args.hours)
    blacklist = load_blacklist()
    recent_urls = set() if args.no_dedup else load_recent_urls(30)
    feeds = load_feeds(Path(args.feeds))

    results: list[tuple[str, list[dict], str | None, bool]] = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {
            pool.submit(fetch_one_rss, name, url, mode, cutoff): (name, False)
            for name, url, mode in feeds
        }
        futs[pool.submit(fetch_hf_papers)] = ("Hugging Face Papers", True)

        for fut in as_completed(futs):
            label, is_paper = futs[fut]
            name, items, info = fut.result()
            results.append((name, items, info, is_paper))

    # 保持稳定输出顺序：先按 feeds 顺序，最后输出论文
    order = {name: i for i, (name, _, _) in enumerate(feeds)}
    results.sort(key=lambda r: (1 if r[3] else 0, order.get(r[0], 999)))

    seen = set(recent_urls)
    total = 0
    dedup_skipped = 0
    for name, items, info, _ in results:
        if not items and info and not info.startswith("过滤"):
            print(f"WARN: {name} 抓取失败: {info}", file=sys.stderr)
            continue
        kept = 0
        for row in items:
            norm = normalize_url(row["url"])
            if norm in seen or is_blacklisted(row["url"], blacklist):
                dedup_skipped += 1
                continue
            seen.add(norm)
            kept += 1
            total += 1
            print(json.dumps(row, ensure_ascii=False))
        extra = f"（{info}）" if info and info.startswith("过滤") else ""
        print(f"OK: {name} 候选 {kept} 条{extra}", file=sys.stderr)

    print(f"共 {total} 条候选（前置去重跳过 {dedup_skipped} 条）", file=sys.stderr)


if __name__ == "__main__":
    main()
