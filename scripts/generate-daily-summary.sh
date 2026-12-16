#!/bin/bash
set -euo pipefail

# 从当月日报中提取首页摘要卡片内容（今日洞察首句 TL;DR + 当日头条/核心动态清单），生成摘要文件（中间产物，供索引页内嵌后丢弃）。
# 用法：generate-daily-summary.sh YYYY-MM-DD [output-dir]
# 调用方应始终传 output-dir（临时目录）；不传时默认写到 iCloud 目录仅为兼容旧用法。

DATE="${1:-}"
OUT_DIR="${2:-}"
if [ -z "$DATE" ]; then
  echo "Usage: $0 YYYY-MM-DD [output-dir]" >&2
  exit 1
fi

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
# awk 含中文/emoji 匹配，用字节模式规避 macOS BSD awk 的 UTF-8 多字节正则 bug
export LC_ALL=C
YEAR_MONTH="${DATE:0:7}"
REPORT="$PROJECT_DIR/reports/$YEAR_MONTH.md"

# 默认输出到 iCloud；可通过第二个参数覆盖（如 docs/）
if [ -n "$OUT_DIR" ]; then
  TARGET_DIR="$OUT_DIR"
else
  TARGET_DIR="/Users/macmini/Library/Mobile Documents/com~apple~CloudDocs/数据同步/ai daily"
fi

if [ ! -f "$REPORT" ]; then
  echo "Report not found: $REPORT" >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"

# 提取首页摘要卡片内容（复用 build-site.py 解析器，保证与公网 aidaily.zhang.sarl 100% 一致）：
# - TL;DR：今日洞察首句（整句加粗）
# - 重点清单：头条全部 + 核心动态补足，合计最多 5 条
TMP_BODY=$(mktemp)
REPORT="$REPORT" TARGET_DATE="$DATE" PROJECT_DIR="$PROJECT_DIR" python3 - <<'PYEOF' > "$TMP_BODY"
import os, re, runpy
from pathlib import Path

project = Path(os.environ["PROJECT_DIR"])
report = Path(os.environ["REPORT"]).read_text(encoding="utf-8")
day = os.environ["TARGET_DATE"]
m = re.search(rf"^## 【{re.escape(day)}】[^\n]*\n(.*?)(?=^## 【|\Z)", report, re.M | re.S)
if not m:
    raise SystemExit(0)
mod = runpy.run_path(str(project / "scripts" / "build-site.py"))
parsed = mod["parse_day_block"](day, day[:7], m.group(1))
tldr = (parsed["insight"].get("tldr") or "").replace("**", "").strip()
picks = parsed["headlines"] + parsed["core"]
if tldr:
    print(f"**{tldr}**\n")
for st in picks[:5]:
    print(f"- {st['title']}")
if picks:
    print("……")
PYEOF

if [ ! -s "$TMP_BODY" ]; then
  echo "No insight found for $DATE in $REPORT" >&2
  rm "$TMP_BODY"
  exit 1
fi

# 生成摘要 Markdown
TMP_SUMMARY=$(mktemp)
{
  printf '# 📰 AI日报摘要\n\n'
  printf '> 每日精选洞察，完整日报请查看对应月份文件。\n\n'
  printf '## %s\n\n' "$DATE"
  cat "$TMP_BODY"
  printf '\n📄 [查看 %s 完整日报](reports/%s.html)\n' "$YEAR_MONTH" "$YEAR_MONTH"
} > "$TMP_SUMMARY"

# 写入目标根目录：固定今日摘要入口（覆盖旧文件，不保留历史归档）
cp "$TMP_SUMMARY" "$TARGET_DIR/daily-summary.md"
python3 "$PROJECT_DIR/scripts/md-to-html.py" "$TARGET_DIR/daily-summary.md" "$TARGET_DIR/daily-summary.html"

rm "$TMP_BODY" "$TMP_SUMMARY"

echo "Generated daily summary for $DATE in $TARGET_DIR"
