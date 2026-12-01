#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""创造模式：新建模式 / 技能，并管理 Agent 自建技能的生命周期（试用 → 留用 / 清退）。

纯标准库。用法：
  skill_life.py new <slug> --kind mode|skill --title 中文名 --brief 一句话 --triggers 词1,词2
                [--team] [--owner agent|user] --why "为什么造"
  skill_life.py use    <name> --task "用在什么任务上" [--ok|--bad]
  skill_life.py keep   <name> --note "留用理由"
  skill_life.py retire <name> --reason "清退理由" [--user-confirmed]
  skill_life.py list

- 新技能生成到技能库 D:\\Skills\\<slug>\\SKILL.md，登记到台账并跑 router.py sync。
- kind=mode 自动补 -mode 后缀；kind=skill 不补。
- 台账在 %AI_SHARED_SKILLS_STATE_DIR%\\mode-creator\\ledger.json（默认 D:\\AI-Tool-State），
  不写进技能源目录。
- retire 只处理台账里的技能：移到 D:\\Skills-disabled\\<名>-<时间>（可恢复，不删除），
  撤掉默认窗口里的联接，再 sync。owner=user 的技能必须带 --user-confirmed。
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
LIB = os.path.dirname(SKILL_DIR)
ACTIVE = r"D:\Skills-active"
DISABLED = r"D:\Skills-disabled"
ROUTER = os.path.join(LIB, "skill-router", "router.py")
STATE = os.path.join(os.environ.get("AI_SHARED_SKILLS_STATE_DIR", r"D:\AI-Tool-State"), "mode-creator")
LEDGER = os.path.join(STATE, "ledger.json")
# 默认常驻技能，任何情况下都不清退
NEVER_RETIRE = {"skill-router", "headroom", "team-mode", "mode-creator"}

TRIAL_DAYS = 14      # 试用期内没用满 2 次 → 建议清退
STALE_DAYS = 60      # 留用技能这么久没用 → 建议复审
KEEP_USES = 2        # 在不同任务里成功用过这么多次 → 建议留用

TEAM_NOTE = ("多代理部分复用 team-mode：任务板用 `team-mode\\scripts\\board.py`，"
             "任务卡与派发提示词见 `team-mode\\references\\task_card.md`，"
             "审核清单见 `team-mode\\references\\review.md`。这里只写本模式和 team-mode 不同的地方。")


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def load():
    if not os.path.isfile(LEDGER):
        return {"skills": {}}
    with open(LEDGER, encoding="utf-8") as f:
        return json.load(f)


def save(led):
    os.makedirs(STATE, exist_ok=True)
    tmp = LEDGER + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(led, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, LEDGER)


def sync():
    r = subprocess.run([sys.executable, ROUTER, "sync"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print((r.stdout or "").strip() or (r.stderr or "").strip())


def get(led, name):
    s = led["skills"].get(name)
    if not s:
        sys.exit(f"台账里没有 {name}；只能管理用 skill_life.py new 建的技能")
    return s


def days_since(iso):
    if not iso:
        return None
    return (datetime.datetime.now() - datetime.datetime.fromisoformat(iso)).days


def cmd_new(a):
    slug = a.slug.strip().lower()
    if a.kind == "mode" and not slug.endswith("-mode"):
        slug += "-mode"
    if not re.fullmatch(r"[a-z][a-z0-9-]*[a-z0-9]", slug):
        sys.exit(f"slug 不合法：{a.slug}（只能小写字母、数字、连字符，字母开头）")
    triggers = [t.strip() for t in re.split(r"[,，]", a.triggers) if t.strip()]
    if not triggers:
        sys.exit("至少给一个触发词")
    target_dir = os.path.join(LIB, slug)
    if os.path.exists(target_dir):
        sys.exit(f"已存在，不覆盖：{target_dir}")
    if os.path.isdir(DISABLED) and any(n == slug or n.startswith(slug + "-20") for n in os.listdir(DISABLED)):
        print(f"提醒：停用区里有同名的旧技能，先看看能不能恢复它：{DISABLED}")

    tpl = os.path.join(SKILL_DIR, "assets", "mode_template.md" if a.kind == "mode" else "skill_template.md")
    with open(tpl, encoding="utf-8") as f:
        text = f.read()
    values = {
        "{slug}": slug,
        "{title}": a.title.strip(),
        "{brief}": a.brief.strip().rstrip("。."),
        "{triggers}": ", ".join(triggers),
        "{trigger_text}": " / ".join(triggers[:4]),
        "{team_note}": TEAM_NOTE if a.team else "",
        "{date}": datetime.date.today().isoformat(),
        "{owner}": "Agent 自建" if a.owner == "agent" else "用户要求",
    }
    for k, v in values.items():
        text = text.replace(k, v)

    os.makedirs(target_dir)
    with open(os.path.join(target_dir, "SKILL.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

    led = load()
    led["skills"][slug] = {
        "kind": a.kind, "owner": a.owner, "title": a.title.strip(), "why": a.why,
        "status": "试用", "created": now(), "dir": target_dir,
        "uses": [], "log": [[now(), "新建", a.why]],
    }
    save(led)
    print(f"已生成：{os.path.join(target_dir, 'SKILL.md')}（状态：试用）")
    sync()
    print("下一步：填完 TODO → router.py match 验证能命中 → 用上一次后跑 use")


def cmd_use(a):
    led = load()
    s = get(led, a.name)
    s["uses"].append({"at": now(), "task": a.task, "ok": not a.bad})
    s["log"].append([now(), "使用", f"{'失败' if a.bad else '有效'}：{a.task}"])
    save(led)
    ok = sum(1 for u in s["uses"] if u["ok"])
    print(f"{a.name}：已记录，有效使用 {ok} 次 / 共 {len(s['uses'])} 次")


def cmd_keep(a):
    led = load()
    s = get(led, a.name)
    s["status"] = "留用"
    s["log"].append([now(), "留用", a.note])
    save(led)
    print(f"{a.name} → 留用")


def cmd_retire(a):
    if a.name in NEVER_RETIRE:
        sys.exit(f"拒绝：{a.name} 是默认常驻技能")
    led = load()
    s = get(led, a.name)
    if s["status"] == "已清退":
        sys.exit(f"{a.name} 已经清退过了：{s.get('moved_to')}")
    if s["owner"] == "user" and not a.user_confirmed:
        sys.exit(f"拒绝：{a.name} 是用户要求建的，先问用户，同意后加 --user-confirmed")

    # 默认窗口里的联接只拆联接本身（os.rmdir 不跟随联接），绝不用 shell 删
    pin = os.path.join(ACTIVE, os.path.basename(s["dir"]))
    if os.path.lexists(pin):
        if getattr(os.lstat(pin), "st_reparse_tag", 0):
            os.rmdir(pin)
            print(f"已撤默认窗口联接：{pin}")
        else:
            sys.exit(f"拒绝：{pin} 不是联接，不敢动，请人工查看")

    moved_to = None
    if os.path.isdir(s["dir"]):
        os.makedirs(DISABLED, exist_ok=True)
        moved_to = os.path.join(DISABLED, f"{os.path.basename(s['dir'])}-{datetime.datetime.now():%Y%m%d-%H%M%S}")
        shutil.move(s["dir"], moved_to)
        print(f"已移到停用区：{moved_to}")
    else:
        print(f"提醒：技能目录已不存在：{s['dir']}")

    s["status"] = "已清退"
    s["moved_to"] = moved_to
    s["log"].append([now(), "清退", a.reason])
    save(led)
    sync()
    print(f"{a.name} → 已清退（要恢复就把停用区的目录移回 {LIB} 并改名，再 router.py sync）")


def advice(s):
    ok = sum(1 for u in s["uses"] if u["ok"])
    bad = len(s["uses"]) - ok
    last = s["uses"][-1]["at"] if s["uses"] else s["created"]
    idle = days_since(last)
    tasks = {u["task"] for u in s["uses"] if u["ok"]}
    if s["status"] == "已清退":
        return ""
    if bad >= 2 and bad >= ok:
        return "建议清退：失败多于有效"
    if s["status"] == "试用":
        if len(tasks) >= KEEP_USES:
            return "建议留用：已在多个任务里有效"
        if days_since(s["created"]) >= TRIAL_DAYS:
            return f"建议清退：试用 {TRIAL_DAYS} 天仍没在 {KEEP_USES} 个任务里用上"
    if s["status"] == "留用" and idle is not None and idle >= STALE_DAYS:
        return f"建议复审：{idle} 天没用"
    return ""


def cmd_list(a):
    led = load()
    if not led["skills"]:
        print(f"台账为空：{LEDGER}")
        return
    print(f"台账：{LEDGER}\n")
    print("| 名称 | 类型 | 归属 | 状态 | 有效/总使用 | 建于 | 最近使用 | 建议 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for name, s in sorted(led["skills"].items()):
        ok = sum(1 for u in s["uses"] if u["ok"])
        last = s["uses"][-1]["at"][:10] if s["uses"] else "-"
        print(f"| {name} | {s['kind']} | {s['owner']} | {s['status']} | {ok}/{len(s['uses'])} | "
              f"{s['created'][:10]} | {last} | {advice(s) or '-'} |")


def main():
    p = argparse.ArgumentParser(description="创造模式：新建与管理模式 / 技能")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new")
    s.add_argument("slug")
    s.add_argument("--kind", choices=["mode", "skill"], required=True)
    s.add_argument("--title", required=True)
    s.add_argument("--brief", required=True)
    s.add_argument("--triggers", required=True)
    s.add_argument("--team", action="store_true", help="多代理模式，复用 team-mode")
    s.add_argument("--owner", choices=["agent", "user"], default="agent")
    s.add_argument("--why", required=True, help="为什么造：哪个任务里遇到了什么重复需求")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("use")
    s.add_argument("name")
    s.add_argument("--task", required=True)
    g = s.add_mutually_exclusive_group()
    g.add_argument("--ok", action="store_true", help="有效（默认）")
    g.add_argument("--bad", action="store_true", help="用了但没帮上忙或有错")
    s.set_defaults(fn=cmd_use)

    s = sub.add_parser("keep")
    s.add_argument("name")
    s.add_argument("--note", required=True)
    s.set_defaults(fn=cmd_keep)

    s = sub.add_parser("retire")
    s.add_argument("name")
    s.add_argument("--reason", required=True)
    s.add_argument("--user-confirmed", action="store_true")
    s.set_defaults(fn=cmd_retire)

    s = sub.add_parser("list")
    s.set_defaults(fn=cmd_list)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
