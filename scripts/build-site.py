#!/Users/macmini/projects/skills/ai-daily/.venv/bin/python3
"""
构建 AI日报静态站点（dist/）：
- 解析 reports/YYYY-MM.md 为按月分片的 JSON（dist/data/days/YYYY-MM.json）
- 解析 data/items/YYYY-MM-DD.jsonl 为可检索资讯库（dist/data/items.json）
- 汇总 data/ongoing-highlights.json、月度总结与趋势统计到 dist/data/manifest.json
- 输出前端单页应用 dist/index.html（模板见 scripts/site_template.py）
"""

from __future__ import annotations

import collections
import glob
import html
import importlib.util
import json
import re
import shutil
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_DIR / "reports"
ITEMS_DIR = PROJECT_DIR / "data" / "items"
HIGHLIGHTS_FILE = PROJECT_DIR / "data" / "ongoing-highlights.json"
RSS_FEEDS_FILE = PROJECT_DIR / "scripts" / "rss-feeds.txt"
DIST_DIR = PROJECT_DIR / "dist"

sys.path.insert(0, str(Path(__file__).resolve().parent))


def get_markdown_module():
    venv_site = PROJECT_DIR / ".venv" / "lib"
    for p in venv_site.glob("python*/site-packages"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    if importlib.util.find_spec("markdown") is not None:
        import markdown
        return markdown
    return None


_MD_MOD = get_markdown_module()


def md_to_html(text: str) -> str:
    text = text.strip()
    if not text:
        return ""
    if _MD_MOD is not None:
        rendered = _MD_MOD.markdown(
            text,
            extensions=["tables", "fenced_code", "nl2br"],
        )
        # Ensure external links open in new tab safely
        rendered = re.sub(
            r'<a\s+href="(https?://[^"]+)"([^>]*)>',
            r'<a href="\1"\2 target="_blank" rel="noopener noreferrer">',
            rendered,
        )
        # Strip leading emojis inside headings so web typography stays clean
        rendered = re.sub(
            r'(<h[1-4][^>]*>)\s*[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f\u200d]+\s*',
            r'\1',
            rendered,
        )
        return rendered
    escaped = html.escape(text)
    return f"<p>{escaped.replace(chr(10), '<br>')}</p>"


def md_inline_to_html(text: str) -> str:
    rendered = md_to_html(text)
    if rendered.startswith("<p>") and rendered.endswith("</p>") and rendered.count("<p>") == 1:
        return rendered[3:-4]
    return rendered


# Regexes for structured modern reports
DATE_SPLIT_RE = re.compile(r"^## 【(\d{4}-\d{2}-\d{2})】[^\n]*$", re.MULTILINE)
SECTION_H3_RE = re.compile(r"^###\s+(.+)$", re.MULTILINE)
SOURCE_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
BOLD_TITLE_LINE_RE = re.compile(
    r"^(?:(?P<pre_emoji>[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]+)\s+)?"
    r"\*\*(?P<title>.+?)\*\*\s*(?P<note>（官方口径）)?\s*$"
)
LEADING_EMOJI_RE = re.compile(
    r"^(?P<emoji>[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]+(?:\u200d[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]+)*)\s+(?P<rest>.+)$"
)
SIGNAL_PREFIX_RE = re.compile(r"^(?:[-•]\s*)?(?:\*\*)?信号(?:\*\*)?[：:]\s*(.+)$")


def parse_source_line(line: str) -> tuple[list[dict[str, str]], str]:
    """Parse `- **来源**：[A](url) / [B](url) | **时间**：12月11日`."""
    sources: list[dict[str, str]] = []
    time_str = ""
    parts = re.split(r"\|\s*(?:\*\*)?时间(?:\*\*)?[：:]\s*", line, maxsplit=1)
    src_part = parts[0]
    if len(parts) > 1:
        time_str = parts[1].strip()
    for name, url in SOURCE_LINK_RE.findall(src_part):
        sources.append({"name": name.strip(), "url": url.strip()})
    if not sources:
        # Plain text fallback
        cleaned = re.sub(r"^(?:[-•]\s*)?(?:\*\*)?来源(?:\*\*)?[：:]\s*", "", src_part).strip()
        if cleaned:
            for token in re.split(r"\s*/\s*", cleaned):
                token = token.strip()
                if token:
                    sources.append({"name": token, "url": ""})
    return sources, time_str


def parse_story_cards(section_md: str) -> list[dict[str, Any]]:
    """Parse 🔥 头条 or 📌 核心动态 into structured story cards."""
    # Split on horizontal rules OR on new bold title lines
    lines = section_md.strip().splitlines()
    blocks: list[list[str]] = []
    cur: list[str] = []

    for raw in lines:
        stripped = raw.strip()
        if re.fullmatch(r"[-*]{3,}", stripped):
            if cur:
                blocks.append(cur)
                cur = []
            continue
        # Detect a new story title line when current block already has content
        m_title = BOLD_TITLE_LINE_RE.match(stripped)
        if m_title and not stripped.startswith(("- ", "• ")) and cur:
            # Check if cur already has a title
            has_title = any(BOLD_TITLE_LINE_RE.match(x.strip()) for x in cur if x.strip())
            if has_title:
                blocks.append(cur)
                cur = [raw]
                continue
        cur.append(raw)
    if cur:
        blocks.append(cur)

    stories: list[dict[str, Any]] = []
    for blk in blocks:
        non_empty = [l for l in blk if l.strip()]
        if not non_empty:
            continue

        title = ""
        emoji = ""
        sources: list[dict[str, str]] = []
        time_str = ""
        body_lines: list[str] = []
        signal_lines: list[str] = []

        idx = 0
        first = non_empty[0].strip()
        m_title = BOLD_TITLE_LINE_RE.match(first)
        if m_title:
            emoji = (m_title.group("pre_emoji") or "").strip()
            raw_title = m_title.group("title").strip() + (m_title.group("note") or "")
            if not emoji:
                em = LEADING_EMOJI_RE.match(raw_title)
                if em:
                    emoji = em.group("emoji")
                    raw_title = em.group("rest").strip()
            title = raw_title
            idx = 1
        elif first.startswith(("- **", "• **")):
            # Legacy bulleted headline
            m_b = re.match(r"^[-•]\s*\*\*(.+?)\*\*(.*)$", first)
            if m_b:
                raw_title = m_b.group(1).strip()
                em = LEADING_EMOJI_RE.match(raw_title)
                if em:
                    emoji = em.group("emoji")
                    raw_title = em.group("rest").strip()
                title = raw_title
                rest = m_b.group(2).strip(" -—：:")
                if rest:
                    body_lines.append(rest)
                idx = 1

        if not title:
            continue

        for raw in non_empty[idx:]:
            s = raw.strip()
            if re.match(r"^(?:[-•]\s*)?(?:\*\*)?来源(?:\*\*)?[：:]", s):
                sources, time_str = parse_source_line(s)
                continue
            m_sig = SIGNAL_PREFIX_RE.match(s)
            if m_sig:
                signal_lines.append(m_sig.group(1).strip())
                continue
            # Clean leading single bullet when older format used `- paragraph`
            if s.startswith("- ") and not s.startswith("- **"):
                body_lines.append(s[2:].strip())
            else:
                body_lines.append(s)

        body_text = "\n\n".join(body_lines)
        signal_text = " ".join(signal_lines)
        stories.append({
            "emoji": emoji,
            "title": title,
            "sources": sources,
            "time": time_str,
            "body_html": md_to_html(body_text),
            "signal_html": md_inline_to_html(signal_text) if signal_text else "",
        })

    return stories


def parse_briefs(section_md: str) -> list[dict[str, Any]]:
    """Parse 📎 其他要闻 bullet list."""
    briefs: list[dict[str, Any]] = []
    for raw in section_md.strip().splitlines():
        s = raw.strip()
        if not s or not re.match(r"^[-•*]\s+", s):
            continue
        item_md = re.sub(r"^[-•*]\s+", "", s)
        title = ""
        summary_md = item_md
        m = re.match(r"^\*\*(.+?)\*\*[：:\s—-]*(.*)$", item_md)
        if m:
            title = m.group(1).strip()
            summary_md = m.group(2).strip()
        sources = [{"name": n.strip(), "url": u.strip()} for n, u in SOURCE_LINK_RE.findall(item_md)]
        briefs.append({
            "title": title,
            "summary_html": md_inline_to_html(summary_md),
            "sources": sources,
            "raw_html": md_inline_to_html(item_md),
        })
    return briefs


def parse_insight(section_md: str) -> dict[str, str]:
    """Parse 💡 今日洞察 into TL;DR + body."""
    lines = [l.strip() for l in section_md.strip().splitlines() if l.strip()]
    if not lines:
        return {"tldr": "", "body_html": ""}
    first = lines[0]
    # Remove leading bullet or TL;DR label
    tldr_clean = re.sub(r"^(?:[-•]\s*)?(?:\*\*)?TL;?DR(?:\*\*)?[：:]\s*", "", first, flags=re.IGNORECASE)
    tldr_clean = re.sub(r"^\*\*(.+)\*\*$", r"\1", tldr_clean).strip()
    rest = "\n\n".join(lines[1:]) if len(lines) > 1 else ""
    # Fallback for single-paragraph insights: split first sentence (ending at 。) as TL;DR
    if not rest:
        m = re.match(r"^([^。]{1,80}。)\s*(.+)$", tldr_clean)
        if m:
            tldr_clean = m.group(1).strip()
            rest = m.group(2).strip()
    return {
        "tldr": tldr_clean,
        "body_html": md_to_html(rest) if rest else "",
    }


def parse_day_block(day_date: str, month: str, raw_block: str) -> dict[str, Any]:
    """Parse a single day's markdown block into structured fields with graceful fallback."""
    # Remove trailing separator ---
    clean_raw = re.sub(r"\n+---\s*$", "", raw_block.strip())
    full_md = f"## 【{day_date}】\n\n{clean_raw}\n"

    coverage = ""
    m_cov = re.search(r"^\*(本期覆盖[^*]+)\*\s*$", clean_raw, re.MULTILINE)
    if m_cov:
        coverage = m_cov.group(1).strip()

    # Split into ### sections
    matches = list(SECTION_H3_RE.finditer(clean_raw))
    headlines: list[dict[str, Any]] = []
    core: list[dict[str, Any]] = []
    briefs: list[dict[str, Any]] = []
    insight: dict[str, str] = {"tldr": "", "body_html": ""}

    recognized = 0
    for i, m in enumerate(matches):
        heading = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(clean_raw)
        sec_body = clean_raw[start:end].strip()

        if any(k in heading for k in ("头条", "Breaking")):
            headlines = parse_story_cards(sec_body)
            recognized += 1
        elif "核心动态" in heading or "今日重点" in heading:
            core = parse_story_cards(sec_body)
            recognized += 1
        elif "其他要闻" in heading or "速览" in heading:
            briefs = parse_briefs(sec_body)
            recognized += 1
        elif "今日洞察" in heading or "洞察" in heading:
            insight = parse_insight(sec_body)
            recognized += 1

    is_structured = recognized >= 2 and bool(headlines or core or briefs)
    return {
        "date": day_date,
        "month": month,
        "coverage": coverage,
        "structured": is_structured,
        "headlines": headlines if is_structured else [],
        "core": core if is_structured else [],
        "briefs": briefs if is_structured else [],
        "insight": insight if is_structured else {"tldr": "", "body_html": ""},
        "fallback_html": "" if is_structured else md_to_html(clean_raw),
        "raw_md": full_md,
    }


def extract_monthly_summary(md_text: str, month: str) -> dict[str, Any] | None:
    """Extract `# YYYY-MM 月度总结` block at top of archived monthly reports."""
    m = re.search(rf"^#\s+{re.escape(month)}\s+月度总结.*$", md_text, re.MULTILINE)
    if not m:
        return None
    start = m.start()
    first_day = DATE_SPLIT_RE.search(md_text, m.end())
    end = first_day.start() if first_day else len(md_text)
    summary_md = re.split(r"^# 📰 AI日报", md_text[start:end], maxsplit=1, flags=re.M)[0].strip()
    summary_md = re.sub(r"\n+---\s*$", "", summary_md).strip()
    # Strip the top H1 since UI renders its own header
    body_md = re.sub(r"^#\s+[^\n]+\n+", "", summary_md, count=1).strip()
    return {
        "month": month,
        "title": f"{month} 月度复盘",
        "html": md_to_html(body_md),
        "raw_md": summary_md,
    }


def load_all_items() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Load all data/items/YYYY-MM-DD.jsonl files."""
    all_items: list[dict[str, Any]] = []
    per_day: dict[str, dict[str, Any]] = {}
    seen_urls: set[str] = set()

    for path in sorted(ITEMS_DIR.glob("20*.jsonl"), reverse=True):
        day_date = path.stem
        day_stat = {
            "total": 0,
            "selected": 0,
            "s_count": 0,
            "a_count": 0,
            "categories": collections.Counter(),
        }
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                title = (obj.get("title") or "").strip()
                url = (obj.get("url") or "").strip()
                if not title:
                    continue
                source = (obj.get("source") or "未知来源").strip()
                cat = (obj.get("category") or "industry").strip()
                grade = (obj.get("grade") or "B").strip().upper()
                if grade not in ("S", "A", "B", "C"):
                    grade = "B"
                selected = bool(obj.get("selected", False))

                day_stat["total"] += 1
                if selected:
                    day_stat["selected"] += 1
                if grade == "S" and not obj.get("related_to"):
                    day_stat["s_count"] += 1
                elif grade == "A" and not obj.get("related_to"):
                    day_stat["a_count"] += 1
                day_stat["categories"][cat] += 1

                dedup_key = url or f"{day_date}:{title}"
                if dedup_key in seen_urls:
                    continue
                seen_urls.add(dedup_key)

                all_items.append({
                    "d": day_date,
                    "t": title,
                    "u": url,
                    "s": source,
                    "c": cat,
                    "g": grade,
                    "sel": 1 if selected else 0,
                    "score": obj.get("score"), "why": obj.get("reason",""),
                    "role": obj.get("role",""), "related": bool(obj.get("related_to")),
                })
        per_day[day_date] = {
            "total": day_stat["total"],
            "selected": day_stat["selected"],
            "s_count": day_stat["s_count"],
            "a_count": day_stat["a_count"],
            "categories": dict(day_stat["categories"]),
        }

    # Sort newest date first, then S > A > B > C, then selected first
    grade_rank = {"S": 0, "A": 1, "B": 2, "C": 3}
    all_items.sort(key=lambda x: (x["d"], -grade_rank.get(x["g"], 9), x["sel"]), reverse=True)
    return all_items, per_day


def load_highlights(latest_date: str, existing_dates: set[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Load active (<= 7 days) and past ongoing highlights."""
    if not HIGHLIGHTS_FILE.exists() or not latest_date:
        return [], []
    today = date.fromisoformat(latest_date)
    raw = json.loads(HIGHLIGHTS_FILE.read_text(encoding="utf-8"))
    active: list[dict[str, Any]] = []
    past: list[dict[str, Any]] = []

    for ev in raw:
        if not isinstance(ev, dict):
            continue
        first_d = ev.get("first_date", "")
        updated_d = ev.get("updated_date", "")
        report_d = ev.get("report_date", updated_d)
        try:
            first_dt = date.fromisoformat(first_d)
            updated_dt = date.fromisoformat(updated_d)
        except ValueError:
            continue
        span_days = max(1, (updated_dt - first_dt).days + 1)
        age_days = (today - updated_dt).days
        item = {
            "id": ev.get("id", ""),
            "title": ev.get("title", ""),
            "reason": (ev.get("reason") or "").strip(),
            "first_date": first_d,
            "updated_date": updated_d,
            "report_date": report_d if report_d in existing_dates else latest_date,
            "status": ev.get("status", "active"),
            "span_days": span_days,
            "age_days": age_days,
        }
        if item["status"] == "active" and 0 <= age_days < 7 and first_dt <= updated_dt <= today:
            active.append(item)
        else:
            past.append(item)

    active.sort(key=lambda x: x["updated_date"], reverse=True)
    past.sort(key=lambda x: x["updated_date"], reverse=True)
    return active[:4], past


def load_rss_feeds() -> dict[str, list[dict[str, str]]]:
    """Parse scripts/rss-feeds.txt into domestic / international groups."""
    groups: dict[str, list[dict[str, str]]] = {"domestic": [], "international": []}
    if not RSS_FEEDS_FILE.exists():
        return groups
    current = "domestic"
    for line in RSS_FEEDS_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            if "海外" in s or "一线实验室" in s:
                current = "international"
            elif "国内" in s:
                current = "domestic"
            continue
        if "|" in s:
            name, url = [p.strip() for p in s.split("|")[:2]]
            groups[current].append({"name": name, "url": url})
    return groups


def build_site(dist_dir: Path = DIST_DIR) -> dict[str, Any]:
    """Build complete static site into dist_dir."""
    data_dir = dist_dir / "data"
    days_dir = data_dir / "days"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    days_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load structured items pool
    all_items, per_day_items = load_all_items()

    # 2. Parse all monthly markdown reports
    md_files = sorted(
        [p for p in REPORTS_DIR.glob("20*.md") if not p.stem.endswith("-summary")],
        reverse=True,
    )
    all_dates: list[str] = []
    date_to_month: dict[str, str] = {}
    date_meta: dict[str, dict[str, Any]] = {}
    static_days = {}
    months_info: list[dict[str, Any]] = []
    summaries_list: list[dict[str, Any]] = []

    for md_path in md_files:
        ym = md_path.stem
        text = md_path.read_text(encoding="utf-8")
        monthly_summary = extract_monthly_summary(text, ym)
        if monthly_summary:
            summaries_list.append(monthly_summary)

        matches = list(DATE_SPLIT_RE.finditer(text))
        month_days: dict[str, Any] = {}
        month_dates: list[str] = []

        for i, m in enumerate(matches):
            day_date = m.group(1)
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            raw_block = text[start:end]
            parsed = parse_day_block(day_date, ym, raw_block)
            static_days[day_date] = parsed["raw_md"]
            if day_date in per_day_items:
                parsed["item_stats"] = per_day_items[day_date]
            else:
                parsed["item_stats"] = None
            month_days[day_date] = parsed
            month_dates.append(day_date)
            all_dates.append(day_date)
            date_to_month[day_date] = ym
            date_meta[day_date] = {
                "month": ym,
                "tldr": (parsed["insight"].get("tldr") or "")[:90],
                "headlines": len(parsed["headlines"]),
                "core": len(parsed["core"]),
                "briefs": len(parsed["briefs"]),
                "structured": parsed["structured"],
            }

        # Write monthly chunk JSON
        month_payload = {
            "month": ym,
            "dates": month_dates,
            "summary": monthly_summary,
            "days": month_days,
        }
        (days_dir / f"{ym}.json").write_text(
            json.dumps(month_payload, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        months_info.append({
            "month": ym,
            "days_count": len(month_dates),
            "has_summary": monthly_summary is not None,
            "dates": month_dates,
        })

    all_dates = sorted(set(all_dates), reverse=True)
    latest_date = all_dates[0] if all_dates else ""

    # 3. Ongoing highlights
    active_highlights, past_highlights = load_highlights(latest_date, set(all_dates))

    # 4. Compute reader-focused trend stats from items
    cat_counter = collections.Counter()
    grade_counter = collections.Counter()
    selected_count = 0
    for it in all_items:
        cat_counter[it["c"]] += 1
        if not it["related"]:
            grade_counter[it["g"]] += 1
        if it["sel"]:
            selected_count += 1

    # Hot entities / topics in the last 30 days (selected items)
    entity_patterns = [
        ("OpenAI", "OpenAI", r"openai|chatgpt|gpt-\d|sora|codex|奥特曼|altman"),
        ("英伟达", "英伟达", r"英伟达|nvidia|黄仁勋|blackwell|rubin|cuda"),
        ("Anthropic", "Anthropic", r"anthropic|claude"),
        ("Google", "Google", r"google|谷歌|gemini|deepmind|alphabet"),
        ("Meta", "Meta", r"\bmeta\b|llama|扎克伯格"),
        ("微软", "微软", r"微软|microsoft|copilot|azure"),
        ("亚马逊", "亚马逊", r"亚马逊|amazon|\baws\b|alexa"),
        ("苹果", "苹果", r"苹果|apple|siri"),
        ("华为 / 昇腾", "华为", r"华为|昇腾|huawei|ascend|鸿蒙"),
        ("DeepSeek", "DeepSeek", r"deepseek|深度求索"),
        ("xAI / SpaceX", "xAI", r"\bxai\b|grok|spacex|马斯克|musk|特斯拉|tesla"),
        ("字节 / 豆包", "字节", r"字节|豆包|bytedance|seedance"),
        ("阿里 / 通义", "阿里", r"阿里|通义|qwen|千问|alibaba"),
        ("博通 / 芯片链", "博通", r"博通|broadcom|台积电|tsmc|\bamd\b|intel|英特尔|asml"),
        ("月之暗面 / Kimi", "Kimi", r"月之暗面|moonshot|kimi"),
        ("Mistral", "Mistral", r"mistral"),
    ]
    cutoff_30 = (date.fromisoformat(latest_date) - timedelta(days=30)).isoformat() if latest_date else ""
    entity_counts = []
    for label, query_kw, pat in entity_patterns:
        rx = re.compile(pat, re.IGNORECASE)
        cnt = sum(
            1 for it in all_items
            if it["sel"] and it["d"] >= cutoff_30 and rx.search(it["t"])
        )
        if cnt > 0:
            entity_counts.append({"name": label, "query": query_kw, "count": cnt})
    entity_counts.sort(key=lambda x: x["count"], reverse=True)

    # Daily pulse for last 45 days that have items
    pulse_dates = sorted(per_day_items.keys())[-45:]
    daily_pulse = [
        {
            "date": d,
            "total": per_day_items[d]["total"],
            "selected": per_day_items[d]["selected"],
            "s": per_day_items[d]["s_count"],
            "a": per_day_items[d]["a_count"],
            "has_report": d in date_to_month,
        }
        for d in pulse_dates
    ]

    manifest = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "latest_date": latest_date,
        "latest_month": date_to_month.get(latest_date, ""),
        "dates": all_dates,
        "date_meta": date_meta,
        "months": months_info,
        "highlights": {
            "active": active_highlights,
            "past": past_highlights,
        },
        "summaries": [
            {"month": s["month"], "title": s["title"]}
            for s in summaries_list
        ],
        "stats": {
            "total_days": len(all_dates),
            "total_months": len(months_info),
            "total_items": len(all_items),
            "selected_items": selected_count,
            "unselected_items": len(all_items) - selected_count,
            "s_items": grade_counter.get("S", 0),
            "a_items": grade_counter.get("A", 0),
            "b_items": grade_counter.get("B", 0),
            "c_items": grade_counter.get("C", 0),
            "categories": dict(cat_counter.most_common()),
            "grades": dict(grade_counter.most_common()),
            "hot_entities": entity_counts[:10],
            "daily_pulse": daily_pulse,
        },
    }

    (data_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (data_dir / "summaries.json").write_text(
        json.dumps(
            {s["month"]: {"month": s["month"], "title": s["title"], "html": s["html"]} for s in summaries_list},
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    (data_dir / "items.json").write_text(
        json.dumps(all_items, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 5. Render index.html from site_template
    try:
        import site_template
        html_content = site_template.render_index_html(manifest)
        if latest_date:
            # Keep the newest issue readable even when JS or JSON requests are blocked.
            import html as escape_module
            for day, raw in static_days.items():
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                    continue
                body = md_to_html(raw)
                if day == latest_date:
                    html_content = html_content.replace(
                        '<div class="empty-state">正在加载最新日报…</div>',
                        '<article style="line-height:1.85;overflow-wrap:anywhere">' + body + '</article>')
                page_desc = html.escape((date_meta.get(day, {}).get("tldr") or f"AI日报 {day} 每日行业信号与洞察")[:160])
                page = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width, initial-scale=1">'
                        '<meta http-equiv="Content-Security-Policy" content="script-src &apos;none&apos;">'
                        f'<meta name="description" content="{page_desc}">'
                        f'<meta property="og:title" content="AI 日报 · {escape_module.escape(day)}">'
                        f'<meta property="og:description" content="{page_desc}">'
                        '<meta property="og:type" content="article">'
                        f'<title>AI 日报 · {escape_module.escape(day)}</title>'
                        '<style>:root{color-scheme:light dark}body{max-width:44rem;margin:3rem auto;padding:0 1.2rem;'
                        'font:17px/1.85 system-ui;overflow-wrap:anywhere}a{color:inherit}hr{opacity:.25}h3{margin-top:2rem}</style>'
                        '<a href="/">返回最新日报</a><main>' + body + '</main></html>')
                (days_dir / f"{day}.html").write_text(page, encoding="utf-8")
        (dist_dir / "index.html").write_text(html_content, encoding="utf-8")
    except ImportError:
        (dist_dir / "index.html").write_text("<!-- site_template.py pending -->", encoding="utf-8")

    # 6. Generate RSS 2.0 feed (last 30 editions) & sitemap.xml
    site_url = "https://aidaily.zhang.sarl"
    rss_items = []
    for day in all_dates[:30]:
        meta_d = date_meta.get(day) or {}
        tldr = meta_d.get("tldr") or f"{day} AI 行业日报"
        pub_dt = datetime.strptime(day, "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 +0000")
        raw_md = static_days.get(day, "")
        desc_html = html.escape(md_to_html(raw_md)[:12000])
        rss_items.append(
            f"  <item>\n"
            f"    <title>{html.escape(f'AI日报 {day}：{tldr}')}</title>\n"
            f"    <link>{site_url}/#day/{day}</link>\n"
            f"    <guid isPermaLink=\"false\">aidaily-{day}</guid>\n"
            f"    <pubDate>{pub_dt}</pubDate>\n"
            f"    <description>{desc_html}</description>\n"
            f"  </item>"
        )
    build_pub = datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0800")
    rss_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        '<channel>\n'
        '  <title>AI日报 · 每日行业信号与洞察</title>\n'
        f'  <link>{site_url}/</link>\n'
        f'  <atom:link href="{site_url}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        '  <description>每日 08:00 更新：AI 行业头条信号、核心动态与持续事件追踪。</description>\n'
        '  <language>zh-CN</language>\n'
        f'  <lastBuildDate>{build_pub}</lastBuildDate>\n'
        + "\n".join(rss_items)
        + "\n</channel>\n</rss>\n"
    )
    (dist_dir / "feed.xml").write_text(rss_xml, encoding="utf-8")

    sitemap_urls = [f"  <url><loc>{site_url}/</loc><lastmod>{latest_date}</lastmod></url>"] if latest_date else []
    for day in all_dates:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
            sitemap_urls.append(f"  <url><loc>{site_url}/data/days/{day}.html</loc><lastmod>{day}</lastmod></url>")
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(sitemap_urls)
        + "\n</urlset>\n"
    )
    (dist_dir / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    return {
        "days": len(all_dates),
        "months": len(months_info),
        "items": len(all_items),
        "latest_date": latest_date,
        "active_highlights": len(active_highlights),
    }


def main():
    summary = build_site(DIST_DIR)
    print(
        f"Built site into {DIST_DIR}: "
        f"{summary['days']} days across {summary['months']} months, "
        f"{summary['items']} items, latest={summary['latest_date']}, "
        f"active_highlights={summary['active_highlights']}"
    )


if __name__ == "__main__":
    main()
