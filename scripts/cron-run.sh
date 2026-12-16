#!/bin/bash
set -euo pipefail

# AI日报系统级 cron 入口
# 用法：由 crontab 每天调用一次

export TZ=Asia/Shanghai
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
KIMI_BIN="/Users/macmini/.kimi-code/bin/kimi"
LOG_DIR="$PROJECT_DIR/logs"
DATE="$(date +%Y-%m-%d)"
YEAR_MONTH="$(date +%Y-%m)"
LOG_FILE="$LOG_DIR/ai-daily-$(date +%Y%m%d).log"
LOCK_FILE="$PROJECT_DIR/.ai-daily-cron.lock"

mkdir -p "$LOG_DIR"
cd "$PROJECT_DIR"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
guard() { python3 scripts/daily_guard.py "$@"; }
valid() { guard check "$DATE"; }

# 加载本地配置（NOTIFY_TO / NOTIFY_ON_SUCCESS），不存在则静默跳过通知
if [ -f "$PROJECT_DIR/scripts/config.sh" ]; then
  # shellcheck source=/dev/null
  . "$PROJECT_DIR/scripts/config.sh"
fi
NOTIFY_TO="${NOTIFY_TO:-}"
NOTIFY_ON_SUCCESS="${NOTIFY_ON_SUCCESS:-0}"
IMESSAGE_ENABLED="${IMESSAGE_ENABLED:-0}"
ICLOUD_SYNC_ENABLED="${ICLOUD_SYNC_ENABLED:-0}"
FALLBACK_AGENT_BIN="${FALLBACK_AGENT_BIN:-}"
FALLBACK_AGENT_ARGS="${FALLBACK_AGENT_ARGS:-run --standalone --auto --model deepseek/deepseek-flash}"
export DEEPSEEK_MODEL="${DEEPSEEK_MODEL:-deepseek-flash}"
# 仅将本地配置的密钥传给备用编辑器
export -n DEEPSEEK_API_KEY
stage() { python3 "$PROJECT_DIR/scripts/daily_stage.py" "$@"; }

# 通知：始终写日志；配置了 NOTIFY_TO 时同时发 iMessage
# 发送走本机共享通道 macos-notify（~/projects/tools/macos-notify/send-imessage.sh）
NOTIFY_SCRIPT="$HOME/projects/tools/macos-notify/send-imessage.sh"
FEISHU_NOTIFY_BIN="$HOME/.local/bin/notify"

send_feishu_card() {
  local level="$1"
  local title="$2"
  local body="$3"
  if [ -x "$FEISHU_NOTIFY_BIN" ]; then
    guard run 30 "$FEISHU_NOTIFY_BIN" --channel aidaily --level "$level" --source "AI日报" --allow-unconfigured \
      --title "$title" --body "$body" >> "$LOG_FILE" 2>&1 || true
  fi
}

notify() {
  local msg="$1"
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] NOTIFY: $msg" >> "$LOG_FILE"
  local level="info"
  local ftitle="AI日报 ${DATE} 通知"
  case "$msg" in
    ❌*) level="error"; ftitle="AI日报 ${DATE} 执行失败" ;;
    ⚠️*) level="warn"; ftitle="AI日报 ${DATE} 提醒" ;;
    ✅*) level="ok"; ftitle="AI日报 ${DATE} 已更新" ;;
  esac
  send_feishu_card "$level" "$ftitle" "$msg"
  if [ "$IMESSAGE_ENABLED" = "1" ] && [ -n "$NOTIFY_TO" ]; then
    guard run 20 "$NOTIFY_SCRIPT" "$NOTIFY_TO" "$msg" >> "$LOG_FILE" 2>&1 || true
  fi
}

# 防止 cron 任务重叠执行（如果前一天任务未结束，跳过当天）
exec 9>>"$LOCK_FILE"
if ! guard lock; then
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: 检测到锁文件 ${LOCK_FILE}，跳过本次执行" >> "$LOG_FILE"
  notify "⚠️ AI日报 $DATE 跳过：无法取得运行锁（可能昨日任务未正常结束）"
  exit 0
fi

{
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] 系统 cron 触发 AI 日报任务"
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] 工作目录: $PROJECT_DIR"
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] kimi: $KIMI_BIN"

  # 昨日缺席检测：昨天没有日志说明昨天没跑（机器休眠/关机等），通知但不阻塞今日任务
  YESTERDAY="$(date -v-1d +%Y-%m-%d)"
  if [ ! -f "$LOG_DIR/ai-daily-$(date -v-1d +%Y%m%d).log" ]; then
    notify "⚠️ AI日报：昨日（${YESTERDAY}）未执行任务（无日志，可能机器休眠）。今日任务继续。"
  fi

  if [ "$(date +%u)" = 1 ]; then
    python3 scripts/evidence.py
    stage audit --days 30 > "logs/audit-$DATE.log" || echo "近30期问题清单见 logs/audit-$DATE.log"
  fi
  # 过期文件清理：tmp/daily-* 沙盒保留 7 天，其余草稿保留 30 天，运行日志保留 60 天
  find "$PROJECT_DIR/tmp" -maxdepth 1 -type d -name "daily-*" -mtime +7 -exec rm -rf {} + 2>/dev/null || true
  find "$PROJECT_DIR/tmp" -type f -mtime +30 -delete 2>/dev/null || true
  find "$PROJECT_DIR/tmp" -depth -type d -empty -mtime +7 -delete 2>/dev/null || true
  find "$LOG_DIR" -name "audit-*.log" -mtime +60 -delete 2>/dev/null || true
  find "$LOG_DIR" -name "ai-daily-*.log" -mtime +60 -delete 2>/dev/null || true

  stage recover || { notify "❌ AI日报 $DATE 上次提交恢复失败，请核对 .daily-pending"; exit 1; }
  LAST_MONTH="$(date -v1d -v-1m +%Y-%m)"
  ARCHIVE=0
  if [ -f "reports/$LAST_MONTH.md" ] && ! grep -q "^# $LAST_MONTH 月度总结" "reports/$LAST_MONTH.md"; then
    ARCHIVE=1
  fi
  PROMPT="执行 AI 日报编辑任务。日期 ${DATE}。只在当前临时工作目录操作（使用相对路径），不提交、不同步、不通知。"
  if [ "$ARCHIVE" = 1 ]; then
    PROMPT="$PROMPT 请先按 AGENTS.md 用 query-items.sh 和 archive-month.sh 归档 ${LAST_MONTH}。"
  fi

  # 所有模型均在独立副本写稿。只允许通过校验的副本更新生产数据。
  attempt() {
    local mode="$1" work rc=0
    work=$(stage prepare "$DATE") || return 65
    if [ "${AIHOT_ENABLED:-1}" = 1 ] && [ -s "tmp/leads-$DATE.jsonl" ]; then
      cp "tmp/leads-$DATE.jsonl" "$work/tmp/leads.jsonl" || return 65
    fi
    if [ -s "$POOL" ]; then
      cp "$POOL" "$work/tmp/pool.jsonl" || return 65
    fi
    (
      cd "$work" || exit 65
      if [ -s tmp/pool.jsonl ]; then export AI_DAILY_POOL="$work/tmp/pool.jsonl"; fi
      # 统一对 AIHOT 线索做白名单原文核验（直连+代理回退），结果写入 tmp/extra.jsonl
      if [ -s tmp/leads.jsonl ]; then
        guard run 35 python3 scripts/verify_leads.py "$DATE" || echo "原文补采不可用，继续使用固定源"
      fi
      if [ "$mode" != deepseek ]; then
        if [ -s tmp/pool.jsonl ]; then
          python3 scripts/deepseek_daily.py "$DATE" brief || exit 65
        fi
        PROMPT="$PROMPT 本次由外层统一编辑程序落盘：你只需产出 tmp/editor.json，禁止调用 render 或直接修改 reports/、data/、memory/。优先阅读 tmp/editor-brief.txt 并按其中漏斗式 JSON 协议完成评选与写作（reviews 只需覆盖精选、佐证及约 10–25 条边缘候选，其余自动归档）。若重要海外事件池中仅有中文转译，可用最多 2–3 次搜索核实英文一手原文写入 tmp/extra.jsonl（title,url,source,kind,summary,publishedAt 含时区），再运行 python3 scripts/deepseek_daily.py $DATE brief 刷新编号。文风自然克制、交代事实与上下文，禁止套用固定句式，insight 首句≤60字以句号结束并空一行展开。"
      fi
      case "$mode" in
        kimi) KIMI_MODEL_THINKING_EFFORT=low guard kimi 1200 "$KIMI_BIN" -p "$PROMPT" -m "kimi-code/kimi-for-coding" --skills-dir "$work/.kimi-code/skills" </dev/null ;;
        custom) OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1 OPENCODE_DISABLE_FILEWATCHER=1 OPENCODE_DISABLE_AUTOUPDATE=1 guard run 1200 "$FALLBACK_AGENT_BIN" "${FALLBACK_AGENT_ARGV[@]}" "$PROMPT" </dev/null ;;
        deepseek)
          export DEEPSEEK_API_KEY DEEPSEEK_LOW_CNY
          if [ "$ARCHIVE" = 1 ]; then
            guard run 240 python3 scripts/daily_stage.py archive "$LAST_MONTH" || exit 65
          fi
          guard run 720 python3 scripts/deepseek_daily.py "$DATE" ;;
      esac || exit $?
      if [ "$mode" != deepseek ]; then
        if [ -f "data/items/$DATE.jsonl" ] && guard check "$DATE" 2>/dev/null; then
          echo "代理已落盘并通过基础校验，跳过重复 render"
        else
          export AI_DAILY_POOL="$work/tmp/pool.jsonl"
          python3 scripts/deepseek_daily.py "$DATE" render || exit 65
        fi
      fi
    ) || rc=$?
    if [ "$mode" = deepseek ] && [ -f "$work/tmp/low-balance" ]; then
      notify "⚠️ DeepSeek 余额低于 ${DEEPSEEK_LOW_CNY:-10} 元，请及时补充额度"
    fi
    if [ "$rc" != 0 ]; then return "$rc"; fi
    stage promote "$DATE" "$work" || return 65
  }

  if [ "${1:-}" = "--publish-only" ]; then
    valid || { notify "❌ AI日报 $DATE 发布前校验失败"; exit 1; }
  elif valid 2>/dev/null; then
    echo "当日报已通过校验，跳过重复写稿"
  else
    mkdir -p tmp
    POOL="$PROJECT_DIR/tmp/pool-$DATE.jsonl"
    if [ ! -s "$POOL" ]; then
      if guard run 150 python3 scripts/fetch-rss.py --day "$DATE" > "$POOL.tmp"; then
        mv "$POOL.tmp" "$POOL"
      fi
    fi
    if [ ! -s "$POOL" ]; then
      PROMPT="执行ai日报任务。日期 ${DATE}。RSS 预采集失败，请自行采集。仅在当前临时目录按项目规则完成归档和写稿，不提交、同步、通知。"
    fi
    if [ "${AIHOT_ENABLED:-1}" = 1 ]; then
      guard run 18 python3 scripts/aihot_leads.py "$DATE" || echo "WARN: AIHOT 不可用，保留固定源"
    fi
    RC=0
    for ATTEMPT in 1 2 3; do
      attempt kimi && RC=0 || RC=$?
      if [ "$RC" = 0 ]; then break; fi
      echo "Kimi 第 $ATTEMPT 次失败，退出码 $RC"
      case "$RC" in
        78|124|65|127) break ;;
      esac
      if [ "$ATTEMPT" -lt 3 ]; then sleep $((30 * ATTEMPT)); fi
    done
    if [ "$RC" != 0 ]; then
      PRIMARY_RC="$RC"
      if [ -e .daily-pending/manifest.json ]; then
        notify "❌ AI日报 $DATE 提交中断，保留待恢复数据"
        exit 1
      fi
      if [ -n "$FALLBACK_AGENT_BIN" ]; then
        echo "主 CLI 失败，切换到备用 CLI: $FALLBACK_AGENT_BIN"
        read -r -a FALLBACK_AGENT_ARGV <<< "$FALLBACK_AGENT_ARGS"
        attempt custom && RC=0 || RC=$?
      fi
      if [ "$RC" != 0 ]; then
        echo "CLI 均失败，切换到直连备用 $DEEPSEEK_MODEL"
        attempt deepseek && RC=0 || RC=$?
      fi
      if [ "$RC" != 0 ]; then
        notify "❌ AI日报 $DATE 主备失败或产物不完整（$PRIMARY_RC/${RC}）。$(tail -n 2 "$LOG_FILE" | cut -c1-160)"
        exit 1
      fi
    fi
  fi

  valid || { notify "❌ AI日报 $DATE 发布前校验失败"; exit 1; }
  PUBLISHED=1
  GITHUB_OK=1
  AUX_NOTES=""

  # 1. 核心发布：构建并部署公网站点 https://aidaily.zhang.sarl/
  guard run 600 "$PROJECT_DIR/scripts/sync-to-server.sh" 2>&1 || {
    rc=$?
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: aidaily.zhang.sarl 部署退出码 $rc"
    PUBLISHED=0
    notify "⚠️ AI日报 ${DATE}：日报已生成，但 aidaily.zhang.sarl 部署失败（退出码 ${rc}）"
  }

  # 2. 源文件备份：推送 reports/memory/data 到 GitHub
  guard run 300 "$PROJECT_DIR/scripts/sync-to-github.sh" "$YEAR_MONTH" 2>&1 || {
    rc=$?
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: GitHub 同步退出码 $rc"
    GITHUB_OK=0
    AUX_NOTES="${AUX_NOTES}\n⚠️ GitHub 备份失败（退出码 ${rc}）"
  }

  # 3. 辅助同步：iCloud（best-effort，不阻断公网发布后的飞书日报推送）
  if [ "$ICLOUD_SYNC_ENABLED" = "1" ]; then
    if [ "$ARCHIVE" = 1 ] && grep -q "^# $LAST_MONTH 月度总结" "reports/$LAST_MONTH.md"; then
      guard run 60 scripts/sync-to-icloud.sh "$LAST_MONTH" || {
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: iCloud 上月归档同步跳过/超时"
        AUX_NOTES="${AUX_NOTES}\n⚠️ iCloud 上月归档同步超时（不影响公网）"
      }
    fi
    guard run 60 scripts/sync-to-icloud.sh "$YEAR_MONTH" || {
      echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARN: iCloud 当月同步跳过/超时"
      AUX_NOTES="${AUX_NOTES}\n⚠️ iCloud 同步超时（不影响公网）"
    }
  fi

  echo "[$(date '+%Y-%m-%d %H:%M:%S')] 系统 cron AI 日报任务完成"

  [ "$PUBLISHED" = 1 ] || exit 1
  # 公网发布成功即推送飞书日报卡片（含导语与重点标题）
  COUNT=$(python3 -c 'import json,sys; print(sum(json.loads(line)["selected"] for line in open(sys.argv[1])))' "data/items/$DATE.jsonl")
  DIGEST_SUMMARY=$(REPORT="$PROJECT_DIR/reports/$YEAR_MONTH.md" TARGET_DATE="$DATE" python3 - <<'PYEOF'
import os, re, runpy
from pathlib import Path
try:
    mod = runpy.run_path(str(Path("scripts/build-site.py")))
    text = Path(os.environ["REPORT"]).read_text(encoding="utf-8")
    day = os.environ["TARGET_DATE"]
    m = re.search(rf"^## 【{re.escape(day)}】[^\n]*\n(.*?)(?=^## 【|\Z)", text, re.M | re.S)
    if not m:
        raise SystemExit(0)
    parsed = mod["parse_day_block"](day, day[:7], m.group(1))
    tldr = (parsed["insight"].get("tldr") or "").strip()
    picks = parsed["headlines"] + parsed["core"]
    lines = []
    if tldr:
        lines.append(f"💡 {tldr}")
    if picks:
        label = "今日头条：" if parsed["headlines"] else "今日重点："
        lines.append("")
        lines.append(label)
        for i, st in enumerate(picks[:3], 1):
            lines.append(f"{i}. {st['title']}")
    print("\n".join(lines))
except Exception:
    pass
PYEOF
)
  SUMMARY_MSG="✅ AI日报 ${DATE} 已更新，精选 ${COUNT} 条：https://aidaily.zhang.sarl/"
  if [ -n "$DIGEST_SUMMARY" ]; then
    SUMMARY_MSG="${SUMMARY_MSG}

${DIGEST_SUMMARY}"
  fi
  if [ -n "$AUX_NOTES" ]; then
    SUMMARY_MSG="${SUMMARY_MSG}
$(printf '%b' "$AUX_NOTES")"
  fi
  if [ "$NOTIFY_ON_SUCCESS" = "1" ]; then
    notify "$SUMMARY_MSG"
  else
    send_feishu_card "ok" "AI日报 ${DATE} 已更新" "$SUMMARY_MSG"
  fi
  [ "$GITHUB_OK" = 1 ] || exit 1
} >> "$LOG_FILE" 2>&1
