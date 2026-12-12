"""Shared monthly editorial requirements and archive checks."""
from pathlib import Path
import re
import sys

HEADINGS = ["月度全景", "本月大事", "核心主线", "延续与变化", "下月关注"]
GUIDE = """仅输出中文 Markdown 正文，不写一级标题。写行业研究月报，正文约 2500–3500 字，文风专业、克制、具体。依次使用以下五个二级标题，每个只出现一次。
## 月度全景
独立加粗一句本月主题，再用两段约 250–350 字交代主要变化、关键矛盾和影响判断的证据。
## 本月大事
按日报日期升序列 8 至 12 个关键节点，每项一行，以 - [MM/DD 日报](https://aidaily.zhang.sarl/#day/YYYY-MM-DD) 开头。只使用本月档案中存在的日期，一句话概括事实，区分计划、报道、公司披露和已落地成果。
## 核心主线
按材料选 4 到 6 条主线，每条使用 ### 三级标题概括判断，正文合计约 1200–1800 字。每条分两段，结合可追溯事件、数字与不同企业的选择，推演原因、利益变化、间接影响及判断的局限。区分融资上限与到账、收入与年化估算，避免口号、设问和大事表复述。
## 延续与变化
用约 300 字核对上月判断，指出本月延续、反转及新增变量。缺上月档案时比较月内前后，禁止补造背景。
## 下月关注
列出 4 至 6 项，每项用 - **主题** 开头，给出具体观察对象、时间节点或验证指标。
只用材料中截至月末的信息。不要列媒体名称、来源频次、采集统计、分类分布或高频标签。不要输出 HTML 或代码块。"""


def validate(body, month, report):
    if re.findall(r"^## (.+)$", body, re.M) != HEADINGS or re.search(r"^# |来源分布|来源统计|来源 Top|按来源|精选统计|<[^>]+>",body,re.M|re.I):
        raise ValueError("月报栏目或内容不符合规范")
    _, overview, events, themes, changes, outlook = re.split(r"^## .+$",body,flags=re.M)
    if not all(s.strip() for s in (overview,events,themes,changes,outlook)):
        raise ValueError("月报存在空栏目")
    visible = re.sub(r"\[[^\]]*\]\([^)]+\)|[\s#*-]", "", body)
    if len(visible) < 2100 or len(themes.strip()) < 950:
        raise ValueError("月报或核心分析篇幅不足，请补充事实与推演")
    if not 4 <= len(re.findall(r"^### ",themes,re.M)) <= 6:
        raise ValueError("核心主线应为四至六条")
    dates = re.findall(r"^[-*] \[.*?\]\(https://aidaily\.zhang\.sarl/#day/(\d{4}-\d\d-\d\d)\)",events,re.M)
    if not 8<=len(dates)<=12 or dates!=sorted(dates) or any(
            not day.startswith(month+"-") or f"## 【{day}】" not in report for day in dates):
        raise ValueError("本月大事缺少有效的当月日报链接")
    if not 4<=len(re.findall(r"^[-*] ",outlook,re.M))<=6:
        raise ValueError("下月关注应列四至六项")


if __name__=="__main__":
    if sys.argv[1:] == ["--guide"]:
        print(GUIDE)
    else:
        month, draft, report = sys.argv[1:]
        validate(Path(draft).read_text(),month,Path(report).read_text())
