#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""team-mode 任务板：记录任务卡、查写冲突与依赖环、给出并行批次、渲染看板。

纯标准库。用法：
  board.py init    <板.json> --goal "目标" [--accept "总验收"]
  board.py add     <板.json> --id T1 --title "标题" [--owner m1] [--writes a,b] [--reads c] [--deps T0] [--accept "验收"]
  board.py set     <板.json> <卡号> --status 状态 [--note 说明] [--evidence 路径]
  board.py check   <板.json>            有问题退出码 1
  board.py batches <板.json>
  board.py render  <板.json> [--out 看板.md]
状态：待派发 进行中 待审核 通过 打回 放弃（也接受 todo doing review pass reject drop）
"""
import argparse
import datetime
import json
import os
import sys

STATUSES = ["待派发", "进行中", "待审核", "通过", "打回", "放弃"]
ALIASES = {"todo": "待派发", "doing": "进行中", "review": "待审核",
           "pass": "通过", "reject": "打回", "drop": "放弃"}
MAX_REJECTS = 2

# Windows 控制台默认代码页不是 UTF-8，不改会把中文输出成乱码或直接抛错
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def load(path):
    if not os.path.isfile(path):
        sys.exit(f"任务板不存在：{path}（先 init）")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, board):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(board, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def split(s):
    return [x.strip() for x in (s or "").split(",") if x.strip()]


def norm_path(p):
    # Windows 路径不分大小写，统一斜杠后比较
    return p.replace("\\", "/").rstrip("/").lower()


def overlap(a, b):
    a, b = norm_path(a), norm_path(b)
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def find(board, cid):
    for c in board["cards"]:
        if c["id"] == cid:
            return c
    return None


def cmd_init(a):
    if os.path.exists(a.board):
        sys.exit(f"已存在，不覆盖：{a.board}")
    parent = os.path.dirname(os.path.abspath(a.board))
    os.makedirs(parent, exist_ok=True)
    save(a.board, {"goal": a.goal, "accept": a.accept or "", "created": now(), "cards": []})
    print(f"已建任务板：{a.board}")


def cmd_add(a):
    b = load(a.board)
    if find(b, a.id):
        sys.exit(f"卡号重复：{a.id}")
    b["cards"].append({
        "id": a.id, "title": a.title, "owner": a.owner or "",
        "writes": split(a.writes), "reads": split(a.reads), "deps": split(a.deps),
        "accept": a.accept or "", "status": "待派发", "rejects": 0,
        "evidence": [], "log": [[now(), "待派发", "建卡"]],
    })
    save(a.board, b)
    print(f"已加卡：{a.id} {a.title}")


def cmd_set(a):
    b = load(a.board)
    c = find(b, a.card)
    if not c:
        sys.exit(f"没有这张卡：{a.card}")
    st = ALIASES.get(a.status, a.status)
    if st not in STATUSES:
        sys.exit(f"未知状态：{a.status}；可选：{' '.join(STATUSES)}")
    if st == "通过" and not (c["evidence"] or a.evidence):
        sys.exit("标「通过」必须附证据：--evidence <路径>")
    if a.evidence:
        if not os.path.exists(a.evidence):
            print(f"提醒：证据路径不存在：{a.evidence}")
        c["evidence"].append(a.evidence)
    if st == "打回":
        c["rejects"] += 1
        if c["rejects"] > MAX_REJECTS:
            print(f"提醒：{c['id']} 已打回 {c['rejects']} 次，超过上限 {MAX_REJECTS}，"
                  "应标「放弃」并拆小重派或由主代理接手")
    c["status"] = st
    c["log"].append([now(), st, a.note or ""])
    save(a.board, b)
    print(f"{c['id']} → {st}")


def live_cards(b):
    return [c for c in b["cards"] if c["status"] != "放弃"]


def find_cycle(cards):
    """返回一个依赖环（卡号列表），无环返回 None。"""
    by_id = {c["id"]: c for c in cards}
    color = {cid: 0 for cid in by_id}  # 0 未访问 1 访问中 2 完成
    stack = []

    def dfs(cid):
        color[cid] = 1
        stack.append(cid)
        for d in by_id[cid]["deps"]:
            if d not in by_id:
                continue
            if color[d] == 1:
                return stack[stack.index(d):] + [d]
            if color[d] == 0:
                r = dfs(d)
                if r:
                    return r
        stack.pop()
        color[cid] = 2
        return None

    for cid in by_id:
        if color[cid] == 0:
            r = dfs(cid)
            if r:
                return r
    return None


def ancestors(cards):
    """每张卡的全部传递依赖。调用前须确认无环。"""
    by_id = {c["id"]: c for c in cards}
    memo = {}

    def anc(cid):
        if cid in memo:
            return memo[cid]
        out = set()
        for d in by_id[cid]["deps"]:
            if d in by_id:
                out.add(d)
                out |= anc(d)
        memo[cid] = out
        return out

    return {cid: anc(cid) for cid in by_id}


def layers(cards):
    """按依赖拓扑分层，同一层可并行。调用前须确认无环。"""
    by_id = {c["id"]: c for c in cards}
    done, out = set(), []
    while len(done) < len(by_id):
        layer = [cid for cid, c in by_id.items() if cid not in done
                 and all(d in done or d not in by_id for d in c["deps"])]
        out.append(layer)
        done.update(layer)
    return out


def cmd_check(a):
    b = load(a.board)
    cards = live_cards(b)
    ids = {c["id"] for c in b["cards"]}
    errors, notes = [], []

    for c in cards:
        for d in c["deps"]:
            if d not in ids:
                errors.append(f"未知依赖：{c['id']} 依赖不存在的 {d}")
            elif find(b, d)["status"] == "放弃":
                notes.append(f"{c['id']} 依赖已放弃的 {d}，需改依赖到替代卡")
        if not c["accept"]:
            notes.append(f"{c['id']} 没写验收标准")
        if c["status"] == "通过" and not c["evidence"]:
            errors.append(f"{c['id']} 标了通过但没有证据")

    cyc = find_cycle(cards)
    if cyc:
        errors.append("依赖环：" + " → ".join(cyc))
    else:
        anc = ancestors(cards)
        for i, x in enumerate(cards):
            for y in cards[i + 1:]:
                if x["id"] in anc[y["id"]] or y["id"] in anc[x["id"]]:
                    continue  # 有先后关系，不会同时跑
                for wx in x["writes"]:
                    for wy in y["writes"]:
                        if overlap(wx, wy):
                            errors.append(f"写冲突：{x['id']} 与 {y['id']} 可能并行，"
                                          f"分别写 {wx} / {wy}；合并成一张卡或加依赖")
                for p, q in ((x, y), (y, x)):
                    for w in p["writes"]:
                        for rd in q["reads"]:
                            if overlap(w, rd):
                                notes.append(f"读写竞争：{q['id']} 读 {rd}，"
                                             f"并行的 {p['id']} 会改 {w}；确认是否要加依赖")

    for e in errors:
        print("错误：" + e)
    for n in notes:
        print("提醒：" + n)
    if errors:
        sys.exit(1)
    print(f"检查通过：{len(cards)} 张有效卡，无写冲突、无依赖环")


def cmd_batches(a):
    b = load(a.board)
    cards = live_cards(b)
    cyc = find_cycle(cards)
    if cyc:
        sys.exit("有依赖环，先修：" + " → ".join(cyc))
    by_id = {c["id"]: c for c in cards}
    for n, layer in enumerate(layers(cards), 1):
        items = "  ".join(f"{cid}[{by_id[cid]['status']}]" for cid in layer)
        print(f"批次 {n}（可并行）：{items}")


def cmd_render(a):
    b = load(a.board)
    cards = b["cards"]
    live = live_cards(b)
    passed = sum(1 for c in cards if c["status"] == "通过")
    dropped = len(cards) - len(live)
    lines = ["# 团队任务板", "",
             f"- 目标：{b['goal']}",
             f"- 总验收：{b['accept'] or '（未写）'}",
             f"- 进度：通过 {passed} / 有效 {len(live)}（放弃 {dropped}）", ""]

    cyc = find_cycle(live)
    batch_of = {}
    if not cyc:
        for n, layer in enumerate(layers(live), 1):
            for cid in layer:
                batch_of[cid] = n

    lines += ["| 批次 | 卡号 | 标题 | 成员 | 状态 | 打回 | 依赖 | 证据 |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    order = sorted(cards, key=lambda c: (batch_of.get(c["id"], 999), c["id"]))
    for c in order:
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            batch_of.get(c["id"], "-"), c["id"], c["title"], c["owner"] or "-",
            c["status"], c["rejects"], ",".join(c["deps"]) or "-",
            "<br>".join(f"`{e}`" for e in c["evidence"]) or "-"))

    owners = {}
    for c in cards:
        owners.setdefault(c["owner"] or "（未分配）", []).append(f"{c['id']}({c['status']})")
    lines += ["", "## 按成员", ""]
    for o, items in owners.items():
        lines.append(f"- {o}：{' '.join(items)}")
    if cyc:
        lines += ["", "> 警告：存在依赖环 " + " → ".join(cyc)]

    text = "\n".join(lines) + "\n"
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"已写看板：{a.out}")
    else:
        print(text, end="")


def main():
    p = argparse.ArgumentParser(description="team-mode 任务板")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init")
    s.add_argument("board")
    s.add_argument("--goal", required=True)
    s.add_argument("--accept")
    s.set_defaults(fn=cmd_init)

    s = sub.add_parser("add")
    s.add_argument("board")
    s.add_argument("--id", required=True)
    s.add_argument("--title", required=True)
    s.add_argument("--owner")
    s.add_argument("--writes")
    s.add_argument("--reads")
    s.add_argument("--deps")
    s.add_argument("--accept")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("set")
    s.add_argument("board")
    s.add_argument("card")
    s.add_argument("--status", required=True)
    s.add_argument("--note")
    s.add_argument("--evidence")
    s.set_defaults(fn=cmd_set)

    for name, fn in (("check", cmd_check), ("batches", cmd_batches)):
        s = sub.add_parser(name)
        s.add_argument("board")
        s.set_defaults(fn=fn)

    s = sub.add_parser("render")
    s.add_argument("board")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_render)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
