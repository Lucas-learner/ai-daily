"""
AI日报前端模板（aidaily.zhang.sarl）。
自上而下的数字情报早报设计：
- 桌面端：极简吸顶顶栏（Masthead）+ 非对称双栏编辑部版式（左主读区 + 右侧持续关注与目录）
- 移动端：精简顶栏 + 底部固定 Tab 栏
- 全站零 Emoji（单色线框 SVG 图标 + 克制排版）
- 清晰字号阶梯：刊头 28px → 分区副标题 22px → 头条 19px / 核心 17.5px → 正文 15px
"""

from __future__ import annotations

import html as _html
from typing import Any


SITE_CSS = r"""
:root {
  color-scheme: light;
  --bg: #fafaf8;
  --surface: #fffefd;
  --surface-soft: #f4f3ef;
  --masthead: rgba(250, 250, 248, 0.88);
  --mobile-nav: rgba(255, 254, 253, 0.95);
  --ink: #1a1a1c;
  --ink-body: #343438;
  --muted: #6c6c72;
  --faint: #98989e;
  --line: rgba(26, 26, 28, 0.085);
  --line-strong: rgba(26, 26, 28, 0.16);
  --accent: #222426;
  --accent-ink: #ffffff;
  --nav-active: #ecebe6;

  --cat-models-bg: #edf3f9; --cat-models-ink: #233e5c;
  --cat-industry-bg: #f6f1ea; --cat-industry-ink: #5a422b;
  --cat-products-bg: #ecf5f0; --cat-products-ink: #264b3b;
  --cat-paper-bg: #f3eff9; --cat-paper-ink: #49346b;
  --cat-tip-bg: #f5efe4; --cat-tip-ink: #7a4e12;

  --grade-s-bg: #f9ecea; --grade-s-ink: #8f2d27; --grade-s-border: rgba(143, 45, 39, 0.22);
  --grade-a-bg: #f5efe4; --grade-a-ink: #7a4e12; --grade-a-border: rgba(122, 78, 18, 0.2);
  --grade-b-bg: #f1f2f0; --grade-b-ink: #5c5e63; --grade-b-border: rgba(26, 26, 28, 0.1);

  --signal-bg: #f4f3ee;
  --signal-border: #2c2f32;
  --toast-bg: rgba(26, 26, 28, 0.94); --toast-ink: #ffffff;
  --radius: 12px;
  --radius-sm: 8px;
  --shadow: 0 1px 2px rgba(20, 22, 24, 0.025), 0 6px 20px rgba(20, 22, 24, 0.03);
  --shadow-pop: 0 12px 34px rgba(20, 22, 24, 0.12);
  --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Hiragino Sans GB", "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg: #121314;
    --surface: #1a1b1d;
    --surface-soft: #222427;
    --masthead: rgba(18, 19, 20, 0.88);
    --mobile-nav: rgba(24, 25, 27, 0.95);
    --ink: #f0f0ee;
    --ink-body: #cccdcf;
    --muted: #9b9ca2;
    --faint: #6c6e74;
    --line: rgba(255, 255, 255, 0.09);
    --line-strong: rgba(255, 255, 255, 0.18);
    --accent: #e6e7e5;
    --accent-ink: #141516;
    --nav-active: #27292c;

    --cat-models-bg: rgba(104, 148, 196, 0.17); --cat-models-ink: #d2e3f5;
    --cat-industry-bg: rgba(181, 145, 108, 0.17); --cat-industry-ink: #ebd9c5;
    --cat-products-bg: rgba(98, 163, 132, 0.17); --cat-products-ink: #cbe8da;
    --cat-paper-bg: rgba(154, 126, 204, 0.18); --cat-paper-ink: #dfd3f7;
    --cat-tip-bg: rgba(208, 155, 76, 0.17); --cat-tip-ink: #ebc78a;

    --grade-s-bg: rgba(240, 128, 120, 0.15); --grade-s-ink: #f39a93; --grade-s-border: rgba(240, 128, 120, 0.28);
    --grade-a-bg: rgba(208, 155, 76, 0.15); --grade-a-ink: #ebc78a; --grade-a-border: rgba(208, 155, 76, 0.25);
    --grade-b-bg: rgba(255, 255, 255, 0.06); --grade-b-ink: #a2a3a8; --grade-b-border: rgba(255, 255, 255, 0.1);

    --signal-bg: #202225;
    --signal-border: #9da0a6;
    --toast-bg: rgba(42, 44, 48, 0.96); --toast-ink: #f5f5f3;
    --shadow: 0 1px 2px rgba(0, 0, 0, 0.28), 0 8px 24px rgba(0, 0, 0, 0.34);
    --shadow-pop: 0 14px 36px rgba(0, 0, 0, 0.52);
  }
}

:root[data-theme="dark"] {
  color-scheme: dark;
  --bg: #121314;
  --surface: #1a1b1d;
  --surface-soft: #222427;
  --masthead: rgba(18, 19, 20, 0.88);
  --mobile-nav: rgba(24, 25, 27, 0.95);
  --ink: #f0f0ee;
  --ink-body: #cccdcf;
  --muted: #9b9ca2;
  --faint: #6c6e74;
  --line: rgba(255, 255, 255, 0.09);
  --line-strong: rgba(255, 255, 255, 0.18);
  --accent: #e6e7e5;
  --accent-ink: #141516;
  --nav-active: #27292c;

  --cat-models-bg: rgba(104, 148, 196, 0.17); --cat-models-ink: #d2e3f5;
  --cat-industry-bg: rgba(181, 145, 108, 0.17); --cat-industry-ink: #ebd9c5;
  --cat-products-bg: rgba(98, 163, 132, 0.17); --cat-products-ink: #cbe8da;
  --cat-paper-bg: rgba(154, 126, 204, 0.18); --cat-paper-ink: #dfd3f7;
  --cat-tip-bg: rgba(208, 155, 76, 0.17); --cat-tip-ink: #ebc78a;

  --grade-s-bg: rgba(240, 128, 120, 0.15); --grade-s-ink: #f39a93; --grade-s-border: rgba(240, 128, 120, 0.28);
  --grade-a-bg: rgba(208, 155, 76, 0.15); --grade-a-ink: #ebc78a; --grade-a-border: rgba(208, 155, 76, 0.25);
  --grade-b-bg: rgba(255, 255, 255, 0.06); --grade-b-ink: #a2a3a8; --grade-b-border: rgba(255, 255, 255, 0.1);

  --signal-bg: #202225;
  --signal-border: #9da0a6;
  --toast-bg: rgba(42, 44, 48, 0.96); --toast-ink: #f5f5f3;
  --shadow: 0 1px 2px rgba(0, 0, 0, 0.28), 0 8px 24px rgba(0, 0, 0, 0.34);
  --shadow-pop: 0 14px 36px rgba(0, 0, 0, 0.52);
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
html, body {
  margin: 0; min-height: 100%; background: var(--bg); color: var(--ink);
  font-family: var(--font-sans); -webkit-font-smoothing: antialiased;
  letter-spacing: -0.008em; line-height: 1.65;
}
a { color: var(--ink); text-decoration: underline; text-decoration-color: var(--line-strong); text-underline-offset: 3px; }
a:hover { text-decoration-color: var(--ink); }
button, input {
  font: inherit; font-size: 13px; color: var(--ink);
  border: 1px solid var(--line-strong); background: var(--surface);
  border-radius: var(--radius-sm); padding: 6px 10px;
}
button { cursor: pointer; transition: background .14s, border-color .14s, color .14s, opacity .14s; }
button:hover { background: var(--surface-soft); }
button:disabled { opacity: 0.38; cursor: not-allowed; }

/* 极简吸顶顶栏（Masthead） */
.masthead {
  position: sticky; top: 0; z-index: 50;
  background: var(--masthead);
  backdrop-filter: blur(18px) saturate(120%);
  -webkit-backdrop-filter: blur(18px) saturate(120%);
  border-bottom: 1px solid var(--line);
}
.masthead-inner {
  max-width: 1140px; margin: 0 auto; height: 54px;
  padding: 0 clamp(16px, 3vw, 32px);
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
}
.brand {
  display: inline-flex; align-items: center; gap: 9px;
  border: 0; background: transparent; padding: 0; text-align: left;
}
.brand:hover { background: transparent; }
.brand-mark {
  width: 24px; height: 24px; border-radius: 6px;
  background: var(--ink); color: var(--bg);
  display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.brand-title { font-size: 16px; font-weight: 700; letter-spacing: -0.02em; color: var(--ink); }
.brand-edition {
  font-size: 12px; color: var(--faint); font-weight: 500;
  padding-left: 9px; border-left: 1px solid var(--line-strong);
  font-variant-numeric: tabular-nums;
}

.top-nav { display: flex; align-items: center; gap: 4px; }
.nav-tab {
  border: 0; background: transparent; color: var(--muted);
  height: 34px; padding: 0 13px; border-radius: 999px;
  font-size: 14px; font-weight: 500;
  display: inline-flex; align-items: center; gap: 6px;
}
.nav-tab:hover { color: var(--ink); background: var(--surface-soft); }
.nav-tab.active { color: var(--ink); background: var(--nav-active); font-weight: 600; }

.masthead-tools { display: flex; align-items: center; gap: 4px; }
.icon-btn {
  width: 32px; height: 32px; border-radius: 8px; border: 0; background: transparent;
  color: var(--muted); padding: 0;
  display: inline-flex; align-items: center; justify-content: center;
  text-decoration: none;
}
.icon-btn:hover { color: var(--ink); background: var(--surface-soft); }

/* 移动端底部导航栏（桌面端隐藏） */
.mobile-bar { display: none; }

/* 主容器 */
.page-wrap {
  max-width: 1140px; margin: 0 auto;
  padding: 28px clamp(16px, 3vw, 32px) 72px;
}
.page-wrap-mid { max-width: 980px; margin: 0 auto; }

/* 非对称双栏编辑部版式 */
.editorial-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 44px;
  align-items: start;
}
.editorial-grid.no-rail { grid-template-columns: minmax(0, 820px); justify-content: center; }
.editorial-main { min-width: 0; }
.editorial-rail {
  position: sticky; top: 76px;
  display: grid; gap: 22px;
  max-height: calc(100dvh - 96px);
  overflow-y: auto;
  padding-right: 2px;
}

/* 刊头（Edition Header） */
.edition-head {
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line-strong);
  margin-bottom: 22px;
}
.edition-top {
  display: flex; flex-wrap: wrap; align-items: baseline;
  justify-content: space-between; gap: 12px;
}
.edition-date {
  margin: 0; font-size: 28px; font-weight: 750;
  letter-spacing: -0.025em; line-height: 1.2; color: var(--ink);
  font-variant-numeric: tabular-nums;
}
.edition-weekday { font-size: 15px; font-weight: 500; color: var(--muted); margin-left: 8px; }
.edition-coverage { margin: 8px 0 0; font-size: 13px; color: var(--muted); }

.edition-controls {
  display: flex; flex-wrap: wrap; align-items: center;
  justify-content: space-between; gap: 10px;
  margin-top: 14px;
}
.stepper { position: relative; display: inline-flex; align-items: center; gap: 4px; }
.btn-xs {
  display: inline-flex; align-items: center; gap: 5px;
  height: 30px; padding: 0 10px; font-size: 12.5px; font-weight: 500;
  border-radius: 7px; border: 1px solid var(--line-strong);
  background: var(--surface); color: var(--ink-body);
}
.btn-xs:hover { color: var(--ink); background: var(--surface-soft); }
.btn-xs-ghost {
  border-color: transparent; background: transparent; color: var(--muted);
}
.btn-xs-ghost:hover { color: var(--ink); background: var(--surface-soft); }

/* 清晰直观的二段切换：[ 全文 | 仅看信号 ] */
.seg-control {
  display: inline-flex; align-items: center;
  background: var(--surface-soft); border: 1px solid var(--line);
  border-radius: 8px; padding: 2px;
}
.seg-btn {
  border: 0; background: transparent; color: var(--muted);
  height: 26px; padding: 0 10px; border-radius: 6px;
  font-size: 12.5px; font-weight: 500;
}
.seg-btn:hover { color: var(--ink); background: transparent; }
.seg-btn[aria-pressed="true"] {
  background: var(--surface); color: var(--ink); font-weight: 600;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
}

.pop-menu {
  position: absolute; top: calc(100% + 6px); left: 0; z-index: 60;
  width: min(350px, 88vw); max-height: 64vh; overflow-y: auto;
  background: var(--surface); border: 1px solid var(--line-strong);
  border-radius: var(--radius); box-shadow: var(--shadow-pop);
  padding: 8px;
}
.pop-month-label {
  font-size: 11.5px; font-weight: 650; color: var(--muted);
  padding: 8px 8px 4px; position: sticky; top: 0; background: var(--surface);
}
.pop-day-btn {
  width: 100%; border: 0; background: transparent; text-align: left;
  padding: 7px 9px; border-radius: 7px; display: grid; gap: 2px;
}
.pop-day-btn:hover { background: var(--surface-soft); }
.pop-day-btn.active { background: var(--nav-active); }
.pop-day-top { display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; color: var(--ink); font-variant-numeric: tabular-nums; }
.pop-day-counts { font-size: 11.5px; color: var(--muted); font-weight: 400; }
.pop-day-tldr { font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* 今日洞察（编者按：去卡片化，用排版与留白定调） */
.lead-insight {
  padding: 4px 0 24px;
  border-bottom: 1px solid var(--line);
  margin-bottom: 28px;
}
.lead-kicker {
  font-size: 12px; font-weight: 650; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 10px;
}
.lead-tldr {
  margin: 0 0 12px;
  font-size: 20px; font-weight: 700; color: var(--ink);
  line-height: 1.48; letter-spacing: -0.015em;
}
.lead-body {
  font-size: 15px; color: var(--ink-body); line-height: 1.82;
}
.lead-body p { margin: 0 0 10px; }
.lead-body p:last-child { margin-bottom: 0; }
.lead-meta-bar {
  display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px;
  margin-top: 14px; font-size: 12.5px; color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.lead-meta-link {
  border: 0; background: transparent; padding: 0; color: var(--ink);
  font-size: 12.5px; font-weight: 550; text-decoration: underline;
  text-decoration-color: var(--line-strong); text-underline-offset: 3px;
}
.lead-meta-link:hover { background: transparent; text-decoration-color: var(--ink); }

/* 分区副标题：显著大于正文（22px） */
.sec-head {
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px;
  margin: 34px 0 16px;
  padding-bottom: 10px;
  border-bottom: 1.5px solid var(--ink);
}
.sec-head.first { margin-top: 0; }
.sec-heading {
  margin: 0; font-size: 22px; font-weight: 750;
  letter-spacing: -0.02em; color: var(--ink); line-height: 1.25;
}
.sec-count {
  font-size: 12.5px; font-weight: 500; color: var(--muted);
  font-variant-numeric: tabular-nums;
}

/* 层级一：头条（高权重编辑卡片） */
.headline-list { display: grid; gap: 16px; }
.headline-card {
  background: var(--surface);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 22px 24px;
}
.lead-title {
  margin: 0; font-size: 19px; font-weight: 700; color: var(--ink);
  line-height: 1.42; letter-spacing: -0.015em;
}

/* 层级二：核心动态（无边框分割线排版，降低卡片堆叠疲劳） */
.core-list { display: grid; }
.core-entry {
  padding: 20px 0;
  border-bottom: 1px solid var(--line);
}
.core-entry:first-child { padding-top: 4px; }
.core-entry:last-child { border-bottom: 0; }
.core-title-row { display: flex; align-items: baseline; gap: 10px; }
.core-num {
  font-family: var(--font-mono); font-size: 12.5px; font-weight: 600;
  color: var(--faint); flex-shrink: 0;
}
.core-title {
  margin: 0; font-size: 17.5px; font-weight: 650; color: var(--ink);
  line-height: 1.45; letter-spacing: -0.012em;
}

.story-meta {
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
  margin-top: 9px; font-size: 12px; color: var(--muted);
}
.source-pill {
  display: inline-flex; align-items: center; gap: 3px;
  padding: 2px 8px; border-radius: 999px;
  background: var(--surface-soft); color: var(--ink-body);
  text-decoration: none; font-size: 12px; font-weight: 500;
  border: 1px solid var(--line);
}
.source-pill:hover { background: var(--nav-active); color: var(--ink); text-decoration: none; }
.story-time { font-size: 12px; color: var(--faint); margin-left: 2px; }

.story-body {
  margin-top: 12px;
  font-size: 15px; color: var(--ink-body); line-height: 1.82;
}
.story-body p { margin: 0 0 10px; }
.story-body p:last-child { margin-bottom: 0; }

.signal-box {
  margin-top: 13px;
  padding: 11px 14px;
  background: var(--signal-bg);
  border-left: 2.5px solid var(--signal-border);
  border-radius: 0 8px 8px 0;
  font-size: 14px; color: var(--ink-body); line-height: 1.75;
}
.signal-label { font-weight: 700; color: var(--ink); margin-right: 4px; }

/* 仅看信号模式 */
.skim-mode .story-entry:not(.expanded) .story-body { display: none; }
.expand-btn {
  display: none; margin-top: 8px; padding: 2px 0;
  border: 0; background: transparent; color: var(--muted); font-size: 12.5px;
}
.skim-mode .expand-btn { display: inline-flex; align-items: center; gap: 4px; }
.expand-btn:hover { color: var(--ink); background: transparent; text-decoration: underline; }

/* 层级三：其他要闻（高密度电讯列表） */
.brief-list { display: grid; }
.brief-row {
  padding: 12px 0;
  border-bottom: 1px solid var(--line);
  font-size: 14.5px; line-height: 1.72; color: var(--ink-body);
}
.brief-row:first-child { padding-top: 2px; }
.brief-row:last-child { border-bottom: 0; }
.brief-row strong { color: var(--ink); font-weight: 650; }
.brief-row a { color: var(--muted); font-size: 13px; }
.brief-row a:hover { color: var(--ink); }

/* 右侧上下文栏（持续关注 + 本期导航 + 近期期数） */
.rail-block { display: grid; gap: 10px; }
.rail-head {
  display: flex; align-items: center; justify-content: space-between;
  padding-bottom: 7px; border-bottom: 1px solid var(--line-strong);
}
.rail-title { margin: 0; font-size: 13px; font-weight: 700; color: var(--ink); letter-spacing: 0.01em; }
.rail-more { border: 0; background: transparent; padding: 0; font-size: 12px; color: var(--muted); }
.rail-more:hover { color: var(--ink); background: transparent; text-decoration: underline; }

.rail-storyline {
  padding: 10px 0; border-bottom: 1px solid var(--line);
  text-align: left; border-top: 0; border-left: 0; border-right: 0;
  border-radius: 0; background: transparent; display: grid; gap: 5px; width: 100%;
}
.rail-storyline:last-child { border-bottom: 0; }
.rail-storyline:hover { background: transparent; }
.rail-storyline:hover .rail-sl-title { text-decoration: underline; }
.rail-sl-meta { display: flex; justify-content: space-between; font-size: 11.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
.rail-sl-span { color: var(--cat-industry-ink); background: var(--cat-industry-bg); padding: 0 6px; border-radius: 999px; font-weight: 600; }
.rail-sl-title { font-size: 13.5px; font-weight: 650; color: var(--ink); line-height: 1.4; }
.rail-sl-reason { font-size: 12.5px; color: var(--muted); line-height: 1.6; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }

.rail-toc { display: grid; gap: 3px; }
.rail-toc a {
  display: flex; justify-content: space-between; align-items: center;
  padding: 5px 8px; border-radius: 7px; font-size: 13px;
  color: var(--muted); text-decoration: none;
}
.rail-toc a:hover { color: var(--ink); background: var(--surface-soft); }

.rail-recent { display: grid; gap: 2px; }
.rail-recent-btn {
  border: 0; background: transparent; text-align: left;
  padding: 7px 8px; border-radius: 7px; display: grid; gap: 2px; width: 100%;
}
.rail-recent-btn:hover { background: var(--surface-soft); }
.rail-recent-btn.active { background: var(--nav-active); }
.rail-recent-date { font-size: 12.5px; font-weight: 600; color: var(--ink); font-variant-numeric: tabular-nums; }
.rail-recent-tldr { font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* 历史兼容 Markdown 正文 */
.prose-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 24px 28px;
  font-size: 15px; line-height: 1.82; color: var(--ink-body);
}
.prose-card h1, .prose-card h2, .prose-card h3 { color: var(--ink); letter-spacing: -0.015em; }
.prose-card h2 { font-size: 20px; margin: 1.5em 0 0.6em; padding-top: 0.8em; border-top: 1px solid var(--line); }
.prose-card h2:first-child { margin-top: 0; padding-top: 0; border-top: 0; }
.prose-card h3 { font-size: 17px; margin: 1.2em 0 0.45em; }
.prose-card ul, .prose-card ol { padding-left: 1.4em; }
.prose-card li { margin: 0.4em 0; }
.prose-card table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 13.5px; }
.prose-card th, .prose-card td { border: 1px solid var(--line-strong); padding: 8px 10px; text-align: left; }
.prose-card th { background: var(--surface-soft); color: var(--ink); }

/* 视图 2：信号检索 */
.view-header {
  display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between;
  gap: 10px; margin-bottom: 18px; padding-bottom: 14px; border-bottom: 1px solid var(--line-strong);
}
.view-title { margin: 0; font-size: 26px; font-weight: 750; letter-spacing: -0.025em; color: var(--ink); }
.view-sub { font-size: 13px; color: var(--muted); }

.search-wrap { position: relative; margin-bottom: 12px; }
.search-input {
  width: 100%; height: 42px; border-radius: 10px;
  background: var(--surface); border: 1px solid var(--line-strong);
  padding: 0 38px 0 38px; font-size: 14px; outline: none;
}
.search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--line); }
.search-icon { position: absolute; left: 13px; top: 50%; transform: translateY(-50%); color: var(--muted); pointer-events: none; display: inline-flex; }
.search-clear { position: absolute; right: 6px; top: 50%; transform: translateY(-50%); border: 0; background: transparent; color: var(--muted); padding: 4px 8px; font-size: 15px; }

.chip-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 10px; }
.chip {
  border-radius: 999px; padding: 4px 11px; font-size: 12.5px; font-weight: 500;
  border: 1px solid var(--line); background: var(--surface); color: var(--muted);
}
.chip:hover { color: var(--ink); background: var(--surface-soft); }
.chip[aria-pressed="true"] { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
.chip-sep { width: 1px; height: 14px; background: var(--line-strong); margin: 0 3px; }

.item-list { display: grid; border-top: 1px solid var(--line); margin-top: 8px; }
.item-row {
  display: grid; grid-template-columns: auto minmax(0, 1fr) auto;
  gap: 12px; align-items: center;
  padding: 12px 4px; border-bottom: 1px solid var(--line);
}
.item-row:hover { background: var(--surface-soft); }
.grade-badge {
  width: 24px; height: 24px; border-radius: 6px;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 11.5px; font-weight: 700; border: 1px solid transparent;
}
.grade-S { background: var(--grade-s-bg); color: var(--grade-s-ink); border-color: var(--grade-s-border); }
.grade-A { background: var(--grade-a-bg); color: var(--grade-a-ink); border-color: var(--grade-a-border); }
.grade-B, .grade-C { background: var(--grade-b-bg); color: var(--grade-b-ink); border-color: var(--grade-b-border); }
.item-main { min-width: 0; display: grid; gap: 4px; }
.item-title { font-size: 15px; font-weight: 600; color: var(--ink); text-decoration: none; line-height: 1.42; }
.item-title:hover { text-decoration: underline; }
.item-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; font-size: 12px; color: var(--muted); }
.cat-tag { padding: 1px 7px; border-radius: 999px; font-size: 11.5px; font-weight: 550; }
.cat-ai-models { background: var(--cat-models-bg); color: var(--cat-models-ink); }
.cat-industry { background: var(--cat-industry-bg); color: var(--cat-industry-ink); }
.cat-ai-products { background: var(--cat-products-bg); color: var(--cat-products-ink); }
.cat-paper { background: var(--cat-paper-bg); color: var(--cat-paper-ink); }
.cat-tip { background: var(--cat-tip-bg); color: var(--cat-tip-ink); }
.unsel-tag { font-size: 11px; color: var(--faint); border: 1px dashed var(--line-strong); padding: 0 6px; border-radius: 999px; }
.day-jump-btn {
  font-size: 12px; color: var(--muted); padding: 4px 9px; border-radius: 7px;
  border: 1px solid var(--line); background: var(--surface); font-variant-numeric: tabular-nums;
}
.day-jump-btn:hover { color: var(--ink); border-color: var(--line-strong); }
.load-more-wrap { display: flex; justify-content: center; margin: 20px 0; }

/* 视图 3：复盘与脉络 */
.kpi-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px; margin-bottom: 16px;
}
.kpi-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 14px 16px;
}
.kpi-label { font-size: 12px; color: var(--muted); }
.kpi-val { font-size: 25px; font-weight: 700; color: var(--ink); letter-spacing: -0.025em; margin-top: 3px; font-variant-numeric: tabular-nums; }
.kpi-sub { font-size: 12px; color: var(--faint); margin-top: 2px; }

.panel-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 18px 20px; margin-bottom: 14px;
}
.panel-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; margin-bottom: 14px; }
.panel-title { margin: 0; font-size: 15.5px; font-weight: 700; color: var(--ink); }
.panel-hint { font-size: 12px; color: var(--muted); }

.pulse-chart { display: flex; align-items: flex-end; gap: 4px; height: 116px; padding-top: 8px; overflow-x: auto; }
.pulse-col {
  flex: 1 0 11px; min-width: 10px; max-width: 24px;
  display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
  height: 100%; border: 0; background: transparent; padding: 0;
}
.pulse-bar {
  width: 100%; border-radius: 3px 3px 1px 1px;
  background: var(--line-strong); opacity: 0.78;
  display: flex; flex-direction: column; justify-content: flex-end; overflow: hidden;
}
.pulse-col:hover .pulse-bar { opacity: 1; }
.pulse-bar-s { background: var(--grade-s-ink); width: 100%; }
.pulse-bar-sel { background: var(--accent); width: 100%; opacity: 0.7; }
.pulse-axis { display: flex; justify-content: space-between; margin-top: 8px; font-size: 11.5px; color: var(--faint); font-variant-numeric: tabular-nums; }

.two-col { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; }
.bar-list { display: grid; gap: 9px; }
.bar-row { display: grid; grid-template-columns: 104px minmax(0, 1fr) 40px; align-items: center; gap: 10px; font-size: 13px; }
.bar-btn { border: 0; background: transparent; padding: 0; text-align: left; color: var(--ink-body); font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar-btn:hover { color: var(--ink); text-decoration: underline; background: transparent; }
.bar-track { height: 7px; background: var(--surface-soft); border-radius: 999px; overflow: hidden; }
.bar-fill { height: 100%; background: var(--accent); border-radius: 999px; opacity: 0.8; }
.bar-num { text-align: right; font-size: 12.5px; color: var(--muted); font-variant-numeric: tabular-nums; }

.storyline-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; }
.storyline-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 15px 17px;
  display: grid; gap: 7px; cursor: pointer; text-align: left;
  transition: border-color .14s;
}
.storyline-card:hover { border-color: var(--line-strong); }
.storyline-card-top { display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }
.storyline-card-title { font-size: 15.5px; font-weight: 650; color: var(--ink); line-height: 1.4; }
.storyline-card-reason { font-size: 13.5px; color: var(--ink-body); line-height: 1.68; }

.toast {
  position: fixed; right: 20px; bottom: 22px; z-index: 90;
  background: var(--toast-bg); color: var(--toast-ink);
  padding: 10px 15px; border-radius: 9px; font-size: 13px; font-weight: 500;
  box-shadow: var(--shadow-pop); opacity: 0; pointer-events: none;
  transform: translateY(8px); transition: opacity .18s, transform .18s;
}
.toast.show { opacity: 1; transform: translateY(0); }
.empty-state {
  text-align: center; padding: 44px 18px; color: var(--muted); font-size: 14px;
  border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface);
}
.back-top {
  position: fixed; right: 20px; bottom: 24px; z-index: 40;
  width: 36px; height: 36px; border-radius: 50%;
  border: 1px solid var(--line-strong); background: var(--surface); color: var(--ink);
  box-shadow: var(--shadow); display: inline-flex; align-items: center; justify-content: center;
  opacity: 0; visibility: hidden; transition: opacity .18s, visibility .18s;
}
.back-top.show { opacity: 1; visibility: visible; }

/* 平板与移动端适配：底部切换栏 */
@media (max-width: 960px) {
  .editorial-grid { grid-template-columns: 1fr; gap: 28px; }
  .editorial-rail { position: static; max-height: none; overflow: visible; border-top: 1px solid var(--line-strong); padding-top: 22px; }
}
@media (max-width: 820px) {
  .top-nav, .brand-edition { display: none; }
  .masthead-inner { height: 48px; }
  .mobile-bar {
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 70;
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px;
    padding: 6px 10px calc(6px + env(safe-area-inset-bottom, 0px));
    background: var(--mobile-nav); border-top: 1px solid var(--line);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
  }
  .mobile-tab {
    border: 0; background: transparent; color: var(--muted);
    height: 46px; border-radius: 9px; padding: 4px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px;
    font-size: 11px; font-weight: 500;
  }
  .mobile-tab.active { color: var(--ink); background: var(--nav-active); font-weight: 600; }
  .page-wrap { padding: 18px 15px calc(82px + env(safe-area-inset-bottom, 0px)); }
  .edition-date { font-size: 23px; }
  .sec-heading { font-size: 20px; }
  .lead-tldr { font-size: 18px; }
  .headline-card { padding: 16px 17px; }
  .item-row { grid-template-columns: auto minmax(0, 1fr); }
  .item-side { grid-column: 2; justify-self: start; }
  .back-top { bottom: calc(74px + env(safe-area-inset-bottom, 0px)); right: 14px; }
  .toast { bottom: calc(74px + env(safe-area-inset-bottom, 0px)); right: 14px; left: 14px; text-align: center; }
}
"""

SITE_JS = r"""
(function () {
  const CAT_LABELS = {
    'industry': '产业动态',
    'ai-models': '前沿模型',
    'ai-products': '产品应用',
    'paper': '学术论文',
    'tip': '效率技巧'
  };
  const WEEKDAYS = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];

  const THEME_ICONS = {
    auto: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 3v18"/><path d="M12 3a9 9 0 0 1 0 18" fill="currentColor" fill-opacity="0.2"/></svg>',
    light: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>',
    dark: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
  };

  const storage = {
    getItem(key) { try { return window.localStorage.getItem(key); } catch { return null; } },
    setItem(key, value) { try { window.localStorage.setItem(key, value); } catch {} }
  };
  const state = {
    manifest: null,
    monthCache: {},
    itemsCache: null,
    summariesCache: null,
    view: 'daily',
    currentDate: '',
    skimMode: storage.getItem('aidaily-skim') === '1',
    summaryMonth: '',
    archive: {
      q: '',
      grade: 'all',
      cat: 'all',
      scope: 'selected',
      range: '30',
      limit: 50
    }
  };

  // --- Theme ---
  const themeBtn = document.getElementById('theme-toggle');
  function applyTheme(t) {
    if (t === 'auto') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', t);
    if (themeBtn) {
      themeBtn.innerHTML = THEME_ICONS[t] || THEME_ICONS.auto;
      const tip = t === 'dark' ? '当前：深色主题（点击切换）' : t === 'light' ? '当前：浅色主题（点击切换）' : '当前：跟随系统（点击切换）';
      themeBtn.title = tip;
      themeBtn.setAttribute('aria-label', tip);
    }
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const cur = storage.getItem('aidaily-theme') || 'auto';
      const next = cur === 'auto' ? 'light' : cur === 'light' ? 'dark' : 'auto';
      storage.setItem('aidaily-theme', next);
      applyTheme(next);
      showToast(next === 'dark' ? '已切换至深色主题' : next === 'light' ? '已切换至浅色主题' : '已设为跟随系统主题');
    });
    applyTheme(storage.getItem('aidaily-theme') || 'auto');
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2200);
  }

  function esc(str) {
    return String(str || '').replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
  }
  function formatCnDate(iso) {
    if (!iso) return { text: '', weekday: '' };
    const [y, m, d] = iso.split('-').map(Number);
    const dt = new Date(y, m - 1, d);
    return { text: `${y} 年 ${m} 月 ${d} 日`, weekday: WEEKDAYS[dt.getDay()] || '' };
  }
  async function fetchJson(url) {
    const res = await fetch(url, { cache: 'no-store' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  }
  async function loadMonth(ym) {
    if (state.monthCache[ym]) return state.monthCache[ym];
    const data = await fetchJson(`data/days/${ym}.json`);
    state.monthCache[ym] = data;
    return data;
  }
  async function loadItems() {
    if (state.itemsCache) return state.itemsCache;
    state.itemsCache = await fetchJson('data/items.json');
    return state.itemsCache;
  }
  async function loadSummaries() {
    if (state.summariesCache) return state.summariesCache;
    state.summariesCache = await fetchJson('data/summaries.json');
    return state.summariesCache;
  }

  function setActiveNav(view) {
    document.querySelectorAll('[data-nav-view]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.navView === view);
    });
    ['daily', 'archive', 'review'].forEach(v => {
      const sec = document.getElementById(`view-${v}`);
      if (sec) sec.hidden = (v !== view);
    });
  }

  function updateHash(hash) {
    if (location.hash !== hash) history.replaceState(null, '', hash);
  }

  async function navigate(view, opts = {}) {
    state.view = view;
    setActiveNav(view);
    if (view === 'daily') {
      const target = opts.date || state.currentDate || state.manifest.latest_date;
      state.currentDate = state.manifest.dates.includes(target) ? target : state.manifest.latest_date;
      if (opts.latest) {
        history.replaceState(null, '', location.pathname + location.search);
      } else {
        updateHash(`#day/${state.currentDate}`);
      }
      await renderDailyView(state.currentDate);
    } else if (view === 'archive') {
      if (opts.q !== undefined) state.archive.q = opts.q;
      if (opts.cat !== undefined) state.archive.cat = opts.cat;
      if (opts.grade !== undefined) state.archive.grade = opts.grade;
      if (opts.scope !== undefined) state.archive.scope = opts.scope;
      if (opts.range !== undefined) state.archive.range = opts.range;
      state.archive.limit = 50;
      updateHash('#archive');
      await renderArchiveView();
    } else if (view === 'review') {
      if (opts.month) state.summaryMonth = opts.month;
      updateHash(state.summaryMonth ? `#review/${state.summaryMonth}` : '#review');
      await renderReviewView();
    }
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  async function handleHash() {
    if (!state.manifest) return;
    const raw = (location.hash || '').replace(/^#/, '');
    if (!raw || raw.startsWith('day/')) {
      const d = raw.startsWith('day/') ? raw.slice(4) : state.manifest.latest_date;
      await navigate('daily', { date: d, latest: !raw });
    } else if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) {
      await navigate('daily', { date: raw });
    } else if (raw.startsWith('archive')) {
      await navigate('archive');
    } else if (raw === 'review' || raw.startsWith('review/') || raw === 'storylines' || raw === 'trends') {
      const m = raw.includes('/') ? raw.split('/')[1] : '';
      await navigate('review', { month: m });
    } else {
      await navigate('daily', { date: state.manifest.latest_date });
    }
  }

  // --- Daily Briefing ---
  function renderSources(sources, time) {
    const pills = (sources || []).map(s => s.url
      ? `<a class="source-pill" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)}</a>`
      : `<span class="source-pill">${esc(s.name)}</span>`
    ).join('');
    const t = time ? `<span class="story-time">${esc(time)}</span>` : '';
    return `<div class="story-meta">${pills}${t}</div>`;
  }

  function renderHeadlineCard(st) {
    const signalHtml = st.signal_html
      ? `<div class="signal-box"><span class="signal-label">信号：</span>${st.signal_html}</div>`
      : '';
    return `
      <article class="headline-card story-entry">
        <h3 class="lead-title">${esc(st.title)}</h3>
        ${renderSources(st.sources, st.time)}
        ${st.body_html ? `<div class="story-body">${st.body_html}</div>` : ''}
        ${st.body_html ? `<button type="button" class="expand-btn" data-expand-story>展开正文</button>` : ''}
        ${signalHtml}
      </article>
    `;
  }

  function renderCoreEntry(st, index) {
    const num = String(index + 1).padStart(2, '0');
    const signalHtml = st.signal_html
      ? `<div class="signal-box"><span class="signal-label">信号：</span>${st.signal_html}</div>`
      : '';
    return `
      <article class="core-entry story-entry">
        <div class="core-title-row">
          <span class="core-num">${num}</span>
          <h3 class="core-title">${esc(st.title)}</h3>
        </div>
        ${renderSources(st.sources, st.time)}
        ${st.body_html ? `<div class="story-body">${st.body_html}</div>` : ''}
        ${st.body_html ? `<button type="button" class="expand-btn" data-expand-story>展开正文</button>` : ''}
        ${signalHtml}
      </article>
    `;
  }

  function syncSkimUI() {
    const main = document.getElementById('daily-main');
    if (main) main.classList.toggle('skim-mode', state.skimMode);
    document.getElementById('seg-full').setAttribute('aria-pressed', !state.skimMode ? 'true' : 'false');
    document.getElementById('seg-signal').setAttribute('aria-pressed', state.skimMode ? 'true' : 'false');
  }

  function renderDailyRail() {
    const rail = document.getElementById('daily-rail');
    const grid = document.getElementById('editorial-grid');
    const activeHl = state.manifest.highlights.active || [];

    if (!activeHl.length) {
      rail.hidden = true;
      if (grid) grid.classList.add('no-rail');
      return;
    }

    rail.hidden = false;
    if (grid) grid.classList.remove('no-rail');
    rail.innerHTML = `
      <div class="rail-block">
        <div class="rail-head">
          <h2 class="rail-title">近 7 天持续关注</h2>
        </div>
        <div>
          ${activeHl.map(h => `
            <button type="button" class="rail-storyline" data-jump-date="${esc(h.report_date)}">
              <div class="rail-sl-meta">
                <span class="rail-sl-span">追踪 ${h.span_days} 天</span>
                <span>更新 ${esc(h.updated_date.slice(5))}</span>
              </div>
              <div class="rail-sl-title">${esc(h.title)}</div>
              <div class="rail-sl-reason">${esc(h.reason)}</div>
            </button>
          `).join('')}
        </div>
      </div>
    `;
    rail.querySelectorAll('[data-jump-date]').forEach(el => {
      el.addEventListener('click', () => navigate('daily', { date: el.dataset.jumpDate }));
    });
  }

  async function renderDailyView(dayDate) {
    const main = document.getElementById('daily-main');
    const meta = state.manifest.date_meta[dayDate];
    if (!meta) return;

    const dt = formatCnDate(dayDate);
    document.getElementById('edition-date-text').innerHTML = `${esc(dt.text)}<span class="edition-weekday">${esc(dt.weekday)}</span>`;
    document.getElementById('date-picker-label').textContent = dayDate;

    const idx = state.manifest.dates.indexOf(dayDate);
    document.getElementById('btn-prev-day').disabled = (idx >= state.manifest.dates.length - 1);
    document.getElementById('btn-next-day').disabled = (idx <= 0);
    document.getElementById('btn-latest-day').hidden = (dayDate === state.manifest.latest_date);

    syncSkimUI();
    main.innerHTML = `<div class="empty-state">正在加载 ${esc(dayDate)} 日报…</div>`;

    const monthData = await loadMonth(meta.month);
    if (state.currentDate !== dayDate) return;
    const day = monthData.days[dayDate];
    if (!day) {
      main.innerHTML = `<div class="empty-state">未找到 ${esc(dayDate)} 的日报内容。</div>`;
      return;
    }

    document.getElementById('edition-coverage').textContent = day.coverage || `归档期数 · ${dayDate}`;
    renderDailyRail();

    let html = '';

    if (day.structured && (day.insight.tldr || day.insight.body_html)) {
      const st = day.item_stats;
      const metaParts = [];
      if (day.headlines.length) metaParts.push(`头条 ${day.headlines.length}`);
      if (day.core.length) metaParts.push(`核心 ${day.core.length}`);
      if (day.briefs.length) metaParts.push(`要闻 ${day.briefs.length}`);
      html += `
        <section class="lead-insight" id="sec-insight">
          <div class="lead-kicker">今日洞察</div>
          ${day.insight.tldr ? `<p class="lead-tldr">${esc(day.insight.tldr)}</p>` : ''}
          ${day.insight.body_html ? `<div class="lead-body">${day.insight.body_html}</div>` : ''}
          <div class="lead-meta-bar">
            <span>${metaParts.join(' · ')}</span>
            ${st ? `<button type="button" class="lead-meta-link" data-open-day-items="${esc(dayDate)}">查看当日采集池（${st.total} 条 / S 级 ${st.s_count} 条）</button>` : ''}
          </div>
        </section>
      `;
    }

    if (day.structured) {
      if (day.headlines.length) {
        html += `
          <div class="sec-head first" id="sec-headlines">
            <h2 class="sec-heading">头条</h2>
            <span class="sec-count">${day.headlines.length} 条</span>
          </div>
          <div class="headline-list">
            ${day.headlines.map(renderHeadlineCard).join('')}
          </div>
        `;
      }
      if (day.core.length) {
        if (!day.headlines.length) {
          const leadCore = day.core.slice(0, 2);
          const restCore = day.core.slice(2);
          html += `
            <div class="sec-head first" id="sec-core">
              <h2 class="sec-heading">今日重点</h2>
              <span class="sec-count">${day.core.length} 条 · 本期无 S 级头条</span>
            </div>
            <div class="headline-list">
              ${leadCore.map(renderHeadlineCard).join('')}
            </div>
            ${restCore.length ? `<div class="core-list">${restCore.map((st, i) => renderCoreEntry(st, i + leadCore.length)).join('')}</div>` : ''}
          `;
        } else {
          html += `
            <div class="sec-head" id="sec-core">
              <h2 class="sec-heading">核心动态</h2>
              <span class="sec-count">${day.core.length} 条</span>
            </div>
            <div class="core-list">
              ${day.core.map((st, i) => renderCoreEntry(st, i)).join('')}
            </div>
          `;
        }
      }
      if (day.briefs.length) {
        html += `
          <div class="sec-head" id="sec-briefs">
            <h2 class="sec-heading">${day.headlines.length || day.core.length ? '其他要闻' : '今日重点'}</h2>
            <span class="sec-count">${day.briefs.length} 条</span>
          </div>
          <div class="brief-list">
            ${day.briefs.map(b => `<div class="brief-row">${b.raw_html}</div>`).join('')}
          </div>
        `;
      }
    } else {
      html += `<article class="prose-card">${day.fallback_html}</article>`;
    }

    main.innerHTML = html;

    main.querySelectorAll('[data-open-day-items]').forEach(el => {
      el.addEventListener('click', () => {
        navigate('archive', { q: el.dataset.openDayItems, scope: 'all', range: 'all', cat: 'all', grade: 'all' });
      });
    });
    main.querySelectorAll('[data-expand-story]').forEach(btn => {
      btn.addEventListener('click', () => {
        const entry = btn.closest('.story-entry');
        const expanded = entry.classList.toggle('expanded');
        btn.textContent = expanded ? '收起正文' : '展开正文';
      });
    });
  }

  function renderDatePopover() {
    const pop = document.getElementById('date-popover');
    if (!pop) return;
    let html = '';
    for (const m of state.manifest.months) {
      html += `<div class="pop-month-label">${esc(m.month)}（${m.days_count} 期）</div>`;
      for (const d of m.dates) {
        const info = state.manifest.date_meta[d] || {};
        const active = d === state.currentDate ? 'active' : '';
        const counts = info.structured ? `${info.headlines}头条 · ${info.core}核心` : '归档';
        html += `
          <button type="button" class="pop-day-btn ${active}" data-pick-date="${esc(d)}">
            <div class="pop-day-top">
              <span>${esc(d)}</span>
              <span class="pop-day-counts">${esc(counts)}</span>
            </div>
            ${info.tldr ? `<div class="pop-day-tldr">${esc(info.tldr)}</div>` : ''}
          </button>
        `;
      }
    }
    pop.innerHTML = html;
    pop.querySelectorAll('[data-pick-date]').forEach(btn => {
      btn.addEventListener('click', () => {
        pop.hidden = true;
        navigate('daily', { date: btn.dataset.pickDate });
      });
    });
  }

  // --- Archive (信号检索) ---
  async function renderArchiveView() {
    const listWrap = document.getElementById('archive-list');
    const countEl = document.getElementById('archive-count');
    const searchInput = document.getElementById('archive-search');
    if (searchInput && searchInput.value !== state.archive.q) searchInput.value = state.archive.q;

    document.querySelectorAll('[data-filter-grade]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filterGrade === state.archive.grade ? 'true' : 'false'));
    document.querySelectorAll('[data-filter-cat]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filterCat === state.archive.cat ? 'true' : 'false'));
    document.querySelectorAll('[data-filter-scope]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filterScope === state.archive.scope ? 'true' : 'false'));
    document.querySelectorAll('[data-filter-range]').forEach(b => b.setAttribute('aria-pressed', b.dataset.filterRange === state.archive.range ? 'true' : 'false'));

    if (!state.itemsCache) listWrap.innerHTML = `<div class="empty-state">正在加载全量信号库…</div>`;
    const items = await loadItems();
    const q = state.archive.q.trim().toLowerCase();
    const latestTs = new Date(state.manifest.latest_date + 'T00:00:00').getTime();
    const rangeDays = state.archive.range === 'all' ? 0 : Number(state.archive.range);

    const filtered = items.filter(it => {
      if (state.archive.scope === 'selected' && !it.sel) return false;
      if (state.archive.scope === 'unselected' && it.sel) return false;
      if (state.archive.grade !== 'all' && it.g !== state.archive.grade) return false;
      if (state.archive.cat !== 'all' && it.c !== state.archive.cat) return false;
      if (rangeDays > 0) {
        const ts = new Date(it.d + 'T00:00:00').getTime();
        if ((latestTs - ts) / 86400000 >= rangeDays) return false;
      }
      if (q) {
        const hay = `${it.t} ${it.s} ${it.d} ${CAT_LABELS[it.c] || it.c}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    countEl.textContent = `共匹配 ${filtered.length} 条`;
    if (!filtered.length) {
      listWrap.innerHTML = `<div class="empty-state">没有匹配的信号条目，试试放宽筛选条件或清空关键词。</div>`;
      return;
    }

    const slice = filtered.slice(0, state.archive.limit);
    const hasDateSet = new Set(state.manifest.dates);
    let html = `<div class="item-list">` + slice.map(it => {
      const catLabel = CAT_LABELS[it.c] || it.c;
      const titleHtml = it.u
        ? `<a class="item-title" href="${esc(it.u)}" target="_blank" rel="noopener noreferrer">${esc(it.t)}</a>`
        : `<span class="item-title">${esc(it.t)}</span>`;
      const jumpBtn = hasDateSet.has(it.d)
        ? `<button type="button" class="day-jump-btn" data-jump-date="${esc(it.d)}">${esc(it.d)}</button>`
        : `<span class="view-sub">${esc(it.d)}</span>`;
      return `
        <div class="item-row">
          <span class="grade-badge grade-${esc(it.g)}">${esc(it.g)}${it.score == null ? '' : ' ' + esc(it.score)}</span>
          <div class="item-main">
            ${titleHtml}
            ${it.why ? `<div class="item-meta">${esc(it.role)} · ${esc(it.why)}</div>` : ''}
            <div class="item-meta">
              <span class="cat-tag cat-${esc(it.c)}">${esc(catLabel)}</span>
              <span>${esc(it.s)}</span>
              ${!it.sel ? `<span class="unsel-tag">未选来源</span>` : ''}
            </div>
          </div>
          <div class="item-side">${jumpBtn}</div>
        </div>
      `;
    }).join('') + `</div>`;

    if (filtered.length > slice.length) {
      html += `<div class="load-more-wrap"><button type="button" class="btn-xs" id="btn-load-more">加载更多（剩余 ${filtered.length - slice.length} 条）</button></div>`;
    }
    listWrap.innerHTML = html;

    listWrap.querySelectorAll('[data-jump-date]').forEach(btn => {
      btn.addEventListener('click', () => navigate('daily', { date: btn.dataset.jumpDate }));
    });
    const moreBtn = document.getElementById('btn-load-more');
    if (moreBtn) {
      moreBtn.addEventListener('click', () => {
        state.archive.limit += 60;
        renderArchiveView();
      });
    }
  }

  // --- Review & Pulse (复盘与脉络) ---
  async function renderReviewView() {
    const st = state.manifest.stats;

    // 1. KPIs
    document.getElementById('review-kpis').innerHTML = `
      <div class="kpi-card">
        <div class="kpi-label">累计归档</div>
        <div class="kpi-val">${st.total_days} 天</div>
        <div class="kpi-sub">覆盖 ${st.total_months} 个月份</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">结构化信号</div>
        <div class="kpi-val">${st.total_items}</div>
        <div class="kpi-sub">精选 ${st.selected_items} · 未选 ${st.unselected_items}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">S 级重磅</div>
        <div class="kpi-val">${st.s_items}</div>
        <div class="kpi-sub">A 级 ${st.a_items} · B 级 ${st.b_items} · C 级 ${st.c_items || 0}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">月度复盘</div>
        <div class="kpi-val">${(state.manifest.summaries || []).length} 篇</div>
        <div class="kpi-sub">持续追踪 ${(state.manifest.highlights.active || []).length} 条</div>
      </div>
    `;

    // 2. 45-day pulse
    const pulse = st.daily_pulse || [];
    const maxTotal = Math.max(1, ...pulse.map(p => p.total));
    document.getElementById('pulse-chart').innerHTML = pulse.map(p => {
      const hTotal = Math.max(8, Math.round((p.total / maxTotal) * 100));
      const hS = p.total ? Math.round((p.s / p.total) * 100) : 0;
      const hSel = p.total ? Math.round((Math.max(0, p.selected - p.s) / p.total) * 100) : 0;
      return `
        <button type="button" class="pulse-col" data-pulse-date="${esc(p.date)}"
          title="${esc(p.date)}：共采集 ${p.total} 条（精选 ${p.selected}，S 级 ${p.s}）">
          <div class="pulse-bar" style="height:${hTotal}%">
            ${hS ? `<div class="pulse-bar-s" style="height:${hS}%"></div>` : ''}
            ${hSel ? `<div class="pulse-bar-sel" style="height:${hSel}%"></div>` : ''}
          </div>
        </button>
      `;
    }).join('');
    if (pulse.length) {
      document.getElementById('pulse-axis').innerHTML = `
        <span>${esc(pulse[0].date)}</span>
        <span>点击柱条直达当日简报</span>
        <span>${esc(pulse[pulse.length - 1].date)}</span>
      `;
    }
    document.querySelectorAll('[data-pulse-date]').forEach(btn => {
      btn.addEventListener('click', () => {
        const d = btn.dataset.pulseDate;
        if (state.manifest.dates.includes(d)) navigate('daily', { date: d });
        else navigate('archive', { q: d, scope: 'all', range: 'all' });
      });
    });

    // 3. Hot entities (last 30 days)
    const entities = st.hot_entities || [];
    const maxEnt = Math.max(1, ...entities.map(e => e.count));
    document.getElementById('entity-bars').innerHTML = entities.map(e => `
      <div class="bar-row">
        <button type="button" class="bar-btn" data-entity-q="${esc(e.query)}">${esc(e.name)}</button>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round(e.count / maxEnt * 100)}%"></div></div>
        <span class="bar-num">${e.count}</span>
      </div>
    `).join('');
    document.querySelectorAll('[data-entity-q]').forEach(btn => {
      btn.addEventListener('click', () => navigate('archive', { q: btn.dataset.entityQ, scope: 'selected', range: '30', cat: 'all', grade: 'all' }));
    });

    // 4. Category distribution
    const cats = Object.entries(st.categories || {});
    const maxCat = Math.max(1, ...cats.map(([, v]) => v));
    document.getElementById('cat-bars').innerHTML = cats.map(([k, v]) => `
      <div class="bar-row">
        <button type="button" class="bar-btn" data-trend-cat="${esc(k)}">${esc(CAT_LABELS[k] || k)}</button>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round(v / maxCat * 100)}%"></div></div>
        <span class="bar-num">${v}</span>
      </div>
    `).join('');
    document.querySelectorAll('[data-trend-cat]').forEach(btn => {
      btn.addEventListener('click', () => navigate('archive', { cat: btn.dataset.trendCat, scope: 'all', range: 'all', q: '' }));
    });

    // 5. Storylines
    const activeHl = state.manifest.highlights.active || [];
    const pastHl = state.manifest.highlights.past || [];
    const hlWrap = document.getElementById('review-storylines');
    const allCards = activeHl.map(h => `
      <button type="button" class="storyline-card" data-jump-date="${esc(h.report_date)}">
        <div class="storyline-card-top">
          <span class="rail-sl-span">追踪 ${h.span_days} 天 · 始于 ${esc(h.first_date.slice(5))}</span>
          <span>更新于 ${esc(h.updated_date)}</span>
        </div>
        <div class="storyline-card-title">${esc(h.title)}</div>
        <div class="storyline-card-reason">${esc(h.reason)}</div>
      </button>
    `).join('');
    hlWrap.innerHTML = allCards ? `<div class="storyline-cards">${allCards}</div>` : `<div class="empty-state">当前无活跃事件线。</div>`;
    if (pastHl.length) {
      hlWrap.innerHTML += `
        <div style="margin-top:14px;font-size:12.5px;color:var(--muted);margin-bottom:8px">历史已归档事件线（${pastHl.length}）</div>
        <div class="storyline-cards">
          ${pastHl.map(h => `
            <button type="button" class="storyline-card" style="opacity:0.78" data-jump-date="${esc(h.report_date)}">
              <div class="storyline-card-top">
                <span>${esc(h.first_date)} — ${esc(h.updated_date)}</span>
                <span>${esc(h.status)}</span>
              </div>
              <div class="storyline-card-title">${esc(h.title)}</div>
              <div class="storyline-card-reason">${esc(h.reason)}</div>
            </button>
          `).join('')}
        </div>
      `;
    }
    hlWrap.querySelectorAll('[data-jump-date]').forEach(el => {
      el.addEventListener('click', () => navigate('daily', { date: el.dataset.jumpDate }));
    });

    // 6. Monthly Summaries
    const sumList = state.manifest.summaries || [];
    const tabsEl = document.getElementById('summary-month-tabs');
    const bodyEl = document.getElementById('summary-content');
    if (!sumList.length) {
      tabsEl.innerHTML = '';
      bodyEl.innerHTML = `<div class="empty-state">暂无月度复盘。</div>`;
      return;
    }
    if (!state.summaryMonth || !sumList.some(s => s.month === state.summaryMonth)) {
      state.summaryMonth = sumList[0].month;
    }
    tabsEl.innerHTML = sumList.map(s => `
      <button type="button" class="chip" data-sum-month="${esc(s.month)}" aria-pressed="${s.month === state.summaryMonth ? 'true' : 'false'}">${esc(s.month)}</button>
    `).join('');
    tabsEl.querySelectorAll('[data-sum-month]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.summaryMonth = btn.dataset.sumMonth;
        renderReviewView();
      });
    });

    bodyEl.innerHTML = `<div class="empty-state">正在加载 ${esc(state.summaryMonth)} 月度复盘…</div>`;
    const summaries = await loadSummaries();
    const cur = summaries[state.summaryMonth];
    bodyEl.innerHTML = cur ? `<article class="prose-card">${cur.html}</article>` : `<div class="empty-state">暂无该月复盘内容。</div>`;
  }

  // --- Wire Events ---
  function bindEvents() {
    document.querySelectorAll('[data-nav-view]').forEach(el => {
      el.addEventListener('click', () => navigate(el.dataset.navView));
    });
    document.getElementById('brand-home').addEventListener('click', () => navigate('daily', { date: state.manifest.latest_date, latest: true }));
    document.getElementById('top-search-btn').addEventListener('click', () => {
      navigate('archive').then(() => {
        const inp = document.getElementById('archive-search');
        if (inp) inp.focus();
      });
    });

    document.getElementById('btn-prev-day').addEventListener('click', () => {
      const idx = state.manifest.dates.indexOf(state.currentDate);
      if (idx >= 0 && idx < state.manifest.dates.length - 1) navigate('daily', { date: state.manifest.dates[idx + 1] });
    });
    document.getElementById('btn-next-day').addEventListener('click', () => {
      const idx = state.manifest.dates.indexOf(state.currentDate);
      if (idx > 0) navigate('daily', { date: state.manifest.dates[idx - 1] });
    });
    document.getElementById('btn-latest-day').addEventListener('click', () => navigate('daily', { date: state.manifest.latest_date, latest: true }));

    const popBtn = document.getElementById('btn-date-picker');
    const pop = document.getElementById('date-popover');
    popBtn.addEventListener('click', e => {
      e.stopPropagation();
      if (pop.hidden) renderDatePopover();
      pop.hidden = !pop.hidden;
    });
    document.addEventListener('click', e => {
      if (!pop.hidden && !pop.contains(e.target) && !popBtn.contains(e.target)) pop.hidden = true;
    });

    document.getElementById('seg-full').addEventListener('click', () => {
      state.skimMode = false;
      storage.setItem('aidaily-skim', '0');
      syncSkimUI();
    });
    document.getElementById('seg-signal').addEventListener('click', () => {
      state.skimMode = true;
      storage.setItem('aidaily-skim', '1');
      syncSkimUI();
    });

    document.getElementById('btn-copy-link').addEventListener('click', async () => {
      const url = `${location.origin}${location.pathname}#day/${state.currentDate}`;
      try { await navigator.clipboard.writeText(url); showToast('已复制本期链接'); }
      catch { showToast('复制失败'); }
    });
    document.getElementById('btn-copy-md').addEventListener('click', async () => {
      const meta = state.manifest.date_meta[state.currentDate];
      if (!meta) return;
      const monthData = await loadMonth(meta.month);
      const day = monthData.days[state.currentDate];
      if (!day || !day.raw_md) return;
      try { await navigator.clipboard.writeText(day.raw_md); showToast('已复制本期 Markdown'); }
      catch { showToast('复制失败'); }
    });

    const searchInput = document.getElementById('archive-search');
    let searchTimer = null;
    searchInput.addEventListener('input', () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.archive.q = searchInput.value;
        state.archive.limit = 50;
        renderArchiveView();
      }, 140);
    });
    document.getElementById('archive-search-clear').addEventListener('click', () => {
      searchInput.value = '';
      state.archive.q = '';
      state.archive.limit = 50;
      renderArchiveView();
      searchInput.focus();
    });
    document.querySelectorAll('[data-filter-grade]').forEach(b => b.addEventListener('click', () => { state.archive.grade = b.dataset.filterGrade; state.archive.limit = 50; renderArchiveView(); }));
    document.querySelectorAll('[data-filter-cat]').forEach(b => b.addEventListener('click', () => { state.archive.cat = b.dataset.filterCat; state.archive.limit = 50; renderArchiveView(); }));
    document.querySelectorAll('[data-filter-scope]').forEach(b => b.addEventListener('click', () => { state.archive.scope = b.dataset.filterScope; state.archive.limit = 50; renderArchiveView(); }));
    document.querySelectorAll('[data-filter-range]').forEach(b => b.addEventListener('click', () => { state.archive.range = b.dataset.filterRange; state.archive.limit = 50; renderArchiveView(); }));

    document.addEventListener('keydown', e => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
      if (e.key === '/') {
        e.preventDefault();
        navigate('archive').then(() => {
          const inp = document.getElementById('archive-search');
          if (inp) inp.focus();
        });
      } else if (state.view === 'daily' && e.key === 'ArrowLeft') {
        document.getElementById('btn-prev-day').click();
      } else if (state.view === 'daily' && e.key === 'ArrowRight') {
        document.getElementById('btn-next-day').click();
      }
    });

    const backTop = document.getElementById('back-top');
    window.addEventListener('scroll', () => backTop.classList.toggle('show', window.scrollY > 500), { passive: true });
    backTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
    window.addEventListener('hashchange', handleHash);
  }

  // Long-lived tabs must recheck the manifest after a new edition is published.
  let checked = Date.now();
  async function refreshEdition() {
    if (!state.manifest || document.hidden || Date.now() - checked < 60000) return;
    checked = Date.now();
    try {
      const next = await fetchJson('data/manifest.json');
      if (next.generated_at === state.manifest.generated_at && next.latest_date === state.manifest.latest_date) return;
      state.manifest = next;
      state.monthCache = {};
      state.itemsCache = state.summariesCache = null;
      document.getElementById('brand-edition').textContent = '最新 ' + next.latest_date;
      if (state.view === 'daily') {
        if (!location.hash) await handleHash();
        else document.getElementById('btn-latest-day').hidden = state.currentDate === next.latest_date;
      }
    } catch (e) { console.warn('无法检查新一期', e); }
  }
  document.addEventListener('visibilitychange', refreshEdition);
  window.addEventListener('pageshow', refreshEdition);
  setInterval(refreshEdition, 300000);

  async function boot() {
    const fallback = document.getElementById("daily-main").innerHTML;
    try {
      bindEvents();
      state.manifest = await fetchJson('data/manifest.json');
      const edEl = document.getElementById('brand-edition');
      if (edEl) edEl.textContent = `最新 ${state.manifest.latest_date}`;
      await handleHash();
    } catch (err) {
      document.getElementById('daily-main').innerHTML = `<div class="empty-state">互动数据加载失败，以下是最新一期静态正文。</div>${fallback}`;
    }
  }

  boot();
})();
"""


def render_index_html(manifest: dict[str, Any]) -> str:
    latest_date = _html.escape(manifest.get("latest_date", ""))

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="每日自动采集、筛选与深度解读的 AI 行业日报、持续事件追踪与结构化信号库。">
<meta property="og:title" content="AI日报 · 每日行业信号与洞察">
<meta property="og:description" content="每日 08:00 更新：头条信号、核心动态、跨日事件追踪与可检索 AI 信号库。">
<meta property="og:type" content="website">
<link rel="alternate" type="application/rss+xml" title="AI日报 RSS" href="/feed.xml">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Crect width='28' height='28' rx='7' fill='%231a1a1c'/%3E%3Cpath d='M8 9.5h12M8 14h8M8 18.5h10' stroke='%23ffffff' stroke-width='2' stroke-linecap='round'/%3E%3Ccircle cx='19.5' cy='14' r='2' fill='%23ffffff'/%3E%3C/svg%3E">
<title>AI日报 · 每日行业信号与洞察</title>
<script>
(function () {{
  var t = localStorage.getItem('aidaily-theme');
  if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
}})();
</script>
<style>{SITE_CSS}</style>
</head>
<body>

<header class="masthead">
  <div class="masthead-inner">
    <button type="button" class="brand" id="brand-home" aria-label="AI日报首页">
      <span class="brand-mark" aria-hidden="true">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">
          <path d="M5 7h14M5 12h9M5 17h12"/>
          <circle cx="18.5" cy="12" r="1.8" fill="currentColor" stroke="none"/>
        </svg>
      </span>
      <span class="brand-title">AI日报</span>
      <span class="brand-edition" id="brand-edition">最新 {latest_date}</span>
    </button>

    <nav class="top-nav" aria-label="主导航">
      <button type="button" class="nav-tab active" data-nav-view="daily">今日简报</button>
      <button type="button" class="nav-tab" data-nav-view="archive">信号检索</button>
      <button type="button" class="nav-tab" data-nav-view="review">复盘与脉络</button>
    </nav>

    <div class="masthead-tools">
      <button type="button" id="top-search-btn" class="icon-btn" title="检索信号（快捷键 /）" aria-label="检索信号">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
      </button>
      <button type="button" id="theme-toggle" class="icon-btn" title="切换主题" aria-label="切换主题"></button>
      <a class="icon-btn" href="https://github.com/Lucas-learner/ai-daily" target="_blank" rel="noopener noreferrer" title="GitHub 源码仓库" aria-label="GitHub 源码仓库">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.57.1.78-.25.78-.55v-2.16c-3.2.7-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.25.45-2.28 1.18-3.08-.12-.29-.51-1.46.11-3.04 0 0 .97-.31 3.16 1.18a10.95 10.95 0 0 1 5.76 0c2.19-1.49 3.16-1.18 3.16-1.18.62 1.58.23 2.75.11 3.04.74.8 1.18 1.83 1.18 3.08 0 4.41-2.69 5.39-5.26 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.66.79.55A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/></svg>
      </a>
    </div>
  </div>
</header>

<main class="page-wrap">
  <!-- 视图 1：今日简报（非对称双栏） -->
  <section id="view-daily">
    <div class="editorial-grid" id="editorial-grid">
      <div class="editorial-main">
        <div class="edition-head">
          <div class="edition-top">
            <h1 class="edition-date" id="edition-date-text">{latest_date}</h1>
            <div style="display:flex;align-items:center;gap:4px">
              <button type="button" id="btn-copy-link" class="btn-xs btn-xs-ghost" title="复制本期链接">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
                <span>链接</span>
              </button>
              <button type="button" id="btn-copy-md" class="btn-xs btn-xs-ghost" title="复制本期 Markdown">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
                <span>Markdown</span>
              </button>
            </div>
          </div>
          <p class="edition-coverage" id="edition-coverage"></p>

          <div class="edition-controls">
            <div class="stepper">
              <button type="button" id="btn-prev-day" class="btn-xs" title="前一期（←）">‹</button>
              <button type="button" id="btn-date-picker" class="btn-xs" aria-haspopup="true">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                <span id="date-picker-label">{latest_date}</span>
              </button>
              <button type="button" id="btn-next-day" class="btn-xs" title="后一期（→）">›</button>
              <button type="button" id="btn-latest-day" class="btn-xs" hidden>回到最新</button>
              <div id="date-popover" class="pop-menu" hidden></div>
            </div>

            <div class="seg-control" role="group" aria-label="阅读密度">
              <button type="button" id="seg-full" class="seg-btn" aria-pressed="true">全文</button>
              <button type="button" id="seg-signal" class="seg-btn" aria-pressed="false">仅看信号</button>
            </div>
          </div>
        </div>

        <div id="daily-main">
          <div class="empty-state">正在加载最新日报…</div>
        </div>
      </div>

      <aside class="editorial-rail" id="daily-rail" aria-label="近 7 天持续关注"></aside>
    </div>
  </section>

  <!-- 视图 2：信号检索 -->
  <section id="view-archive" class="page-wrap-mid" hidden>
    <div class="view-header">
      <h1 class="view-title">信号检索</h1>
      <span class="view-sub" id="archive-count">全量结构化资讯库</span>
    </div>

    <div class="search-wrap">
      <span class="search-icon" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
      </span>
      <input type="text" id="archive-search" class="search-input" placeholder="搜索公司、模型、人物、事件或日期（如 Anthropic、DeepSeek、IPO）…" autocomplete="off">
      <button type="button" id="archive-search-clear" class="search-clear" aria-label="清空搜索">×</button>
    </div>

    <div class="chip-bar">
      <button type="button" class="chip" data-filter-scope="selected" aria-pressed="true">精选入选</button>
      <button type="button" class="chip" data-filter-scope="all" aria-pressed="false">全部采集池</button>
      <button type="button" class="chip" data-filter-scope="unselected" aria-pressed="false">未入选</button>
      <span class="chip-sep"></span>
      <button type="button" class="chip" data-filter-grade="all" aria-pressed="true">全部评级</button>
      <button type="button" class="chip" data-filter-grade="S" aria-pressed="false">S 级</button>
      <button type="button" class="chip" data-filter-grade="A" aria-pressed="false">A 级</button>
      <button type="button" class="chip" data-filter-grade="B" aria-pressed="false">B 级</button>
      <button type="button" class="chip" data-filter-grade="C" aria-pressed="false">C 级</button>
      <span class="chip-sep"></span>
      <button type="button" class="chip" data-filter-range="7" aria-pressed="false">近 7 天</button>
      <button type="button" class="chip" data-filter-range="30" aria-pressed="true">近 30 天</button>
      <button type="button" class="chip" data-filter-range="90" aria-pressed="false">近 90 天</button>
      <button type="button" class="chip" data-filter-range="all" aria-pressed="false">全部时间</button>
    </div>

    <div class="chip-bar">
      <button type="button" class="chip" data-filter-cat="all" aria-pressed="true">全部分类</button>
      <button type="button" class="chip" data-filter-cat="industry" aria-pressed="false">产业动态</button>
      <button type="button" class="chip" data-filter-cat="ai-models" aria-pressed="false">前沿模型</button>
      <button type="button" class="chip" data-filter-cat="ai-products" aria-pressed="false">产品应用</button>
      <button type="button" class="chip" data-filter-cat="paper" aria-pressed="false">学术论文</button>
      <button type="button" class="chip" data-filter-cat="tip" aria-pressed="false">效率技巧</button>
    </div>

    <div id="archive-list"></div>
  </section>

  <!-- 视图 3：复盘与脉络 -->
  <section id="view-review" class="page-wrap-mid" hidden>
    <div class="view-header">
      <h1 class="view-title">复盘与脉络</h1>
      <span class="view-sub">行业焦点热度、跨日事件线与月度总结</span>
    </div>

    <div class="kpi-grid" id="review-kpis"></div>

    <div class="panel-card">
      <div class="panel-head">
        <h2 class="panel-title">近 45 天重磅事件脉搏</h2>
        <span class="panel-hint">暗红 = S 级重磅 · 深灰 = 精选 · 浅灰 = 采集池</span>
      </div>
      <div class="pulse-chart" id="pulse-chart"></div>
      <div class="pulse-axis" id="pulse-axis"></div>
    </div>

    <div class="two-col">
      <div class="panel-card">
        <div class="panel-head">
          <h2 class="panel-title">近 30 天焦点实体热度</h2>
          <span class="panel-hint">点击检索相关信号</span>
        </div>
        <div class="bar-list" id="entity-bars"></div>
      </div>
      <div class="panel-card">
        <div class="panel-head">
          <h2 class="panel-title">领域分布</h2>
          <span class="panel-hint">点击按分类筛选</span>
        </div>
        <div class="bar-list" id="cat-bars"></div>
      </div>
    </div>

    <div class="sec-head">
      <h2 class="sec-heading">持续关注事件线</h2>
    </div>
    <div id="review-storylines"></div>

    <div class="sec-head">
      <h2 class="sec-heading">月度复盘</h2>
    </div>
    <div class="chip-bar" id="summary-month-tabs"></div>
    <div id="summary-content"></div>
  </section>
</main>

<!-- 移动端底部导航栏 -->
<nav class="mobile-bar" aria-label="底部导航">
  <button type="button" class="mobile-tab active" data-nav-view="daily">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>
    <span>简报</span>
  </button>
  <button type="button" class="mobile-tab" data-nav-view="archive">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
    <span>检索</span>
  </button>
  <button type="button" class="mobile-tab" data-nav-view="review">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 20 9 4 6 12 2 12"/></svg>
    <span>复盘</span>
  </button>
</nav>

<button type="button" id="back-top" class="back-top" aria-label="返回顶部">
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="18 15 12 9 6 15"/></svg>
</button>
<div id="toast" class="toast" role="status" aria-live="polite"></div>

<script>{SITE_JS}</script>
</body>
</html>
"""
