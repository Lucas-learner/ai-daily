#!/Users/macmini/projects/skills/ai-daily/.venv/bin/python3
"""
生成 GitHub Pages 迁移提示页（docs/index.html 与 docs/404.html）。

站点已迁移至 https://aidaily.zhang.sarl/，原 GitHub Pages 保留清晰美观的迁移通知页，
方便老书签与外部链接读者获知新地址并一键前往。
"""
from pathlib import Path
import shutil

PROJECT_DIR = Path("/Users/macmini/projects/skills/ai-daily")
DOCS_DIR = PROJECT_DIR / "docs"
NEW_SITE_URL = "https://aidaily.zhang.sarl/"
REPO_URL = "https://github.com/Lucas-learner/ai-daily"

MIGRATION_HTML = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="canonical" href="{NEW_SITE_URL}">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Crect width='28' height='28' rx='7' fill='%231d1d1f'/%3E%3Cpath d='M8 9.5h12M8 14h8M8 18.5h10' stroke='%23ffffff' stroke-width='2' stroke-linecap='round'/%3E%3Ccircle cx='19.5' cy='14' r='2' fill='%23ffffff'/%3E%3C/svg%3E">
<title>AI日报已迁移至 aidaily.zhang.sarl</title>
<style>
:root {{
  color-scheme: light dark;
  --bg: #fafaf8; --surface: #fffefd; --ink: #1d1d1f; --ink-body: #424247;
  --muted: #6e6e73; --line: rgba(29, 29, 31, 0.1);
  --accent: #1d1d1f; --accent-ink: #ffffff;
  --shadow: 0 1px 2px rgba(20, 22, 24, 0.03), 0 12px 32px rgba(20, 22, 24, 0.05);
}}
@media (prefers-color-scheme: dark) {{
  :root {{
    --bg: #131415; --surface: #1b1c1e; --ink: #f0f0ee; --ink-body: #c9cacf;
    --muted: #9a9ba0; --line: rgba(255, 255, 255, 0.1);
    --accent: #e5e7e6; --accent-ink: #161819;
    --shadow: 0 1px 2px rgba(0, 0, 0, 0.3), 0 12px 32px rgba(0, 0, 0, 0.4);
  }}
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0; min-height: 100dvh; background: var(--bg); color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
  display: grid; place-items: center; padding: 24px;
  -webkit-font-smoothing: antialiased;
}}
.card {{
  width: 100%; max-width: 480px; background: var(--surface);
  border: 1px solid var(--line); border-radius: 16px;
  box-shadow: var(--shadow); padding: 34px 32px;
}}
.badge {{
  display: inline-flex; align-items: center; gap: 8px;
  font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 18px;
}}
.mark {{
  width: 26px; height: 26px; border-radius: 7px;
  background: var(--ink); color: var(--bg);
  display: inline-flex; align-items: center; justify-content: center;
}}
h1 {{
  margin: 0 0 12px; font-size: 22px; font-weight: 700;
  letter-spacing: -0.02em; line-height: 1.35;
}}
p {{
  margin: 0 0 14px; font-size: 15px; line-height: 1.75; color: var(--ink-body);
}}
.url-box {{
  margin: 18px 0 22px; padding: 12px 14px; border-radius: 10px;
  border: 1px solid var(--line); font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 14px; color: var(--ink); word-break: break-all;
}}
.cta {{
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  width: 100%; height: 44px; border-radius: 10px;
  background: var(--accent); color: var(--accent-ink);
  text-decoration: none; font-size: 15px; font-weight: 600;
  transition: opacity .15s;
}}
.cta:hover {{ opacity: 0.88; }}
.foot {{
  margin-top: 20px; padding-top: 16px; border-top: 1px solid var(--line);
  font-size: 12.5px; color: var(--muted); display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}}
.foot a {{ color: var(--muted); text-decoration: underline; text-underline-offset: 3px; }}
.foot a:hover {{ color: var(--ink); }}
</style>
</head>
<body>
  <main class="card">
    <div class="badge">
      <span class="mark" aria-hidden="true">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round">
          <path d="M5 7h14M5 12h9M5 17h12"/>
          <circle cx="18.5" cy="12" r="1.8" fill="currentColor" stroke="none"/>
        </svg>
      </span>
      <span>AI日报 · 站点迁移通知</span>
    </div>
    <h1>AI日报已迁移至全新站点</h1>
    <p>原 GitHub Pages 页面已停止更新。新版站点提供每日简报速览、跨日事件追踪、全量信号检索与趋势脉搏，欢迎更新书签。</p>
    <div class="url-box">{NEW_SITE_URL}</div>
    <a class="cta" href="{NEW_SITE_URL}">前往新站 aidaily.zhang.sarl →</a>
    <div class="foot">
      <span>每日 08:00 自动更新</span>
      <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 源码与归档仓库</a>
    </div>
  </main>
</body>
</html>
"""


def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    # 清理旧的静态产物，确保所有历史路径均落到 404.html 迁移提示页
    old_reports = DOCS_DIR / "reports"
    if old_reports.exists():
        shutil.rmtree(old_reports)
    for stale in ("daily-summary.html", "daily-summary.md"):
        p = DOCS_DIR / stale
        if p.exists():
            p.unlink()

    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS_DIR / "index.html").write_text(MIGRATION_HTML, encoding="utf-8")
    (DOCS_DIR / "404.html").write_text(MIGRATION_HTML, encoding="utf-8")
    print(f"Updated GitHub Pages migration notice in {DOCS_DIR}")


if __name__ == "__main__":
    main()
