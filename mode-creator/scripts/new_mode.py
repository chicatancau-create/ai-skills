#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""创造模式：按模板生成一个新的「工作模式」技能骨架。

用法：
  new_mode.py <slug> --title 中文名 --brief 一句话用途 --triggers 词1,词2 [--team]

slug 只能用小写字母、数字、连字符，自动补 -mode 后缀，如 research → research-mode。
生成到技能库根目录（本脚本所在技能的上一级）下的 <slug>\\SKILL.md，已存在就拒绝。
--team 表示多代理模式，骨架里会写明复用 team-mode 的任务板、任务卡和审核清单。
"""
import argparse
import os
import re
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
LIB = os.path.dirname(SKILL_DIR)
TEMPLATE = os.path.join(SKILL_DIR, "assets", "mode_template.md")

TEAM_NOTE = ("多代理部分复用 team-mode：任务板用 `team-mode\\scripts\\board.py`，"
             "任务卡与派发提示词见 `team-mode\\references\\task_card.md`，"
             "审核清单见 `team-mode\\references\\review.md`。这里只写本模式和 team-mode 不同的地方。")


def main():
    p = argparse.ArgumentParser(description="生成工作模式技能骨架")
    p.add_argument("slug")
    p.add_argument("--title", required=True, help="中文名，如「证据研究模式」")
    p.add_argument("--brief", required=True, help="一句话用途")
    p.add_argument("--triggers", required=True, help="逗号分隔的触发词")
    p.add_argument("--team", action="store_true", help="多代理模式，复用 team-mode")
    a = p.parse_args()

    slug = a.slug.strip().lower()
    if not slug.endswith("-mode"):
        slug += "-mode"
    if not re.fullmatch(r"[a-z][a-z0-9-]*-mode", slug):
        sys.exit(f"slug 不合法：{a.slug}（只能小写字母、数字、连字符，字母开头）")

    triggers = [t.strip() for t in re.split(r"[,，]", a.triggers) if t.strip()]
    if not triggers:
        sys.exit("至少给一个触发词")

    target_dir = os.path.join(LIB, slug)
    target = os.path.join(target_dir, "SKILL.md")
    if os.path.exists(target_dir):
        sys.exit(f"已存在，不覆盖：{target_dir}")

    with open(TEMPLATE, encoding="utf-8") as f:
        text = f.read()
    # brief 末尾的句号由模板负责，避免出现「。。」
    brief = a.brief.strip().rstrip("。.")
    values = {
        "{slug}": slug,
        "{title}": a.title.strip(),
        "{brief}": brief,
        "{triggers}": ", ".join(triggers),
        "{trigger_text}": " / ".join(triggers[:4]),
        "{team_note}": TEAM_NOTE if a.team else "",
    }
    for k, v in values.items():
        text = text.replace(k, v)

    os.makedirs(target_dir)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"已生成：{target}")
    print("下一步：填完骨架里的 TODO → router.py sync → router.py match 验证能命中")


if __name__ == "__main__":
    main()
