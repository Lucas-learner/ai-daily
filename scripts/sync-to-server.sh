#!/bin/bash
set -euo pipefail

# 构建静态站点并部署到 https://aidaily.zhang.sarl/
# 用法：sync-to-server.sh

PROJECT_DIR="/Users/macmini/projects/skills/ai-daily"
DIST_DIR="$PROJECT_DIR/dist"
SUBDOMAIN="aidaily"

if [ -x "$HOME/.agents/skills/zhang-sarl-deploy/scripts/deploy-static.sh" ]; then
  DEPLOY_SCRIPT="$HOME/.agents/skills/zhang-sarl-deploy/scripts/deploy-static.sh"
elif [ -x "$HOME/.gemini/config/skills/zhang-sarl-deploy/scripts/deploy-static.sh" ]; then
  DEPLOY_SCRIPT="$HOME/.gemini/config/skills/zhang-sarl-deploy/scripts/deploy-static.sh"
else
  echo "ERROR: 未找到 zhang-sarl-deploy/scripts/deploy-static.sh" >&2
  exit 1
fi

cd "$PROJECT_DIR"

# 1. 构建最新静态站点到 dist/
"$PROJECT_DIR/.venv/bin/python3" "$PROJECT_DIR/scripts/build-site.py"

# 2. 部署到 aidaily.zhang.sarl（失败重试一次）
DEPLOY_OK=0
for _attempt in 1 2; do
  if bash "$DEPLOY_SCRIPT" "$SUBDOMAIN" "$DIST_DIR"; then
    DEPLOY_OK=1
    break
  fi
  echo "WARN: aidaily.zhang.sarl 部署失败（第 ${_attempt}/2 次），稍后重试..." >&2
  [ "$_attempt" -lt 2 ] && sleep 15
done

if [ "$DEPLOY_OK" -eq 1 ]; then
  echo "Deployed AI日报 site: https://${SUBDOMAIN}.zhang.sarl/"
else
  echo "ERROR: aidaily.zhang.sarl 部署最终失败" >&2
  exit 1
fi
