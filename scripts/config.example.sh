#!/bin/bash
# AI日报共享配置模板。
# 使用方法：cp scripts/config.example.sh scripts/config.sh，然后填入真实值。
# scripts/config.sh 已被 .gitignore 忽略，不会进入 git（避免手机号等隐私泄漏到公开仓库）。

# 通知默认以飞书卡片（~/.local/bin/notify --channel aidaily）为主；
# 如需额外开启 iMessage 兜底告警，设为 1 并填写 NOTIFY_TO（手机号或邮箱）。
IMESSAGE_ENABLED=0
NOTIFY_TO=""

# 成功时是否同步触发 notify（含可选 iMessage）；0 时仅发飞书卡片，1 时同时发 iMessage
NOTIFY_ON_SUCCESS=0

# iCloud 辅助同步开关（1 开启 best-effort 60s 超时不阻断发布；0 关闭）
ICLOUD_SYNC_ENABLED=0

DEEPSEEK_MODEL="deepseek-flash"
DEEPSEEK_LOW_CNY=10  # 仅在备用调用时查询余额，设 0 关闭
# 默认直连 DeepSeek API，从 OpenCode 仅读取已保存的 DeepSeek 密钥。
# 如需完全脱离 OpenCode，可在本机 config.sh 设置 DEEPSEEK_API_KEY。
# 自定义备用 CLI 时同时设置以下两项（prompt 追加在末尾）。
# FALLBACK_AGENT_BIN="/Users/macmini/.opencode/bin/opencode"
# FALLBACK_AGENT_ARGS="run --standalone --auto --archived --model deepseek/deepseek-flash"

# AIHOT 仅作非商业项目的发现入口，0 关闭。
AIHOT_ENABLED=1
