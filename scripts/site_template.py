"""
AI日报新版前端页面模板（aidaily.zhang.sarl）。
设计语言对齐 VentureAtlas / GoalCal（温暖极简编辑风 + 精致暗色模式），
信息架构融合 AIHOT 的高效速览与结构化检索体验。
"""

from __future__ import annotations

import html as _html
from typing import Any


SITE_CSS = r"""
:root {
  color-scheme: light;
  --bg: #fafaf8;
  --surface: #fffefd;
  --surface-soft: #f4f4f1;
  --sidebar: rgba(244, 244, 241, 0.88);
  --mobile-nav: rgba(255, 254, 253, 0.94);
  --ink: #1d1d1f;
  --ink-body: #343438;
  --muted: #6e6e73;
  --faint: #98989d;
  --line: rgba(29, 29, 31, 0.08);
  --line-strong: rgba(29, 29, 31, 0.16);
  --accent: #303638;
  --accent-hover: #222628;
  --accent-ink: #ffffff;
  --nav-active: #eaeae6;
  --nav-hover: rgba(234, 234, 230, 0.55);

  /* 语义色：柔和克制的编辑部色盘 */
  --cat-models-bg: #edf3f9; --cat-models-ink: #233e5c;
  --cat-industry-bg: #f6f1ea; --cat-industry-ink: #5a422b;
  --cat-products-bg: #ecf5f0; --cat-products-ink: #264b3b;
  --cat-paper-bg: #f3eff9; --cat-paper-ink: #49346b;
  --cat-tip-bg: #f5efe4; --cat-tip-ink: #7a4e12;

  --grade-s-bg: #f9ecea; --grade-s-ink: #8f2d27; --grade-s-border: rgba(143, 45, 39, 0.22);
  --grade-a-bg: #f5efe4; --grade-a-ink: #7a4e12; --grade-a-border: rgba(122, 78, 18, 0.2);
  --grade-b-bg: #f1f2f0; --grade-b-ink: #5c5e63; --grade-b-border: rgba(29, 29, 31, 0.1);

  --signal-bg: #f6f5f1;
  --signal-border: #303638;
  --insight-bg: linear-gradient(180deg, #fffefd 0%, #f8f7f3 100%);
  --toast-bg: rgba(28, 29, 30, 0.94); --toast-ink: #ffffff;
  --radius: 13px;
  --radius-sm: 9px;
  --shadow: 0 1px 2px rgba(20, 22, 24, 0.025), 0 8px 24px rgba(20, 22, 24, 0.03);
  --shadow-pop: 0 10px 34px rgba(20, 22, 24, 0.12);
  --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Hiragino Sans GB", "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg: #131415;
    --surface: #1b1c1e;
    --surface-soft: #242629;
    --sidebar: rgba(24, 25, 27, 0.88);
    --mobile-nav: rgba(27, 28, 30, 0.94);
    --ink: #f0f0ee;
    --ink-body: #cccdcf;
    --muted: #9e9fa5;
    --faint: #707278;
    --line: rgba(255, 255, 255, 0.09);
    --line-strong: rgba(255, 255, 255, 0.18);
    --accent: #e5e7e6;
    --accent-hover: #d4d7d6;
    --accent-ink: #161819;
    --nav-active: #2a2c2f;
    --nav-hover: rgba(255, 255, 255, 0.06);

    --cat-models-bg: rgba(104, 148, 196, 0.17); --cat-models-ink: #d2e3f5;
    --cat-industry-bg: rgba(181, 145, 108, 0.17); --cat-industry-ink: #ebd9c5;
    --cat-products-bg: rgba(98, 163, 132, 0.17); --cat-products-ink: #cbe8da;
    --cat-paper-bg: rgba(154, 126, 204, 0.18); --cat-paper-ink: #dfd3f7;
    --cat-tip-bg: rgba(208, 155, 76, 0.17); --cat-tip-ink: #ebc78a;

    --grade-s-bg: rgba(240, 128, 120, 0.15); --grade-s-ink: #f39a93; --grade-s-border: rgba(240, 128, 120, 0.28);
    --grade-a-bg: rgba(208, 155, 76, 0.15); --grade-a-ink: #ebc78a; --grade-a-border: rgba(208, 155, 76, 0.25);
    --grade-b-bg: rgba(255, 255, 255, 0.06); --grade-b-ink: #a2a3a8; --grade-b-border: rgba(255, 255, 255, 0.1);

    --signal-bg: #222427;
    --signal-border: #a5a8ad;
    --insight-bg: linear-gradient(180deg, #1e2023 0%, #191a1c 100%);
    --toast-bg: rgba(42, 44, 48, 0.96); --toast-ink: #f5f5f3;
    --shadow: 0 1px 2px rgba(0, 0, 0, 0.28), 0 8px 24px rgba(0, 0, 0, 0.34);
    --shadow-pop: 0 12px 36px rgba(0, 0, 0, 0.5);
  }
}

:root[data-theme="dark"] {
  color-scheme: dark;
  --bg: #131415;
  --surface: #1b1c1e;
  --surface-soft: #242629;
  --sidebar: rgba(24, 25, 27, 0.88);
  --mobile-nav: rgba(27, 28, 30, 0.94);
  --ink: #f0f0ee;
  --ink-body: #cccdcf;
  --muted: #9e9fa5;
  --faint: #707278;
  --line: rgba(255, 255, 255, 0.09);
  --line-strong: rgba(255, 255, 255, 0.18);
  --accent: #e5e7e6;
  --accent-hover: #d4d7d6;
  --accent-ink: #161819;
  --nav-active: #2a2c2f;
  --nav-hover: rgba(255, 255, 255, 0.06);

  --cat-models-bg: rgba(104, 148, 196, 0.17); --cat-models-ink: #d2e3f5;
  --cat-industry-bg: rgba(181, 145, 108, 0.17); --cat-industry-ink: #ebd9c5;
  --cat-products-bg: rgba(98, 163, 132, 0.17); --cat-products-ink: #cbe8da;
  --cat-paper-bg: rgba(154, 126, 204, 0.18); --cat-paper-ink: #dfd3f7;
  --cat-tip-bg: rgba(208, 155, 76, 0.17); --cat-tip-ink: #ebc78a;

  --grade-s-bg: rgba(240, 128, 120, 0.15); --grade-s-ink: #f39a93; --grade-s-border: rgba(240, 128, 120, 0.28);
  --grade-a-bg: rgba(208, 155, 76, 0.15); --grade-a-ink: #ebc78a; --grade-a-border: rgba(208, 155, 76, 0.25);
  --grade-b-bg: rgba(255, 255, 255, 0.06); --grade-b-ink: #a2a3a8; --grade-b-border: rgba(255, 255, 255, 0.1);

  --signal-bg: #222427;
  --signal-border: #a5a8ad;
  --insight-bg: linear-gradient(180deg, #1e2023 0%, #191a1c 100%);
  --toast-bg: rgba(42, 44, 48, 0.96); --toast-ink: #f5f5f3;
  --shadow: 0 1px 2px rgba(0, 0, 0, 0.28), 0 8px 24px rgba(0, 0, 0, 0.34);
  --shadow-pop: 0 12px 36px rgba(0, 0, 0, 0.5);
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
  border-radius: var(--radius-sm); padding: 6px 11px;
}
button { cursor: pointer; transition: background .14s, border-color .14s, color .14s, opacity .14s; }
button:hover { background: var(--surface-soft); }
button:disabled { opacity: 0.42; cursor: not-allowed; }

/* App Shell: 左侧栏 + 主视图 */
.app-shell {
  min-height: 100dvh;
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
}
.sidebar {
  background: var(--sidebar);
  border-right: 1px solid var(--line);
  padding: 24px 14px 16px;
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100dvh;
  backdrop-filter: blur(22px) saturate(120%);
  -webkit-backdrop-filter: blur(22px) saturate(120%);
  z-index: 30;
}
.brand {
  padding: 4px 8px;
  display: flex;
  align-items: center;
  gap: 10px;
  border: 0;
  background: transparent;
  text-align: left;
  width: 100%;
}
.brand:hover { background: transparent; }
.brand-mark {
  width: 26px; height: 26px; border-radius: 7px;
  background: var(--ink); color: var(--bg);
  display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.brand-text { display: flex; flex-direction: column; line-height: 1.15; }
.brand-title { font-size: 15.5px; font-weight: 700; letter-spacing: -0.02em; color: var(--ink); }
.brand-sub { font-size: 11px; color: var(--muted); font-weight: 500; margin-top: 1px; }

.nav { margin-top: 22px; display: grid; gap: 4px; }
.nav-item {
  display: flex; align-items: center; gap: 10px;
  height: 38px; padding: 0 11px; border: 0; background: transparent;
  border-radius: var(--radius-sm); color: var(--muted);
  font-size: 14px; font-weight: 500; text-align: left; width: 100%;
}
.nav-item svg { flex-shrink: 0; opacity: 0.78; }
.nav-item:hover { color: var(--ink); background: var(--nav-hover); }
.nav-item:hover svg, .nav-item.active svg { opacity: 1; }
.nav-item.active { color: var(--ink); background: var(--nav-active); font-weight: 600; }
.nav-label-short { display: none; }

.sidebar-meta {
  margin-top: 20px;
  padding: 12px 11px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px solid var(--line);
  font-size: 12px;
  color: var(--muted);
  display: grid;
  gap: 6px;
}
.sidebar-meta-row { display: flex; justify-content: space-between; align-items: center; }
.sidebar-meta-val { color: var(--ink); font-weight: 600; font-variant-numeric: tabular-nums; }

.sidebar-foot {
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.theme-btn {
  display: inline-flex; align-items: center; gap: 6px;
  border: 0; background: transparent; color: var(--muted);
  font-size: 12.5px; font-weight: 500; padding: 6px 8px; border-radius: 8px;
}
.theme-btn:hover { color: var(--ink); background: var(--nav-hover); }
.icon-link {
  width: 30px; height: 30px; border-radius: 8px;
  display: inline-flex; align-items: center; justify-content: center;
  color: var(--muted); text-decoration: none;
}
.icon-link:hover { color: var(--ink); background: var(--nav-hover); }

/* 主内容容器 */
.main {
  padding: 28px clamp(18px, 3.5vw, 48px) 64px;
  width: 100%;
  min-width: 0;
}
.container-narrow { max-width: 860px; margin: 0 auto; }
.container-wide { max-width: 1040px; margin: 0 auto; }

/* 页头与工具栏 */
.page-head {
  display: flex; flex-wrap: wrap; align-items: center;
  justify-content: space-between; gap: 12px; margin-bottom: 16px;
}
.page-title-group { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.page-title {
  margin: 0; font-size: 23px; font-weight: 700;
  letter-spacing: -0.025em; color: var(--ink); line-height: 1.25;
}
.page-sub { font-size: 13px; color: var(--muted); }
.head-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }

.btn-xs {
  display: inline-flex; align-items: center; gap: 5px;
  height: 32px; padding: 0 10px; font-size: 12.5px; font-weight: 500;
  border-radius: 8px; border: 1px solid var(--line-strong);
  background: var(--surface); color: var(--ink-body);
}
.btn-xs:hover { color: var(--ink); background: var(--surface-soft); }
.btn-xs.active, .btn-xs[aria-pressed="true"] {
  background: var(--accent); color: var(--accent-ink); border-color: var(--accent);
}

/* 日期切换条 & 弹窗 */
.toolbar-row {
  display: flex; flex-wrap: wrap; align-items: center;
  justify-content: space-between; gap: 10px; margin-bottom: 18px;
}
.stepper { position: relative; display: inline-flex; align-items: center; gap: 5px; }
.date-pill {
  height: 32px; padding: 0 12px; border-radius: 999px;
  border: 1px solid var(--line-strong); background: var(--surface);
  color: var(--ink); font-size: 13px; font-weight: 600;
  font-variant-numeric: tabular-nums;
  display: inline-flex; align-items: center; gap: 6px;
}
.date-pill:hover { background: var(--surface-soft); }
.pop-menu {
  position: absolute; top: calc(100% + 6px); left: 0; z-index: 60;
  width: min(360px, 88vw); max-height: 68vh; overflow-y: auto;
  background: var(--surface); border: 1px solid var(--line-strong);
  border-radius: var(--radius); box-shadow: var(--shadow-pop);
  padding: 10px;
}
.pop-month-label {
  font-size: 11.5px; font-weight: 650; color: var(--muted);
  padding: 8px 8px 4px; letter-spacing: 0.02em;
  position: sticky; top: 0; background: var(--surface);
}
.pop-day-btn {
  width: 100%; border: 0; background: transparent; text-align: left;
  padding: 7px 9px; border-radius: 8px; display: grid; gap: 2px;
}
.pop-day-btn:hover { background: var(--surface-soft); }
.pop-day-btn.active { background: var(--nav-active); }
.pop-day-top { display: flex; justify-content: space-between; align-items: center; font-size: 13px; font-weight: 600; color: var(--ink); font-variant-numeric: tabular-nums; }
.pop-day-counts { font-size: 11.5px; color: var(--muted); font-weight: 400; }
.pop-day-tldr { font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* 筛选 Chip 条 */
.chip-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 12px; }
.chip {
  border-radius: 999px; padding: 4px 11px; font-size: 12.5px; font-weight: 500;
  border: 1px solid var(--line); background: var(--surface); color: var(--muted);
  text-decoration: none;
}
.chip:hover { color: var(--ink); background: var(--surface-soft); text-decoration: none; }
.chip[aria-pressed="true"], .chip.active {
  background: var(--accent); color: var(--accent-ink); border-color: var(--accent);
}
.chip-sep { width: 1px; height: 15px; background: var(--line-strong); margin: 0 3px; }

/* 今日洞察 Hero 卡片 */
.insight-card {
  background: var(--insight-bg);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 20px 22px;
  margin-bottom: 18px;
}
.insight-kicker {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
  font-size: 12px; font-weight: 600; color: var(--muted);
  letter-spacing: 0.02em; margin-bottom: 10px;
}
.insight-tldr {
  font-size: 17.5px; font-weight: 700; color: var(--ink);
  line-height: 1.5; letter-spacing: -0.015em; margin: 0 0 10px;
}
.insight-body {
  font-size: 14.5px; color: var(--ink-body); line-height: 1.78;
}
.insight-body p { margin: 0 0 8px; }
.insight-body p:last-child { margin-bottom: 0; }
.stat-strip {
  display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px;
  padding-top: 12px; border-top: 1px solid var(--line);
}
.stat-pill {
  font-size: 12px; color: var(--muted); background: var(--surface-soft);
  padding: 3px 9px; border-radius: 999px; font-variant-numeric: tabular-nums;
  border: 0; text-decoration: none; display: inline-flex; align-items: center; gap: 4px;
}
.stat-pill strong { color: var(--ink); font-weight: 650; }
button.stat-pill:hover { background: var(--nav-active); color: var(--ink); }

/* 持续关注条（首页折叠/网格） */
.storyline-strip {
  margin-bottom: 22px;
}
.section-head {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  margin: 24px 0 12px;
}
.section-head.compact { margin-top: 8px; }
.section-title {
  margin: 0; font-size: 15.5px; font-weight: 700; color: var(--ink);
  display: inline-flex; align-items: center; gap: 7px; letter-spacing: -0.01em;
}
.section-count {
  font-size: 12px; font-weight: 600; color: var(--muted);
  background: var(--surface-soft); padding: 1px 8px; border-radius: 999px;
  font-variant-numeric: tabular-nums;
}
.section-link {
  font-size: 12.5px; color: var(--muted); border: 0; background: transparent; padding: 3px 6px;
}
.section-link:hover { color: var(--ink); background: var(--surface-soft); }

.storyline-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 10px;
}
.storyline-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 14px 16px;
  text-align: left;
  display: grid;
  gap: 7px;
  transition: border-color .14s, background .14s;
  cursor: pointer;
}
.storyline-card:hover { border-color: var(--line-strong); background: var(--surface-soft); }
.storyline-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 11.5px; color: var(--muted); }
.storyline-span {
  padding: 1px 7px; border-radius: 999px;
  background: var(--cat-industry-bg); color: var(--cat-industry-ink);
  font-weight: 600; font-variant-numeric: tabular-nums;
}
.storyline-title { font-size: 14.5px; font-weight: 650; color: var(--ink); line-height: 1.4; }
.storyline-reason { font-size: 13px; color: var(--ink-body); line-height: 1.65; }

/* 新闻故事卡片（头条 / 核心动态） */
.story-list { display: grid; gap: 12px; }
.story-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 18px 20px;
  transition: border-color .14s;
}
.story-card.is-headline {
  border-color: var(--line-strong);
}
.story-head { display: grid; gap: 8px; }
.story-title-row {
  display: flex; align-items: flex-start; gap: 8px;
}
.story-emoji { font-size: 18px; line-height: 1.4; flex-shrink: 0; }
.story-title {
  margin: 0; font-size: 16.5px; font-weight: 700; color: var(--ink);
  line-height: 1.42; letter-spacing: -0.015em;
}
.story-meta {
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
  font-size: 12px; color: var(--muted);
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
  font-size: 15px;
  color: var(--ink-body);
  line-height: 1.8;
}
.story-body p { margin: 0 0 10px; }
.story-body p:last-child { margin-bottom: 0; }

/* 信号分析高亮块 */
.signal-box {
  margin-top: 13px;
  padding: 11px 14px;
  background: var(--signal-bg);
  border-left: 2.5px solid var(--signal-border);
  border-radius: 0 9px 9px 0;
  font-size: 13.8px;
  color: var(--ink-body);
  line-height: 1.72;
}
.signal-label {
  font-weight: 700;
  color: var(--ink);
  margin-right: 4px;
}

/* 速览模式：折叠长正文，优先显示标题+来源+信号 */
.skim-mode .story-card:not(.expanded) .story-body { display: none; }
.skim-toggle-btn {
  display: none;
  margin-top: 8px; padding: 2px 8px; font-size: 12px;
  border: 0; background: transparent; color: var(--muted);
}
.skim-mode .skim-toggle-btn { display: inline-flex; align-items: center; gap: 4px; }
.skim-toggle-btn:hover { color: var(--ink); background: var(--surface-soft); }

/* 其他要闻：AIHOT 紧凑速览列表 */
.brief-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
}
.brief-item {
  padding: 13px 18px;
  border-bottom: 1px solid var(--line);
  font-size: 14.2px;
  line-height: 1.7;
  color: var(--ink-body);
}
.brief-item:last-child { border-bottom: 0; }
.brief-item strong { color: var(--ink); font-weight: 650; }
.brief-item a { color: var(--muted); font-size: 13px; }
.brief-item a:hover { color: var(--ink); }

/* 历史兼容 Markdown 渲染块 */
.prose-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 24px 28px;
  font-size: 15px;
  line-height: 1.8;
  color: var(--ink-body);
}
.prose-card h1, .prose-card h2, .prose-card h3 { color: var(--ink); letter-spacing: -0.015em; }
.prose-card h2 { font-size: 17.5px; margin: 1.4em 0 0.6em; padding-top: 0.8em; border-top: 1px solid var(--line); }
.prose-card h2:first-child { margin-top: 0; padding-top: 0; border-top: 0; }
.prose-card h3 { font-size: 15.5px; margin: 1.2em 0 0.45em; }
.prose-card ul, .prose-card ol { padding-left: 1.4em; }
.prose-card li { margin: 0.4em 0; }
.prose-card table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 13.5px; }
.prose-card th, .prose-card td { border: 1px solid var(--line-strong); padding: 8px 10px; text-align: left; }
.prose-card th { background: var(--surface-soft); color: var(--ink); }
.prose-card blockquote { margin: 1em 0; padding: 6px 14px; border-left: 2.5px solid var(--line-strong); color: var(--muted); }

/* 信号库（Archive）搜索与列表 */
.search-wrap { position: relative; margin-bottom: 12px; }
.search-input {
  width: 100%; height: 42px; border-radius: 999px;
  background: var(--surface); border: 1px solid var(--line-strong);
  padding: 0 40px 0 38px; font-size: 14px; outline: none;
}
.search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--line); }
.search-icon {
  position: absolute; left: 14px; top: 50%; transform: translateY(-50%);
  color: var(--muted); pointer-events: none; display: inline-flex;
}
.search-clear {
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
  border: 0; background: transparent; color: var(--muted); padding: 4px 8px; font-size: 14px;
}

.item-list { display: grid; gap: 6px; }
.item-row {
  display: grid; grid-template-columns: auto minmax(0, 1fr) auto;
  gap: 10px; align-items: center;
  background: var(--surface); border: 1px solid var(--line);
  border-radius: 10px; padding: 11px 14px;
  transition: border-color .14s, background .14s;
}
.item-row:hover { border-color: var(--line-strong); background: var(--surface-soft); }
.grade-badge {
  width: 24px; height: 24px; border-radius: 7px;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 11.5px; font-weight: 700; flex-shrink: 0;
  border: 1px solid transparent;
}
.grade-S { background: var(--grade-s-bg); color: var(--grade-s-ink); border-color: var(--grade-s-border); }
.grade-A { background: var(--grade-a-bg); color: var(--grade-a-ink); border-color: var(--grade-a-border); }
.grade-B, .grade-C { background: var(--grade-b-bg); color: var(--grade-b-ink); border-color: var(--grade-b-border); }

.item-main { min-width: 0; display: grid; gap: 4px; }
.item-title {
  font-size: 14.5px; font-weight: 600; color: var(--ink);
  text-decoration: none; line-height: 1.4;
}
.item-title:hover { text-decoration: underline; }
.item-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 12px; color: var(--muted); }
.cat-tag {
  padding: 1px 7px; border-radius: 999px; font-size: 11.5px; font-weight: 550;
}
.cat-ai-models { background: var(--cat-models-bg); color: var(--cat-models-ink); }
.cat-industry { background: var(--cat-industry-bg); color: var(--cat-industry-ink); }
.cat-ai-products { background: var(--cat-products-bg); color: var(--cat-products-ink); }
.cat-paper { background: var(--cat-paper-bg); color: var(--cat-paper-ink); }
.cat-tip { background: var(--cat-tip-bg); color: var(--cat-tip-ink); }
.unsel-tag { font-size: 11px; color: var(--faint); border: 1px dashed var(--line-strong); padding: 0 6px; border-radius: 999px; }

.item-side { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
.day-jump-btn {
  font-size: 12px; color: var(--muted); padding: 4px 8px; border-radius: 7px;
  border: 1px solid var(--line); background: transparent; font-variant-numeric: tabular-nums;
}
.day-jump-btn:hover { color: var(--ink); background: var(--surface); border-color: var(--line-strong); }

.load-more-wrap { display: flex; justify-content: center; margin: 18px 0; }

/* 趋势脉搏（Trends） */
.kpi-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px; margin-bottom: 18px;
}
.kpi-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 15px 16px; box-shadow: var(--shadow);
}
.kpi-label { font-size: 12px; color: var(--muted); font-weight: 500; }
.kpi-val { font-size: 26px; font-weight: 700; color: var(--ink); letter-spacing: -0.03em; margin-top: 4px; font-variant-numeric: tabular-nums; }
.kpi-sub { font-size: 12px; color: var(--faint); margin-top: 2px; }

.panel-card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); padding: 18px 20px; box-shadow: var(--shadow);
  margin-bottom: 14px;
}
.panel-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; margin-bottom: 14px; }
.panel-title { margin: 0; font-size: 15px; font-weight: 700; color: var(--ink); }
.panel-hint { font-size: 12px; color: var(--muted); }

.pulse-chart {
  display: flex; align-items: flex-end; gap: 4px;
  height: 128px; padding-top: 10px; overflow-x: auto;
}
.pulse-col {
  flex: 1 0 12px; min-width: 10px; max-width: 24px;
  display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
  height: 100%; border: 0; background: transparent; padding: 0; cursor: pointer;
}
.pulse-col:hover .pulse-bar { opacity: 1; }
.pulse-bar {
  width: 100%; border-radius: 4px 4px 2px 2px;
  background: var(--line-strong); opacity: 0.78;
  display: flex; flex-direction: column; justify-content: flex-end; overflow: hidden;
  transition: opacity .12s;
}
.pulse-bar-s { background: var(--grade-s-ink); width: 100%; }
.pulse-bar-sel { background: var(--accent); width: 100%; opacity: 0.72; }
.pulse-axis {
  display: flex; justify-content: space-between; margin-top: 8px;
  font-size: 11.5px; color: var(--faint); font-variant-numeric: tabular-nums;
}

.two-col { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }
.bar-list { display: grid; gap: 9px; }
.bar-row {
  display: grid; grid-template-columns: 92px minmax(0, 1fr) 44px;
  align-items: center; gap: 10px; font-size: 13px;
}
.bar-btn {
  border: 0; background: transparent; padding: 0; text-align: left;
  color: var(--ink-body); font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.bar-btn:hover { color: var(--ink); text-decoration: underline; background: transparent; }
.bar-track { height: 8px; background: var(--surface-soft); border-radius: 999px; overflow: hidden; }
.bar-fill { height: 100%; background: var(--accent); border-radius: 999px; opacity: 0.82; }
.bar-num { text-align: right; font-size: 12.5px; color: var(--muted); font-variant-numeric: tabular-nums; }

.rss-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }
.rss-col-title { font-size: 13px; font-weight: 650; color: var(--ink); margin-bottom: 8px; padding-bottom: 6px; border-bottom: 1px solid var(--line); }
.rss-pills { display: flex; flex-wrap: wrap; gap: 6px; }

/* Toast & 空态 */
.toast {
  position: fixed; right: 20px; bottom: 22px; z-index: 90;
  background: var(--toast-bg); color: var(--toast-ink);
  padding: 10px 15px; border-radius: 10px; font-size: 13px; font-weight: 500;
  box-shadow: var(--shadow-pop); opacity: 0; pointer-events: none;
  transform: translateY(8px); transition: opacity .18s, transform .18s;
}
.toast.show { opacity: 1; transform: translateY(0); }
.empty-state {
  text-align: center; padding: 48px 20px; color: var(--muted); font-size: 14px;
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
}
.back-top {
  position: fixed; right: 20px; bottom: 24px; z-index: 50;
  width: 38px; height: 38px; border-radius: 50%;
  border: 1px solid var(--line-strong); background: var(--surface); color: var(--ink);
  box-shadow: var(--shadow); display: inline-flex; align-items: center; justify-content: center;
  opacity: 0; visibility: hidden; transition: opacity .18s, visibility .18s;
}
.back-top.show { opacity: 1; visibility: visible; }

/* 移动端适配（底部 Tab Bar + 顶部紧凑品牌栏） */
@media (max-width: 820px) {
  .app-shell { grid-template-columns: 1fr; }
  .sidebar {
    position: sticky; top: 0; height: auto; flex-direction: row;
    align-items: center; justify-content: space-between;
    padding: 10px 14px; border-right: 0; border-bottom: 1px solid var(--line);
  }
  .brand { width: auto; padding: 0; }
  .brand-sub, .sidebar-meta { display: none; }
  .nav {
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 70;
    margin: 0; padding: 6px 8px calc(6px + env(safe-area-inset-bottom, 0px));
    background: var(--mobile-nav); border-top: 1px solid var(--line);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    grid-template-columns: repeat(4, 1fr); gap: 4px;
  }
  .nav-item {
    height: 46px; flex-direction: column; justify-content: center; gap: 3px;
    padding: 4px; font-size: 11px; text-align: center;
  }
  .nav-label-full { display: none; }
  .nav-label-short { display: inline; }
  .sidebar-foot { margin-top: 0; padding-top: 0; border-top: 0; }
  .main { padding: 16px 14px calc(80px + env(safe-area-inset-bottom, 0px)); }
  .story-card, .insight-card, .prose-card { padding: 15px 16px; }
  .storyline-grid { grid-template-columns: 1fr; }
  .item-row { grid-template-columns: auto minmax(0, 1fr); }
  .item-side { grid-column: 2; justify-content: flex-start; }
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

  const state = {
    manifest: null,
    monthCache: {},
    itemsCache: null,
    summariesCache: null,
    view: 'daily',
    currentDate: '',
    skimMode: localStorage.getItem('aidaily-skim') === '1',
    summaryMonth: '',
    archive: {
      q: '',
      grade: 'all',
      cat: 'all',
      scope: 'selected', // selected | all | unselected
      range: '30',       // 7 | 30 | 90 | all
      limit: 50
    }
  };

  // --- Theme ---
  const themeBtn = document.getElementById('theme-toggle');
  function applyTheme(t) {
    if (t === 'auto') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', t);
    if (themeBtn) {
      const label = t === 'dark' ? '深色' : t === 'light' ? '浅色' : '自动';
      const icon = t === 'dark' ? '🌙' : t === 'light' ? '☀️' : '🌗';
      themeBtn.innerHTML = `<span>${icon}</span><span>${label}</span>`;
    }
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const cur = localStorage.getItem('aidaily-theme') || 'auto';
      const next = cur === 'auto' ? 'light' : cur === 'light' ? 'dark' : 'auto';
      localStorage.setItem('aidaily-theme', next);
      applyTheme(next);
    });
    applyTheme(localStorage.getItem('aidaily-theme') || 'auto');
  }

  // --- Toast ---
  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2200);
  }

  // --- Helpers ---
  function esc(str) {
    return String(str || '').replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
  }
  function formatDateWithDay(iso) {
    if (!iso) return '';
    const [y, m, d] = iso.split('-').map(Number);
    const dt = new Date(y, m - 1, d);
    return `${iso} · ${WEEKDAYS[dt.getDay()] || ''}`;
  }
  async function fetchJson(url) {
    const res = await fetch(url);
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

  // --- Navigation & Hash Routing ---
  function setActiveNav(view) {
    document.querySelectorAll('.nav-item[data-view]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.view === view);
    });
    ['daily', 'storylines', 'archive', 'trends'].forEach(v => {
      const sec = document.getElementById(`view-${v}`);
      if (sec) sec.hidden = (v !== view);
    });
  }

  function updateHash(hash) {
    if (location.hash !== hash) {
      history.replaceState(null, '', hash);
    }
  }

  async function navigate(view, opts = {}) {
    state.view = view;
    setActiveNav(view);
    if (view === 'daily') {
      const targetDate = opts.date || state.currentDate || state.manifest.latest_date;
      state.currentDate = state.manifest.dates.includes(targetDate) ? targetDate : state.manifest.latest_date;
      updateHash(`#day/${state.currentDate}`);
      await renderDailyView(state.currentDate);
    } else if (view === 'storylines') {
      if (opts.month) state.summaryMonth = opts.month;
      updateHash(state.summaryMonth ? `#storylines/${state.summaryMonth}` : '#storylines');
      await renderStorylinesView();
    } else if (view === 'archive') {
      if (opts.q !== undefined) state.archive.q = opts.q;
      if (opts.cat !== undefined) state.archive.cat = opts.cat;
      if (opts.grade !== undefined) state.archive.grade = opts.grade;
      if (opts.scope !== undefined) state.archive.scope = opts.scope;
      if (opts.range !== undefined) state.archive.range = opts.range;
      state.archive.limit = 50;
      updateHash('#archive');
      await renderArchiveView();
    } else if (view === 'trends') {
      updateHash('#trends');
      renderTrendsView();
    }
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  async function handleHash() {
    if (!state.manifest) return;
    const raw = (location.hash || '').replace(/^#/, '');
    if (!raw || raw.startsWith('day/')) {
      const d = raw.startsWith('day/') ? raw.slice(4) : state.manifest.latest_date;
      await navigate('daily', { date: d });
    } else if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) {
      await navigate('daily', { date: raw });
    } else if (raw === 'storylines' || raw.startsWith('storylines/')) {
      const m = raw.includes('/') ? raw.split('/')[1] : '';
      await navigate('storylines', { month: m });
    } else if (raw.startsWith('archive')) {
      await navigate('archive');
    } else if (raw === 'trends') {
      await navigate('trends');
    } else {
      await navigate('daily', { date: state.manifest.latest_date });
    }
  }

  // --- Render: Daily Briefing ---
  function renderStoryCard(st, isHeadline) {
    const sourcesHtml = (st.sources || []).map(s => {
      if (s.url) {
        return `<a class="source-pill" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)} ↗</a>`;
      }
      return `<span class="source-pill">${esc(s.name)}</span>`;
    }).join('');
    const timeHtml = st.time ? `<span class="story-time">${esc(st.time)}</span>` : '';
    const signalHtml = st.signal_html
      ? `<div class="signal-box"><span class="signal-label">信号：</span>${st.signal_html}</div>`
      : '';
    const emojiHtml = st.emoji ? `<span class="story-emoji" aria-hidden="true">${esc(st.emoji)}</span>` : '';

    return `
      <article class="story-card ${isHeadline ? 'is-headline' : ''}">
        <div class="story-head">
          <div class="story-title-row">
            ${emojiHtml}
            <h3 class="story-title">${esc(st.title)}</h3>
          </div>
          <div class="story-meta">${sourcesHtml}${timeHtml}</div>
        </div>
        ${st.body_html ? `<div class="story-body">${st.body_html}</div>` : ''}
        ${st.body_html ? `<button type="button" class="skim-toggle-btn" data-expand-story>展开全文 ▾</button>` : ''}
        ${signalHtml}
      </article>
    `;
  }

  async function renderDailyView(dayDate) {
    const container = document.getElementById('daily-content');
    const meta = state.manifest.date_meta[dayDate];
    if (!meta) return;

    // Update stepper UI
    const idx = state.manifest.dates.indexOf(dayDate);
    document.getElementById('date-label').textContent = formatDateWithDay(dayDate);
    document.getElementById('btn-prev-day').disabled = (idx >= state.manifest.dates.length - 1);
    document.getElementById('btn-next-day').disabled = (idx <= 0);
    const latestBtn = document.getElementById('btn-latest-day');
    if (latestBtn) latestBtn.hidden = (dayDate === state.manifest.latest_date);

    // Skim mode toggle state
    const skimBtn = document.getElementById('btn-skim-mode');
    if (skimBtn) {
      skimBtn.setAttribute('aria-pressed', state.skimMode ? 'true' : 'false');
      skimBtn.textContent = state.skimMode ? '⚡ 速览模式' : '📖 完整阅读';
    }
    container.classList.toggle('skim-mode', state.skimMode);

    container.innerHTML = `<div class="empty-state">正在加载 ${esc(dayDate)} 日报…</div>`;
    const monthData = await loadMonth(meta.month);
    const day = monthData.days[dayDate];
    if (!day) {
      container.innerHTML = `<div class="empty-state">未找到 ${esc(dayDate)} 的日报内容。</div>`;
      return;
    }

    let html = '';

    // 1. Hero Insight Card (if structured & has insight)
    if (day.structured && (day.insight.tldr || day.insight.body_html)) {
      const stats = day.item_stats;
      const pills = [];
      if (day.headlines.length) pills.push(`<a class="stat-pill" href="#sec-headlines">🔥 头条 <strong>${day.headlines.length}</strong></a>`);
      if (day.core.length) pills.push(`<a class="stat-pill" href="#sec-core">📌 核心 <strong>${day.core.length}</strong></a>`);
      if (day.briefs.length) pills.push(`<a class="stat-pill" href="#sec-briefs">📎 速览 <strong>${day.briefs.length}</strong></a>`);
      if (stats) {
        pills.push(`<button type="button" class="stat-pill" data-open-day-items="${esc(dayDate)}">采集池 <strong>${stats.total}</strong> · S级 <strong>${stats.s_count}</strong> →</button>`);
      }
      html += `
        <section class="insight-card">
          <div class="insight-kicker">
            <span>今日洞察 · TL;DR</span>
            <span>${esc(day.coverage || dayDate)}</span>
          </div>
          ${day.insight.tldr ? `<p class="insight-tldr">${esc(day.insight.tldr)}</p>` : ''}
          ${day.insight.body_html ? `<div class="insight-body">${day.insight.body_html}</div>` : ''}
          ${pills.length ? `<div class="stat-strip">${pills.join('')}</div>` : ''}
        </section>
      `;
    } else if (day.coverage) {
      html += `<p class="page-sub" style="margin:0 0 14px">${esc(day.coverage)}</p>`;
    }

    // 2. Active Ongoing Storylines (only on latest date so it doesn't clutter historical days)
    const activeHl = state.manifest.highlights.active || [];
    if (dayDate === state.manifest.latest_date && activeHl.length) {
      html += `
        <section class="storyline-strip">
          <div class="section-head compact">
            <h2 class="section-title">近 7 天持续关注 <span class="section-count">${activeHl.length}</span></h2>
            <button type="button" class="section-link" data-goto-view="storylines">查看全部与月度复盘 →</button>
          </div>
          <div class="storyline-grid">
            ${activeHl.map(h => `
              <div class="storyline-card" data-jump-date="${esc(h.report_date)}">
                <div class="storyline-top">
                  <span class="storyline-span">追踪 ${h.span_days} 天</span>
                  <span>更新于 ${esc(h.updated_date.slice(5))}</span>
                </div>
                <div class="storyline-title">${esc(h.title)}</div>
                <div class="storyline-reason">${esc(h.reason)}</div>
              </div>
            `).join('')}
          </div>
        </section>
      `;
    }

    // 3. Structured Sections OR Fallback HTML
    if (day.structured) {
      if (day.headlines.length) {
        html += `
          <div class="section-head" id="sec-headlines">
            <h2 class="section-title">🔥 头条 <span class="section-count">${day.headlines.length}</span></h2>
          </div>
          <div class="story-list">
            ${day.headlines.map(st => renderStoryCard(st, true)).join('')}
          </div>
        `;
      }
      if (day.core.length) {
        html += `
          <div class="section-head" id="sec-core">
            <h2 class="section-title">📌 核心动态 <span class="section-count">${day.core.length}</span></h2>
          </div>
          <div class="story-list">
            ${day.core.map(st => renderStoryCard(st, false)).join('')}
          </div>
        `;
      }
      if (day.briefs.length) {
        html += `
          <div class="section-head" id="sec-briefs">
            <h2 class="section-title">📎 其他要闻 <span class="section-count">${day.briefs.length}</span></h2>
          </div>
          <div class="brief-card">
            ${day.briefs.map(b => `<div class="brief-item">${b.raw_html}</div>`).join('')}
          </div>
        `;
      }
    } else {
      html += `<article class="prose-card">${day.fallback_html}</article>`;
    }

    container.innerHTML = html;

    // Bind card interactions
    container.querySelectorAll('[data-jump-date]').forEach(el => {
      el.addEventListener('click', () => navigate('daily', { date: el.dataset.jumpDate }));
    });
    container.querySelectorAll('[data-goto-view]').forEach(el => {
      el.addEventListener('click', () => navigate(el.dataset.gotoView));
    });
    container.querySelectorAll('[data-open-day-items]').forEach(el => {
      el.addEventListener('click', () => {
        navigate('archive', { q: el.dataset.openDayItems, scope: 'all', range: 'all', cat: 'all', grade: 'all' });
      });
    });
    container.querySelectorAll('[data-expand-story]').forEach(btn => {
      btn.addEventListener('click', () => {
        const card = btn.closest('.story-card');
        const expanded = card.classList.toggle('expanded');
        btn.textContent = expanded ? '收起正文 ▴' : '展开全文 ▾';
      });
    });
  }

  // --- Date Popover ---
  function renderDatePopover() {
    const pop = document.getElementById('date-popover');
    if (!pop) return;
    let html = '';
    for (const m of state.manifest.months) {
      html += `<div class="pop-month-label">${esc(m.month)}（${m.days_count} 期）</div>`;
      for (const d of m.dates) {
        const info = state.manifest.date_meta[d] || {};
        const active = d === state.currentDate ? 'active' : '';
        const counts = info.structured ? `${info.headlines}头条·${info.core}核心` : '归档';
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

  // --- Render: Storylines & Monthly Summaries ---
  async function renderStorylinesView() {
    const activeWrap = document.getElementById('storylines-active');
    const summaryTabs = document.getElementById('summary-month-tabs');
    const summaryBody = document.getElementById('summary-content');

    const activeHl = state.manifest.highlights.active || [];
    const pastHl = state.manifest.highlights.past || [];

    if (activeHl.length) {
      activeWrap.innerHTML = `
        <div class="storyline-grid">
          ${activeHl.map(h => `
            <div class="storyline-card" data-jump-date="${esc(h.report_date)}">
              <div class="storyline-top">
                <span class="storyline-span">追踪 ${h.span_days} 天 · 始于 ${esc(h.first_date.slice(5))}</span>
                <span>更新于 ${esc(h.updated_date)}</span>
              </div>
              <div class="storyline-title">${esc(h.title)}</div>
              <div class="storyline-reason">${esc(h.reason)}</div>
            </div>
          `).join('')}
        </div>
      `;
    } else {
      activeWrap.innerHTML = `<div class="empty-state">当前无活跃跨日事件线。</div>`;
    }
    if (pastHl.length) {
      activeWrap.innerHTML += `
        <div class="section-head"><h3 class="section-title" style="font-size:14px;color:var(--muted)">历史已归档事件线 <span class="section-count">${pastHl.length}</span></h3></div>
        <div class="storyline-grid">
          ${pastHl.map(h => `
            <div class="storyline-card" style="opacity:0.78" data-jump-date="${esc(h.report_date)}">
              <div class="storyline-top">
                <span>${esc(h.first_date)} → ${esc(h.updated_date)}</span>
                <span>${esc(h.status)}</span>
              </div>
              <div class="storyline-title">${esc(h.title)}</div>
              <div class="storyline-reason">${esc(h.reason)}</div>
            </div>
          `).join('')}
        </div>
      `;
    }
    activeWrap.querySelectorAll('[data-jump-date]').forEach(el => {
      el.addEventListener('click', () => navigate('daily', { date: el.dataset.jumpDate }));
    });

    const sumList = state.manifest.summaries || [];
    if (!sumList.length) {
      summaryTabs.innerHTML = '';
      summaryBody.innerHTML = `<div class="empty-state">暂无月度复盘。</div>`;
      return;
    }
    if (!state.summaryMonth || !sumList.some(s => s.month === state.summaryMonth)) {
      state.summaryMonth = sumList[0].month;
    }
    summaryTabs.innerHTML = sumList.map(s => `
      <button type="button" class="chip" data-sum-month="${esc(s.month)}" aria-pressed="${s.month === state.summaryMonth ? 'true' : 'false'}">${esc(s.month)}</button>
    `).join('');
    summaryTabs.querySelectorAll('[data-sum-month]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.summaryMonth = btn.dataset.sumMonth;
        renderStorylinesView();
      });
    });

    summaryBody.innerHTML = `<div class="empty-state">正在加载 ${esc(state.summaryMonth)} 月度复盘…</div>`;
    const summaries = await loadSummaries();
    const cur = summaries[state.summaryMonth];
    if (cur) {
      summaryBody.innerHTML = `<article class="prose-card">${cur.html}</article>`;
    } else {
      summaryBody.innerHTML = `<div class="empty-state">暂无该月复盘内容。</div>`;
    }
  }

  // --- Render: Archive (Signal Database) ---
  async function renderArchiveView() {
    const listWrap = document.getElementById('archive-list');
    const countEl = document.getElementById('archive-count');
    const searchInput = document.getElementById('archive-search');
    if (searchInput && searchInput.value !== state.archive.q) {
      searchInput.value = state.archive.q;
    }

    // Sync filter chip pressed states
    document.querySelectorAll('[data-filter-grade]').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.filterGrade === state.archive.grade ? 'true' : 'false');
    });
    document.querySelectorAll('[data-filter-cat]').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.filterCat === state.archive.cat ? 'true' : 'false');
    });
    document.querySelectorAll('[data-filter-scope]').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.filterScope === state.archive.scope ? 'true' : 'false');
    });
    document.querySelectorAll('[data-filter-range]').forEach(b => {
      b.setAttribute('aria-pressed', b.dataset.filterRange === state.archive.range ? 'true' : 'false');
    });

    if (!state.itemsCache) {
      listWrap.innerHTML = `<div class="empty-state">正在加载全量信号库…</div>`;
    }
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

    countEl.textContent = `共匹配 ${filtered.length} 条信号`;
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
        ? `<button type="button" class="day-jump-btn" data-jump-date="${esc(it.d)}">${esc(it.d)} 日报</button>`
        : `<span class="page-sub">${esc(it.d)}</span>`;
      return `
        <div class="item-row">
          <span class="grade-badge grade-${esc(it.g)}">${esc(it.g)}</span>
          <div class="item-main">
            ${titleHtml}
            <div class="item-meta">
              <span class="cat-tag cat-${esc(it.c)}">${esc(catLabel)}</span>
              <span>${esc(it.s)}</span>
              ${!it.sel ? `<span class="unsel-tag">采集池遗珠</span>` : ''}
            </div>
          </div>
          <div class="item-side">${jumpBtn}</div>
        </div>
      `;
    }).join('') + `</div>`;

    if (filtered.length > slice.length) {
      html += `
        <div class="load-more-wrap">
          <button type="button" class="btn-xs" id="btn-load-more">加载更多（剩余 ${filtered.length - slice.length} 条）</button>
        </div>
      `;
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

  // --- Render: Trends & Pulse ---
  function renderTrendsView() {
    const st = state.manifest.stats;
    document.getElementById('trends-kpis').innerHTML = `
      <div class="kpi-card">
        <div class="kpi-label">累计归档天数</div>
        <div class="kpi-val">${st.total_days}</div>
        <div class="kpi-sub">覆盖 ${st.total_months} 个月份</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">结构化信号池</div>
        <div class="kpi-val">${st.total_items}</div>
        <div class="kpi-sub">精选 ${st.selected_items} · 遗珠 ${st.unselected_items}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">S 级重磅事件</div>
        <div class="kpi-val">${st.s_items}</div>
        <div class="kpi-sub">A 级 ${st.a_items} · B 级 ${st.b_items}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">覆盖独立信源</div>
        <div class="kpi-val">${st.unique_sources}</div>
        <div class="kpi-sub">含 RSS 固定源 + 突发检索</div>
      </div>
    `;

    // 45-day pulse chart
    const pulse = st.daily_pulse || [];
    const maxTotal = Math.max(1, ...pulse.map(p => p.total));
    document.getElementById('pulse-chart').innerHTML = pulse.map(p => {
      const hTotal = Math.max(8, Math.round((p.total / maxTotal) * 100));
      const hS = p.total ? Math.round((p.s / p.total) * 100) : 0;
      const hSel = p.total ? Math.round((Math.max(0, p.selected - p.s) / p.total) * 100) : 0;
      return `
        <button type="button" class="pulse-col" data-pulse-date="${esc(p.date)}"
          title="${esc(p.date)}：共采集 ${p.total} 条（精选 ${p.selected}，S级 ${p.s}）">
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

    // Category distribution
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

    // Top sources
    const srcs = (st.top_sources || []).slice(0, 10);
    const maxSrc = Math.max(1, ...srcs.map(s => s.count));
    document.getElementById('source-bars').innerHTML = srcs.map(s => `
      <div class="bar-row">
        <button type="button" class="bar-btn" data-trend-src="${esc(s.name)}">${esc(s.name)}</button>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round(s.count / maxSrc * 100)}%"></div></div>
        <span class="bar-num">${s.count}</span>
      </div>
    `).join('');
    document.querySelectorAll('[data-trend-src]').forEach(btn => {
      btn.addEventListener('click', () => navigate('archive', { q: btn.dataset.trendSrc, scope: 'all', range: 'all', cat: 'all' }));
    });

    // Monitored RSS Feeds
    const feeds = state.manifest.rss_feeds || { domestic: [], international: [] };
    document.getElementById('rss-list').innerHTML = `
      <div>
        <div class="rss-col-title">中文垂直媒体（${feeds.domestic.length}）</div>
        <div class="rss-pills">
          ${feeds.domestic.map(f => `<a class="source-pill" href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">${esc(f.name)}</a>`).join('')}
        </div>
      </div>
      <div>
        <div class="rss-col-title">海外一手信源（${feeds.international.length}）</div>
        <div class="rss-pills">
          ${feeds.international.map(f => `<a class="source-pill" href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">${esc(f.name)}</a>`).join('')}
        </div>
      </div>
    `;
  }

  // --- Wire Global Events ---
  function bindEvents() {
    // Sidebar nav
    document.querySelectorAll('[data-view]').forEach(el => {
      el.addEventListener('click', () => navigate(el.dataset.view));
    });

    // Daily stepper
    document.getElementById('btn-prev-day').addEventListener('click', () => {
      const idx = state.manifest.dates.indexOf(state.currentDate);
      if (idx >= 0 && idx < state.manifest.dates.length - 1) {
        navigate('daily', { date: state.manifest.dates[idx + 1] });
      }
    });
    document.getElementById('btn-next-day').addEventListener('click', () => {
      const idx = state.manifest.dates.indexOf(state.currentDate);
      if (idx > 0) {
        navigate('daily', { date: state.manifest.dates[idx - 1] });
      }
    });
    document.getElementById('btn-latest-day').addEventListener('click', () => {
      navigate('daily', { date: state.manifest.latest_date });
    });

    // Date popover
    const popBtn = document.getElementById('btn-date-picker');
    const pop = document.getElementById('date-popover');
    popBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (pop.hidden) renderDatePopover();
      pop.hidden = !pop.hidden;
    });
    document.addEventListener('click', (e) => {
      if (!pop.hidden && !pop.contains(e.target) && e.target !== popBtn) {
        pop.hidden = true;
      }
    });

    // Skim mode toggle
    document.getElementById('btn-skim-mode').addEventListener('click', () => {
      state.skimMode = !state.skimMode;
      localStorage.setItem('aidaily-skim', state.skimMode ? '1' : '0');
      const container = document.getElementById('daily-content');
      container.classList.toggle('skim-mode', state.skimMode);
      const btn = document.getElementById('btn-skim-mode');
      btn.setAttribute('aria-pressed', state.skimMode ? 'true' : 'false');
      btn.textContent = state.skimMode ? '⚡ 速览模式' : '📖 完整阅读';
      showToast(state.skimMode ? '已切换速览模式（优先展示标题与信号）' : '已切换完整阅读模式');
    });

    // Copy Link & Copy Markdown
    document.getElementById('btn-copy-link').addEventListener('click', async () => {
      const url = `${location.origin}${location.pathname}#day/${state.currentDate}`;
      try {
        await navigator.clipboard.writeText(url);
        showToast('已复制本期链接');
      } catch {
        showToast('复制失败，请手动复制地址栏');
      }
    });
    document.getElementById('btn-copy-md').addEventListener('click', async () => {
      const meta = state.manifest.date_meta[state.currentDate];
      if (!meta) return;
      const monthData = await loadMonth(meta.month);
      const day = monthData.days[state.currentDate];
      if (!day || !day.raw_md) return;
      try {
        await navigator.clipboard.writeText(day.raw_md);
        showToast('已复制本期 Markdown');
      } catch {
        showToast('复制失败');
      }
    });

    // Archive filters
    const searchInput = document.getElementById('archive-search');
    let searchTimer = null;
    searchInput.addEventListener('input', () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.archive.q = searchInput.value;
        state.archive.limit = 50;
        renderArchiveView();
      }, 150);
    });
    document.getElementById('archive-search-clear').addEventListener('click', () => {
      searchInput.value = '';
      state.archive.q = '';
      state.archive.limit = 50;
      renderArchiveView();
      searchInput.focus();
    });
    document.querySelectorAll('[data-filter-grade]').forEach(b => {
      b.addEventListener('click', () => { state.archive.grade = b.dataset.filterGrade; state.archive.limit = 50; renderArchiveView(); });
    });
    document.querySelectorAll('[data-filter-cat]').forEach(b => {
      b.addEventListener('click', () => { state.archive.cat = b.dataset.filterCat; state.archive.limit = 50; renderArchiveView(); });
    });
    document.querySelectorAll('[data-filter-scope]').forEach(b => {
      b.addEventListener('click', () => { state.archive.scope = b.dataset.filterScope; state.archive.limit = 50; renderArchiveView(); });
    });
    document.querySelectorAll('[data-filter-range]').forEach(b => {
      b.addEventListener('click', () => { state.archive.range = b.dataset.filterRange; state.archive.limit = 50; renderArchiveView(); });
    });

    // Keyboard shortcuts: ← / → switch days, / focuses archive search
    document.addEventListener('keydown', (e) => {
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

    // Back to top
    const backTop = document.getElementById('back-top');
    window.addEventListener('scroll', () => {
      backTop.classList.toggle('show', window.scrollY > 500);
    }, { passive: true });
    backTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

    window.addEventListener('hashchange', handleHash);
  }

  // --- Boot ---
  async function boot() {
    bindEvents();
    try {
      state.manifest = await fetchJson('data/manifest.json');
      const st = state.manifest.stats;
      const metaEl = document.getElementById('sidebar-meta');
      if (metaEl) {
        metaEl.innerHTML = `
          <div class="sidebar-meta-row"><span>最新一期</span><span class="sidebar-meta-val">${esc(state.manifest.latest_date)}</span></div>
          <div class="sidebar-meta-row"><span>归档期数</span><span class="sidebar-meta-val">${st.total_days} 天</span></div>
          <div class="sidebar-meta-row"><span>信号条目</span><span class="sidebar-meta-val">${st.total_items} 条</span></div>
        `;
      }
      await handleHash();
    } catch (err) {
      document.getElementById('daily-content').innerHTML = `<div class="empty-state">数据加载失败：${esc(err.message)}</div>`;
    }
  }

  boot();
})();
"""


def render_index_html(manifest: dict[str, Any]) -> str:
    latest_date = _html.escape(manifest.get("latest_date", ""))
    total_days = manifest.get("stats", {}).get("total_days", 0)
    total_items = manifest.get("stats", {}).get("total_items", 0)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="每日自动采集、筛选与深度解读的 AI 行业日报、持续事件追踪与结构化信号库。">
<meta property="og:title" content="AI日报 · 每日行业信号与洞察">
<meta property="og:description" content="每日 08:00 更新：头条信号、核心动态、跨日事件追踪与可检索 AI 资讯库。">
<meta property="og:type" content="website">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Crect width='28' height='28' rx='7' fill='%231d1d1f'/%3E%3Cpath d='M8 9.5h12M8 14h8M8 18.5h10' stroke='%23ffffff' stroke-width='2' stroke-linecap='round'/%3E%3Ccircle cx='19.5' cy='14' r='2' fill='%23ffffff'/%3E%3C/svg%3E">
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
<div class="app-shell">
  <aside class="sidebar">
    <button type="button" class="brand" data-view="daily" aria-label="AI日报首页">
      <span class="brand-mark" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round">
          <path d="M5 7h14M5 12h9M5 17h12"/>
          <circle cx="18.5" cy="12" r="1.8" fill="currentColor" stroke="none"/>
        </svg>
      </span>
      <span class="brand-text">
        <span class="brand-title">AI日报</span>
        <span class="brand-sub">aidaily.zhang.sarl</span>
      </span>
    </button>

    <nav class="nav" aria-label="主导航">
      <button type="button" class="nav-item active" data-view="daily">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>
        <span class="nav-label-full">今日简报</span><span class="nav-label-short">简报</span>
      </button>
      <button type="button" class="nav-item" data-view="storylines">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>
        <span class="nav-label-full">追踪与复盘</span><span class="nav-label-short">追踪</span>
      </button>
      <button type="button" class="nav-item" data-view="archive">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <span class="nav-label-full">信号库</span><span class="nav-label-short">信号库</span>
      </button>
      <button type="button" class="nav-item" data-view="trends">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 20 9 4 6 12 2 12"/></svg>
        <span class="nav-label-full">趋势脉搏</span><span class="nav-label-short">趋势</span>
      </button>
    </nav>

    <div class="sidebar-meta" id="sidebar-meta">
      <div class="sidebar-meta-row"><span>最新一期</span><span class="sidebar-meta-val">{latest_date}</span></div>
      <div class="sidebar-meta-row"><span>归档期数</span><span class="sidebar-meta-val">{total_days} 天</span></div>
      <div class="sidebar-meta-row"><span>信号条目</span><span class="sidebar-meta-val">{total_items} 条</span></div>
    </div>

    <div class="sidebar-foot">
      <button type="button" id="theme-toggle" class="theme-btn" aria-label="切换主题">🌗 自动</button>
      <a class="icon-link" href="https://github.com/Lucas-learner/ai-daily" target="_blank" rel="noopener noreferrer" title="GitHub 源码仓库" aria-label="GitHub 源码仓库">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.57.1.78-.25.78-.55v-2.16c-3.2.7-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.25.45-2.28 1.18-3.08-.12-.29-.51-1.46.11-3.04 0 0 .97-.31 3.16 1.18a10.95 10.95 0 0 1 5.76 0c2.19-1.49 3.16-1.18 3.16-1.18.62 1.58.23 2.75.11 3.04.74.8 1.18 1.83 1.18 3.08 0 4.41-2.69 5.39-5.26 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.66.79.55A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/></svg>
      </a>
    </div>
  </aside>

  <main class="main">
    <!-- 视图 1：今日简报 -->
    <section id="view-daily" class="container-narrow">
      <div class="page-head">
        <div class="page-title-group">
          <h1 class="page-title">今日简报</h1>
          <span class="page-sub">每日 08:00 自动更新</span>
        </div>
        <div class="head-actions">
          <button type="button" id="btn-skim-mode" class="btn-xs" aria-pressed="false" title="切换速览与完整阅读">📖 完整阅读</button>
          <button type="button" id="btn-copy-link" class="btn-xs" title="复制本期链接">复制链接</button>
          <button type="button" id="btn-copy-md" class="btn-xs" title="复制本期 Markdown">复制 MD</button>
        </div>
      </div>

      <div class="toolbar-row">
        <div class="stepper">
          <button type="button" id="btn-prev-day" class="btn-xs" title="前一期（←）">‹</button>
          <button type="button" id="btn-date-picker" class="date-pill" aria-haspopup="true">
            <span id="date-label">{latest_date}</span>
            <span style="font-size:11px;opacity:0.7">▾</span>
          </button>
          <button type="button" id="btn-next-day" class="btn-xs" title="后一期（→）">›</button>
          <button type="button" id="btn-latest-day" class="btn-xs" hidden>回到最新</button>
          <div id="date-popover" class="pop-menu" hidden></div>
        </div>
        <span class="page-sub">快捷键：← → 切日期 · / 搜信号</span>
      </div>

      <div id="daily-content">
        <div class="empty-state">正在加载最新日报…</div>
      </div>
    </section>

    <!-- 视图 2：追踪与复盘 -->
    <section id="view-storylines" class="container-narrow" hidden>
      <div class="page-head">
        <div class="page-title-group">
          <h1 class="page-title">追踪与复盘</h1>
          <span class="page-sub">跨日演进事件线与月度行业总结</span>
        </div>
      </div>

      <div class="section-head compact">
        <h2 class="section-title">🔎 近 7 天持续关注</h2>
      </div>
      <div id="storylines-active"></div>

      <div class="section-head" style="margin-top:32px">
        <h2 class="section-title">📚 月度复盘</h2>
      </div>
      <div class="chip-bar" id="summary-month-tabs"></div>
      <div id="summary-content"></div>
    </section>

    <!-- 视图 3：信号库 -->
    <section id="view-archive" class="container-wide" hidden>
      <div class="page-head">
        <div class="page-title-group">
          <h1 class="page-title">信号库</h1>
          <span class="page-sub" id="archive-count">全量结构化资讯检索</span>
        </div>
      </div>

      <div class="search-wrap">
        <span class="search-icon" aria-hidden="true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        </span>
        <input type="text" id="archive-search" class="search-input" placeholder="搜索公司、模型、人物、来源或日期（如 Anthropic、DeepSeek、IPO、2026-12-11）…" autocomplete="off">
        <button type="button" id="archive-search-clear" class="search-clear" aria-label="清空搜索">×</button>
      </div>

      <div class="chip-bar">
        <button type="button" class="chip" data-filter-scope="selected" aria-pressed="true">精选入选</button>
        <button type="button" class="chip" data-filter-scope="all" aria-pressed="false">全部采集池</button>
        <button type="button" class="chip" data-filter-scope="unselected" aria-pressed="false">未入选遗珠</button>
        <span class="chip-sep"></span>
        <button type="button" class="chip" data-filter-grade="all" aria-pressed="true">全部评级</button>
        <button type="button" class="chip" data-filter-grade="S" aria-pressed="false">S 级</button>
        <button type="button" class="chip" data-filter-grade="A" aria-pressed="false">A 级</button>
        <button type="button" class="chip" data-filter-grade="B" aria-pressed="false">B 级</button>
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

    <!-- 视图 4：趋势脉搏 -->
    <section id="view-trends" class="container-wide" hidden>
      <div class="page-head">
        <div class="page-title-group">
          <h1 class="page-title">趋势脉搏</h1>
          <span class="page-sub">基于结构化采集池的行业密度与信源分布</span>
        </div>
      </div>

      <div class="kpi-grid" id="trends-kpis"></div>

      <div class="panel-card">
        <div class="panel-head">
          <h2 class="panel-title">近 45 天采集与重磅事件脉搏</h2>
          <span class="panel-hint">深红 = S 级重磅 · 深灰 = 精选 · 浅灰 = 采集池</span>
        </div>
        <div class="pulse-chart" id="pulse-chart"></div>
        <div class="pulse-axis" id="pulse-axis"></div>
      </div>

      <div class="two-col">
        <div class="panel-card">
          <div class="panel-head">
            <h2 class="panel-title">分类分布</h2>
            <span class="panel-hint">点击筛选信号库</span>
          </div>
          <div class="bar-list" id="cat-bars"></div>
        </div>
        <div class="panel-card">
          <div class="panel-head">
            <h2 class="panel-title">高频信源 Top 10</h2>
            <span class="panel-hint">点击筛选该信源</span>
          </div>
          <div class="bar-list" id="source-bars"></div>
        </div>
      </div>

      <div class="panel-card">
        <div class="panel-head">
          <h2 class="panel-title">固定监控 RSS 信源清单</h2>
          <span class="panel-hint">每日 08:00 混合采集基座</span>
        </div>
        <div class="rss-grid" id="rss-list"></div>
      </div>
    </section>
  </main>
</div>

<button type="button" id="back-top" class="back-top" aria-label="返回顶部">↑</button>
<div id="toast" class="toast" role="status" aria-live="polite"></div>

<script>{SITE_JS}</script>
</body>
</html>
"""
