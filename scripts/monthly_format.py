"""Shared monthly editorial requirements and archive checks."""
from pathlib import Path
import re
import sys

HEADINGS = ["月度全景", "本月大事", "三条主线", "延续与变化", "下月关注"]
GUIDE = """仅输出中文 Markdown 正文，不写一级标题。依次使用以下五个二级标题，每个只出现一次。
## 月度全景
独立加粗一句本月主题，再用一段话解释最重要的变化。
## 本月大事
按日报日期升序列 4 至 6 个关键节点，每项一行，以 - [MM/DD 日报](https://aidaily.zhang.sarl/#day/YYYY-MM-DD) 开头。只使用本月档案中存在的日期，一句话概括事实，区分计划、报道、公司披露和已落地成果。
## 三条主线
恰好三个 ### 三级标题，用短句概括判断，每条结合具体事件解释原因、影响和限制，不重复大事表。
## 延续与变化
比较前后两月的具体进展。缺上月档案时比较月内前后，禁止补造背景。
## 下月关注
列出两到三个可检验的问题，说明判断进展的具体依据。
只用材料中截至月末的信息。不要列媒体名称、来源频次、采集统计、分类分布或高频标签。不要输出 HTML 或代码块。"""


def validate(body, month, report):
    if re.findall(r"^## (.+)$", body, re.M) != HEADINGS or re.search(r"^# |来源分布|来源统计|来源 Top|按来源|精选统计|<[^>]+>",body,re.M|re.I):
        raise ValueError("月报栏目或内容不符合规范")
    _, overview, events, themes, changes, outlook = re.split(r"^## .+$",body,flags=re.M)
    if not all(s.strip() for s in (overview,events,themes,changes,outlook)):
        raise ValueError("月报存在空栏目")
    if len(re.findall(r"^### ",themes,re.M))!=3:
        raise ValueError("月报应有三条主线")
    dates = re.findall(r"^[-*] \[.*?\]\(https://aidaily\.zhang\.sarl/#day/(\d{4}-\d\d-\d\d)\)",events,re.M)
    if not 4<=len(dates)<=6 or dates!=sorted(dates) or any(
            not day.startswith(month+"-") or f"## 【{day}】" not in report for day in dates):
        raise ValueError("本月大事缺少有效的当月日报链接")
    if not 2<=len(re.findall(r"^[-*] ",outlook,re.M))<=3:
        raise ValueError("下月关注应列两至三个问题")


if __name__=="__main__":
    if sys.argv[1:] == ["--guide"]:
        print(GUIDE)
    else:
        month, draft, report = sys.argv[1:]
        validate(Path(draft).read_text(),month,Path(report).read_text())
