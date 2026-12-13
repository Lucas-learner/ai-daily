#!/bin/bash
set -euo pipefail

# 构建静态站点并部署到 https://aidaily.zhang.sarl/
# 用法：
#   sync-to-server.sh          # 快速增量部署（构建 dist/ 并上传至 /var/www/aidaily）
#   sync-to-server.sh --full   # 首次建站或重配 DNS/Nginx/HTTPS（调用 zhang-sarl-deploy）

PROJECT_DIR="/Users/macmini/projects/skills/ai-daily"
DIST_DIR="$PROJECT_DIR/dist"
SUBDOMAIN="aidaily"
FQDN="${SUBDOMAIN}.zhang.sarl"
ENV_FILE="$HOME/.config/cloudflare/zhang-sarl.env"

cd "$PROJECT_DIR"

# 1. 构建最新静态站点到 dist/
"$PROJECT_DIR/.venv/bin/python3" "$PROJECT_DIR/scripts/build-site.py"

if [ "${1:-}" = "--full" ]; then
  if [ -x "$HOME/.agents/skills/zhang-sarl-deploy/scripts/deploy-static.sh" ]; then
    DEPLOY_SCRIPT="$HOME/.agents/skills/zhang-sarl-deploy/scripts/deploy-static.sh"
  elif [ -x "$HOME/.gemini/config/skills/zhang-sarl-deploy/scripts/deploy-static.sh" ]; then
    DEPLOY_SCRIPT="$HOME/.gemini/config/skills/zhang-sarl-deploy/scripts/deploy-static.sh"
  else
    echo "ERROR: 未找到 zhang-sarl-deploy/scripts/deploy-static.sh" >&2
    exit 1
  fi
  bash "$DEPLOY_SCRIPT" "$SUBDOMAIN" "$DIST_DIR"
  exit 0
fi

# 2. 快速静态文件同步（复用 zhang-sarl.env 中的服务器配置，不改动 Nginx/DNS/SSL）
if [ ! -f "$ENV_FILE" ]; then
  echo "ERROR: 未找到 $ENV_FILE" >&2
  exit 1
fi
# shellcheck source=/dev/null
source "$ENV_FILE"
SSH_KEY="${SSH_KEY/#\~/$HOME}"
SSH_KNOWN_HOSTS="${SSH_KNOWN_HOSTS/#\~/$HOME}"
SSH_PROXY="${SSH_PROXY:-127.0.0.1:7897}"

SSH_BASE_OPTS=(
  -i "$SSH_KEY"
  -o "UserKnownHostsFile=$SSH_KNOWN_HOSTS"
  -o StrictHostKeyChecking=yes
  -o BatchMode=yes
  -o ConnectTimeout=8
  -o ServerAliveInterval=10
  -o ServerAliveCountMax=3
)

ARCHIVE=$(mktemp)
trap 'rm -f "$ARCHIVE"' EXIT
COPYFILE_DISABLE=1 tar --no-xattrs -czf "$ARCHIVE" -C "$DIST_DIR" .
DIGEST=$(shasum -a 256 "$ARCHIVE" | awk '{print $1}')
REMOTE_CODE=$(base64 < "$PROJECT_DIR/scripts/deploy_release.py" | tr -d '\n')
RELEASE_DATE=$(date +%Y-%m-%d)

upload_once() {
  local host="${SSH_USER}@${SERVER_IP}"
  local target="python3 -c \"import base64;exec(base64.b64decode('$REMOTE_CODE'))\" '$DIGEST' '$RELEASE_DATE'"
  local route="$1" options=("${SSH_BASE_OPTS[@]}")
  if [ "$route" = proxy ]; then
    options+=(-o "ProxyCommand=nc -X connect -x ${SSH_PROXY} %h %p")
  fi
  echo "上传站点，线路 $route"
  python3 "$PROJECT_DIR/scripts/daily_guard.py" run 285 ssh "${options[@]}" "$host" "$target" < "$ARCHIVE"
}

DEPLOY_OK=0
routes=(direct proxy)
if [ "${AI_DAILY_PROXY_FIRST:-0}" = 1 ]; then routes=(proxy direct); fi
for _attempt in 1 2; do
  if upload_once "${routes[$((_attempt-1))]}"; then
    DEPLOY_OK=1
    break
  fi
  echo "WARN: aidaily.zhang.sarl 上传失败（第 ${_attempt}/2 次），稍后重试..." >&2
  [ "$_attempt" -lt 2 ] && sleep 10
done

if [ "$DEPLOY_OK" -eq 1 ]; then
  echo "Deployed AI日报 site: https://${FQDN}/"
else
  echo "ERROR: aidaily.zhang.sarl 部署最终失败" >&2
  exit 1
fi
