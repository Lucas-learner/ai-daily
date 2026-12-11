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
REMOTE_DIR="/var/www/${SUBDOMAIN}"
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

upload_once() {
  local use_proxy=0
  if ssh "${SSH_BASE_OPTS[@]}" "${SSH_USER}@${SERVER_IP}" "true" 2>/dev/null; then
    use_proxy=0
  else
    use_proxy=1
    ssh "${SSH_BASE_OPTS[@]}" -o "ProxyCommand=nc -X connect -x ${SSH_PROXY} %h %p" "${SSH_USER}@${SERVER_IP}" "true"
  fi

  if [ "$use_proxy" -eq 1 ]; then
    COPYFILE_DISABLE=1 tar --no-xattrs -czf - -C "$DIST_DIR" . |
      ssh "${SSH_BASE_OPTS[@]}" -o "ProxyCommand=nc -X connect -x ${SSH_PROXY} %h %p" "${SSH_USER}@${SERVER_IP}" \
        "rm -rf '${REMOTE_DIR:?}'/* && tar -xzf - -C '${REMOTE_DIR}' && rm -f '${REMOTE_DIR}'/._*"
  else
    COPYFILE_DISABLE=1 tar --no-xattrs -czf - -C "$DIST_DIR" . |
      ssh "${SSH_BASE_OPTS[@]}" "${SSH_USER}@${SERVER_IP}" \
        "rm -rf '${REMOTE_DIR:?}'/* && tar -xzf - -C '${REMOTE_DIR}' && rm -f '${REMOTE_DIR}'/._*"
  fi
}

DEPLOY_OK=0
for _attempt in 1 2; do
  if upload_once; then
    DEPLOY_OK=1
    break
  fi
  echo "WARN: aidaily.zhang.sarl 上传失败（第 ${_attempt}/2 次），稍后重试..." >&2
  [ "$_attempt" -lt 2 ] && sleep 10
done

if [ "$DEPLOY_OK" -eq 1 ]; then
  curl --noproxy '*' -fsSI "https://${FQDN}/" | head -n 5 || true
  echo "Deployed AI日报 site: https://${FQDN}/"
else
  echo "ERROR: aidaily.zhang.sarl 部署最终失败" >&2
  exit 1
fi
