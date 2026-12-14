# -*- coding: utf-8 -*-
"""本机技能库/守护进程的总守护（原 wire_guard，2026-12-13 重构）。

WHY THIS EXISTS
---------------
由一个常驻进程（pythonw wire_guard.py --watch，登录自启）每 INTERVAL 秒跑一轮
tick，统一负责三件事：

  1. 技能库镜像保护：调用 skill_shield，修复窗口 junction 被误删导致的库损坏
     （2026-11-15 曾因删联接目录连累 D:\\Skills 真源，12 个文件全没）。
  2. 技能库 git 自动备份：调用 git_backup，10 分钟去抖、只在真有改动时提交推送。
  3. proxy-guard 心跳看门狗：proxy_guard 心跳文件超 180 秒未更新就经启动 vbs 重拉。

历史说明
--------
本脚本早期还兼做「headroom 链路守卫」——监控 cc-switch 是否把
~/.claude/settings.json、~/.codex/config.toml 的 BASE_URL 改回
127.0.0.1:15721，从而静默绕过 headroom。2026-12-13 起客户端改用
cc-haha + magpie，provider 静态指向 headroom 8787，cc-switch 的 15721 已废弃，
该守卫长期空转，已删除（备份见 03_备份/wire-guard-refactor-20261213）。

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


# ---- proxy-guard 看门狗 ----
# 守卫每 60 秒写一次 state.json 心跳；心跳文件超过 180 秒没更新就经启动 vbs 重拉。
# 守卫自带单实例互斥，活着时多拉一次会立即退出，不会双跑。
# 已知边界：进程活着但卡死时互斥仍被占用，重拉无效（守卫主循环全异常捕获，极难卡死）。
PROXY_GUARD_STATE = r"D:\AI-Tool-State\proxy-guard\state.json"
PROXY_GUARD_VBS = os.path.join(
    os.environ.get("APPDATA", r"C:\Users\Admin\AppData\Roaming"),
    r"Microsoft\Windows\Start Menu\Programs\Startup\proxy-guard-autostart.vbs")
_pg_last_launch = 0.0


def proxy_guard_watchdog():
    global _pg_last_launch
    now = time.time()
    try:
        age = now - os.path.getmtime(PROXY_GUARD_STATE)
    except OSError:
        age = 1e9  # 心跳文件还不存在（刚开机）也视为需要拉起
    if age <= 180 or now - _pg_last_launch < 300:
        return None
    _pg_last_launch = now
    try:
        subprocess.Popen(["wscript.exe", PROXY_GUARD_VBS],
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        log("proxy-guard watchdog: heartbeat stale %.0fs -> relaunched via vbs" % min(age, 99999))
        return "proxy-guard: heartbeat stale -> relaunched"
    except Exception as e:
        log("proxy-guard watchdog: relaunch failed: %s" % e)
        return "proxy-guard: relaunch failed %s" % e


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
        # proxy-guard 看门狗：心跳停跳就重拉（零新增常驻进程，复用本 watch 循环）。
        try:
            r = proxy_guard_watchdog()
            if r:
                out.append(r)
        except Exception as e:
            out.append("proxy-guard: error %s: %s" % (type(e).__name__, e))
    else:
        # 只读报告：不改任何东西，供 ops.py cmd_guard 与人工查看。
        out.append("职责 = skill_shield 镜像保护 / git_backup 备份 / proxy_guard 看门狗")
        try:
            age = time.time() - os.path.getmtime(PROXY_GUARD_STATE)
            out.append("proxy-guard: heartbeat age %.0fs %s" % (age, "OK" if age <= 180 else "STALE"))
        except OSError:
            out.append("proxy-guard: heartbeat file missing")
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
