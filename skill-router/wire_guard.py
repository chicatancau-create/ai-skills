# -*- coding: utf-8 -*-
"""本机技能库/守护进程的总守护（原 wire_guard，2026-12-13 重构；2026-12-22 去掉 proxy-guard 看门狗）。

WHY THIS EXISTS
---------------
由一个常驻进程（pythonw wire_guard.py --watch，登录自启）每 INTERVAL 秒跑一轮
tick，统一负责两件事：

  1. 技能库镜像保护：调用 skill_shield，修复窗口 junction 被误删导致的库损坏
     （2026-11-15 曾因删联接目录连累 D:\\Skills 真源，12 个文件全没）。
  2. 技能库 git 自动备份：调用 git_backup，10 分钟去抖、只在真有改动时提交推送。

历史说明
--------
本脚本早期还兼做「headroom 链路守卫」——监控 cc-switch 是否把
~/.claude/settings.json、~/.codex/config.toml 的 BASE_URL 改回
127.0.0.1:15721，从而静默绕过 headroom。2026-12-13 起客户端改用
cc-haha + magpie，provider 静态指向 headroom 8787，cc-switch 的 15721 已废弃，
该守卫长期空转，已删除（备份见 03_备份/wire-guard-refactor-20261213）。

2026-12-22：删除「proxy-guard 心跳看门狗」。proxy-guard 已改为 WMI 事件触发
（__InstanceCreationEvent/__InstanceDeletionEvent 监听 FlClash.exe 启停，
一次性处理，不再常驻、不再写心跳）。旧看门狗按「心跳超 180 秒」会把常驻
proxy_guard.py 反复拉回来，与新机制冲突，故移除。

USAGE
    python wire_guard.py --status     report only（只报告，不改任何东西）
    python wire_guard.py --once       run one fixing tick
    python wire_guard.py --watch      loop forever（登录自启用）
"""
import os
import subprocess
import sys
import time

STATE = os.path.join(os.environ.get("AI_SHARED_SKILLS_STATE_DIR", r"D:\AI-Tool-State"),
                     "wire-guard")
LOG = os.path.join(STATE, "guard.log")

INTERVAL = 20          # seconds between watch ticks


def log(msg):
    line = "%s %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    try:
        os.makedirs(STATE, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass
    if "--watch" not in sys.argv:
        print(line)


# proxy-guard 看门狗已于 2026-12-22 删除（proxy-guard 改 WMI 事件触发，不再常驻/写心跳）。
# 保留 state 路径仅供 --status 报告参考。
PROXY_GUARD_STATE = r"D:\AI-Tool-State\proxy-guard\state.json"


def tick(apply_):
    out = []
    if apply_:
        # 技能库窗口 junction 镜像保护：删窗口会连累库本体，从 D:\Skills-mirror 还原。
        try:
            import skill_shield
            for a in skill_shield.tick(verbose=False):
                log("shield: " + a)
                out.append("shield: " + a)
        except Exception as e:
            out.append("shield: error %s: %s" % (type(e).__name__, e))
        # 技能库 git 备份：内部 10 分钟去抖、只在真有改动时推送，多数 tick 是空操作。
        try:
            import git_backup
            for p, n in git_backup.REPOS:
                if git_backup.sync(p, n):
                    out.append("backup: %s pushed" % n)
        except Exception as e:
            out.append("backup: error %s: %s" % (type(e).__name__, e))
        # proxy-guard 看门狗已删除（2026-12-22）：proxy-guard 改 WMI 事件触发，不再常驻。
    else:
        # 只读报告：不改任何东西，供 ops.py cmd_guard 与人工查看。
        out.append("职责 = skill_shield 镜像保护 / git_backup 备份")
        out.append("proxy-guard: 已改 WMI 事件触发（本脚本不再负责其看门狗）")
    return out


def main():
    args = sys.argv[1:]
    if "--watch" in args:
        log("watch started (interval %ds, pid %d)" % (INTERVAL, os.getpid()))
        prev = None
        while True:
            try:
                res = tick(True)
                key = tuple(res)
                if key != prev:
                    for r in res:
                        log(r)
                    prev = key
            except Exception as e:
                log("tick error: %s: %s" % (type(e).__name__, e))
            time.sleep(INTERVAL)
    apply_ = "--once" in args or "--apply" in args
    for r in tick(apply_):
        print(r)
    if not apply_:
        print("(report only; use --once to fix, --watch to keep it fixed)")


if __name__ == "__main__":
    main()
