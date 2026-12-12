#!/bin/bash
set -euo pipefail

# 同步日报站点到 GitHub Pages
# 用法：sync-to-github.sh [YYYY-MM]
# 未指定月份时，默认同步本月及 docs/ 索引。

PROJECT_DIR="/Users/macmini/projects/skills/ai-daily"
REPO="Lucas-learner/ai-daily"
REPO_URL="https://github.com/${REPO}.git"
cd "$PROJECT_DIR"

# 优先使用显式配置或 Git 凭据助手；兼容旧的 zshrc 配置。
if [ -z "${GITHUB_API_KEY:-}" ]; then
  GITHUB_API_KEY=$(printf 'url=%s\n\n' "$REPO_URL" |
    GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/usr/bin/false git credential fill 2>/dev/null |
    sed -n 's/^password=//p') || true
fi
if [ -z "${GITHUB_API_KEY:-}" ] && [ -f "$HOME/.zshrc" ]; then
  GITHUB_API_KEY=$(sed -nE "s/^[[:space:]]*(export[[:space:]]+)?GITHUB_API_KEY[[:space:]]*=[[:space:]]*[\"']?([[:alnum:]_]+).*$/\2/p" "$HOME/.zshrc" |
    head -n1)
fi

if [ -z "${GITHUB_API_KEY:-}" ]; then
  echo "ERROR: 未找到 GitHub 凭据，请配置 Git 凭据助手或设置 GITHUB_API_KEY" >&2
  exit 1
fi
export GITHUB_API_KEY

YEAR_MONTH="${1:-$(date +%Y-%m)}"

# 1. 更新 docs/ 迁移提示页（独立站点已迁至 https://aidaily.zhang.sarl/）
.venv/bin/python3 "$PROJECT_DIR/scripts/update-github-pages.py"

# 1.5 提交源文件变更（reports/ memory/ data/），避免源数据滞留本地
# 注：backups/、dist/、reports/*.html 在 .gitignore 中，勿加入此列表（git add 忽略路径会报错中断）
if [ -n "$(git status --porcelain -- reports/ memory/ data/)" ]; then
  git add reports/ memory/ data/
  git commit -m "daily: $(date +%Y-%m-%d) AI日报源文件（reports/memory/data）"
fi

# 2. 提交 docs/ 及脚本变更（如果有）
if [ -n "$(git status --porcelain -- docs/ README.md AGENTS.md .gitignore scripts/)" ]; then
  git add docs/ README.md AGENTS.md .gitignore scripts/sync-to-github.sh scripts/sync-to-server.sh scripts/build-site.py scripts/site_template.py scripts/fetch-rss.py scripts/rss-feeds.txt scripts/update-github-pages.py scripts/update-icloud-index.py scripts/ongoing_highlights.py scripts/page_style.py scripts/generate-daily-summary.sh scripts/cron-run.sh scripts/deepseek_daily.py scripts/daily_guard.py scripts/config.example.sh 2>/dev/null || git add docs/
  if ! git diff --cached --quiet; then
    git commit -m "chore: sync daily reports and site scripts ($YEAR_MONTH)"
  fi
fi

# 3. push 到 GitHub（使用 token 避免交互式密码输入）
# 网络抖动（SSL_ERROR_SYSCALL 等）常见且多为瞬时，带间隔重试后再走 API 兜底
# 本地代理（如 Clash 7897）上游可能失效但 GitHub 直连畅通：每次先绕代理直连，失败再走默认代理环境
PUSH_OK=0
github_git() {
  GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/usr/bin/false git \
    -c credential.helper= \
    -c 'credential.https://github.com.helper=!f() { if [ "$1" = get ]; then printf "username=x-access-token\npassword=%s\n" "$GITHUB_API_KEY"; fi; }; f' \
    "$@"
}

try_push() {
  if (
    unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
    github_git -c http.proxy= -c https.proxy= push "$REPO_URL" main
  ); then
    return 0
  fi
  github_git push "$REPO_URL" main
}
for _attempt in 1 2 3; do
  if try_push; then
    PUSH_OK=1
    break
  fi
  echo "WARN: git push 失败（第 ${_attempt}/3 次），稍后重试..." >&2
  [ "$_attempt" -lt 3 ] && sleep 30
done
if [ "$PUSH_OK" -eq 0 ]; then
  echo "WARN: git push 重试后仍失败，尝试通过 GitHub Contents API 直接更新 docs/ 文件" >&2
  for _attempt in 1 2; do
    if env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy \
       .venv/bin/python3 "$PROJECT_DIR/scripts/github-api-push.py"; then
      echo "INFO: GitHub Pages docs/ 已通过 API 更新" >&2
      # 尝试同步远程变更到本地，避免下次 push 冲突
      if github_git fetch "$REPO_URL" main; then
        git rebase FETCH_HEAD || git rebase --abort || true
      fi
      # 再次尝试 git push（网络可能已恢复）
      if try_push; then
        PUSH_OK=1
      fi
      break
    fi
    echo "WARN: API 兜底失败（第 ${_attempt}/2 次），稍后重试..." >&2
    [ "$_attempt" -lt 2 ] && sleep 30
  done
fi

if [ "$PUSH_OK" -eq 1 ]; then
  echo "Synced GitHub Pages site for $YEAR_MONTH: https://${REPO%/*}.github.io/${REPO#*/}/"
else
  echo "ERROR: GitHub 同步最终失败，请检查网络和 GITHUB_API_KEY" >&2
  exit 1
fi
