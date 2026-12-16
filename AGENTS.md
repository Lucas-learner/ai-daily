# AI日报项目 Agent 指令

## 项目目标

通过 `cron + CLI agent` 每日 08:00 自动生成高质量 AI 行业日报，经统一编辑契约校验后发布至公开站点 `https://aidaily.zhang.sarl/`（含 `/feed.xml` RSS 与 `/sitemap.xml`），同步源文件到 GitHub，并通过飞书推送每日摘要。

## 关键路径

1. **工作目录**：`/Users/macmini/projects/skills/ai-daily`
2. **统一编辑契约（唯一事实来源）**：`scripts/editorial.py`（五维评分、信源角色判定、主体防错配、弹性分级与写作 Prompt）
3. **统一编辑渲染与备用直连**：`scripts/deepseek_daily.py`（支持 `brief` / `render` / `api` 三种模式；直连 DeepSeek Flash 时优先读 `DEEPSEEK_API_KEY`，否则从 OpenCode 认证导出）
4. **采集与核验**：
   - RSS + Hugging Face Daily Papers：`scripts/fetch-rss.py`（源清单 `scripts/rss-feeds.txt`，黑名单 `scripts/aggregator-blacklist.txt`，健康日志 `logs/rss-health.json`）
   - AIHOT 发现与白名单核验：`scripts/aihot_leads.py`、`scripts/verify_leads.py`（直连+代理回退，支持 `<meta>` 与 JSON-LD）
   - 统一 URL 归一化与信源审计：`scripts/evidence.py`
5. **去重追踪器**：`memory/ai-news-tracker.md`（保留最近 30 天，写紧凑主题与事实摘要）
6. **日报存储**：`reports/YYYY-MM.md`（每月一个文件，日期区块逆序）
7. **结构化条目层**：`data/items/YYYY-MM-DD.jsonl`（完整采集池，含未入选条目；`selected` 区分精选/归档）
8. **跨日持续关注**：`data/ongoing-highlights.json`（首页展示近 7 天活跃事件线，最多 4 条）
9. **公开站点与发布**：`scripts/build-site.py` + `scripts/site_template.py` 构建至 `dist/`，经 `scripts/sync-to-server.sh` + `scripts/deploy_release.py` 原子切换并公网验活（失败自动回滚，上一版位于 `.aidaily-previous`）
10. **通知与配置**：主通道为飞书卡片（`~/.local/bin/notify --channel aidaily`）；`scripts/config.sh`（已 gitignore，模板见 `scripts/config.example.sh`）可按需开启 `IMESSAGE_ENABLED=1` 或 `ICLOUD_SYNC_ENABLED=1`（均为辅助项，不阻断公网发布与飞书推送）
11. **日志与本地检索**：`logs/ai-daily-YYYYMMDD.log`；检索用 `scripts/query-items.sh --q 关键词 [--days N | --month YYYY-MM] [--category 五类之一] [--all] [--stats]`

## 运行模式（两种模式清晰分离）

### 模式 A：cron 自动模式（默认生产流程）

由 `scripts/cron-run.sh` 驱动，遵循「隔离沙盒 + 漏斗编辑 + 统一落盘」：
1. cron 预采集 `tmp/pool-YYYY-MM-DD.jsonl`（RSS + HF Papers）和 `tmp/leads-YYYY-MM-DD.jsonl`（AIHOT），在隔离沙盒内运行 `verify_leads.py` 核验原文并生成 `tmp/editor-brief.txt`。
2. CLI Agent（默认 Kimi `kimi-for-coding`，`KIMI_MODEL_THINKING_EFFORT=low`）**只需阅读 `tmp/editor-brief.txt` 并产出 `tmp/editor.json`**，禁止直接修改 `reports/`、`data/`、`memory/` 或手动调用 `render`。
3. **漏斗式评分**：`reviews` 仅需覆盖所有精选主编号（`id`）、佐证编号（`also`）及约 10–25 条有代表性的边缘/落选候选；其余常规候选省略即可，由程序自动归档为 C 级，把认知预算集中在查证与写作上。
4. **海外一手原文补采**：若具有头条/核心潜力的海外事件在池中仅有中文转译（如 IT 之家/36氪），在预算内（最多 2–3 次搜索/抓全文）核实英文一手原文并追加到 `tmp/extra.jsonl`（含 `title,url,source,kind,summary,publishedAt`），再运行 `python3 scripts/deepseek_daily.py YYYY-MM-DD brief` 刷新编号。
5. 外层 `cron-run.sh` 自动执行 `deepseek_daily.py YYYY-MM-DD render` 落盘，经 `daily_stage.py promote` 校验与原子提交、裁剪重型沙盒副本后，依次发布 `aidaily.zhang.sarl`、推送 GitHub 源文件并发送飞书日报卡片。

### 模式 B：手动交互模式

手动执行时，同样推荐走统一管线：先 `fetch-rss.py --day "$(date +%F)" > tmp/pool.jsonl`，生成 `editor-brief.txt`，产出 `tmp/editor.json` 后调用 `deepseek_daily.py YYYY-MM-DD render` 落盘；补发布用 `scripts/cron-run.sh --publish-only`。

## 核心编辑与质量准则

- **时间窗**：日报的"今日" = 前一日 08:00 至当日 08:00（北京时间）。
- **去重与防错配**：
  - 全仓库统一使用 `evidence.url_key()`（剥离 `www.`、`utm_*`、`fbclid`、`gclid`、`f=rss` 与尾斜杠）做精确去重，剔除黑名单聚合站。
  - `also` 仅限同一事件进展的其他报道（最多 3 个）；`editorial.py` 会在择优换主前先执行争用消歧与官方主体一致性校验，严禁跨公司/跨事件关联。
- **信源分级与口径**：
  - 独立信源 = 编辑上独立于报道对象；头条须 S 级（≥85）且具备独立媒体报道与逐字摘要证据；无 S 级事件时允许 0 头条（站点自动以主视觉卡片展示「今日重点」前 1–2 条）。
  - 仅官方来源的性能/规模声明须在 `detail` 中自然注明“官方称/公司披露”；若正文已有归属表述，程序不再硬拼重复前缀。
- **文风与结构**：
  - 拒绝机械八股（禁止每条重复“对XX，……检验指标是……”固定句式）；结合 `历史` 自然交代前后文；支持可选语义 `emoji`。
  - 「其他要闻」必须交代清楚发生了什么（简明事实 + 一句点睛），禁止丢弃事实只留分析。
  - 「今日洞察」首句为 ≤60 字判断并以句号结尾，空一行后再展开综合分析（渲染与站点解析双端兜底）。
- **跨日持续关注（`data/ongoing-highlights.json`）**：常态 3 条、最多 4 条，宁缺毋滥。须有独立报道或可核对一手文件，仅实质进展更新 `updated_date`/`report_date` 并重写 100–160 字 `reason`（2–3 句），无进展不续期，被否定则 `status=closed`。被跳过的更新提案会打印明确原因到日志。
- **月度归档**：每月 1 日先归档上月（`python3 scripts/monthly_format.py --guide` 五栏研究月报，约 2,500–3,500 字），再写当日日报。

## 运维与测试约定

- 隔离与提交：不要手动清除 `.daily-pending`；每周一自动运行 `evidence.py` 与 `daily_stage.py audit --days 30`（检查近 30 期严格门禁；全量历史排查用 `daily_stage.py audit`）。
- 失败降级：Kimi 普通失败重试 3 次，配额耗尽/超时/产物异常立即切换备用 CLI 或直连 DeepSeek Flash；单次 CLI 上限 20 分钟，直连上限 12 分钟。
- 代理排查：本地代理（Clash `127.0.0.1:7897`）偶发 `SSL_ERROR_SYSCALL` 时先用 `curl --noproxy '*' -I https://github.com` 定位；采集、核验与 GitHub 推送均内置“先直连、再代理”自动降级。
- 离线回归测试：改代码后必跑 `python3 -m unittest discover -s scripts`。
- Git 自动同步仅提交日报资料（`reports/`、`memory/`、`data/`）及迁移页，代码改动需单独提交。

## 触发词

当用户或 cron 提示中出现以下表达时，执行日报任务：`"执行ai日报任务"` / `"生成AI日报"` / `"跑一下日报"` / `"今天AI新闻"` / `"ai daily"`。
