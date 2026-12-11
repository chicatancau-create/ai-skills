#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""目标模式控制器（goal-mode）

职责：
  1. start    —— 写目标状态，并把 Stop 钩子装进用户级 settings.json
  2. decision —— 记录一次「按最优解处理问题」的决策
  3. complete —— 标记完成，生成总结报告（含全部最优解决策）
  4. status   —— 查看当前目标状态
  5. clear    —— 关闭目标模式，移除 Stop 钩子
  6. hook     —— 被 Stop 钩子调用：判断目标是否完成，未完成则 block 推回模型

状态文件：D:\\AI-Tool-State\\goal-mode\\state.json
报告目录：D:\\AI-Tool-State\\goal-mode\\reports\\
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

STATE_DIR = Path(r"D:\AI-Tool-State\goal-mode")
STATE_FILE = STATE_DIR / "state.json"
REPORT_DIR = STATE_DIR / "reports"
HOOK_LOG = STATE_DIR / "hook.log"

PYTHON = r"C:\Users\Admin\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
HOOK_SCRIPT = Path(__file__).resolve()
HOOK_MARKER = "goal-mode-hook"  # 用于识别我们装的钩子，便于清理


# ---------------------------------------------------------------- 基础工具

def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _config_dir() -> Path:
    """定位客户端实际读取的配置目录。"""
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    if env and Path(env).is_dir():
        return Path(env)
    # 本机默认值
    fallback = Path(r"E:\cc-haha")
    if fallback.is_dir():
        return fallback
    return Path.home() / ".claude"


def _settings_path() -> Path:
    """用户级设置文件。钩子只有写进这里才会被加载。

    注意：客户端读取的是 <CLAUDE_CONFIG_DIR>/settings.json（或 cowork_settings.json），
    不是 settings.local.json——后者是「项目级」路径，位于 <cwd>/.claude/ 下。
    """
    cfg = _config_dir()
    cowork = cfg / "cowork_settings.json"
    if cowork.exists():
        return cowork
    return cfg / "settings.json"


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def _load_state() -> dict:
    return _load_json(STATE_FILE, {})


def _save_state(state: dict) -> None:
    _save_json(STATE_FILE, state)


def _log(msg: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with HOOK_LOG.open("a", encoding="utf-8") as f:
        f.write(f"[{_now_iso()}] {msg}\n")


# ---------------------------------------------------------------- Stop 钩子

def _hook_command() -> str:
    return (
        f'"{PYTHON}" "{HOOK_SCRIPT}" hook'
        f' # {HOOK_MARKER}'
    )


def _is_our_hook(entry: dict) -> bool:
    for h in entry.get("hooks", []) or []:
        cmd = str(h.get("command", ""))
        if HOOK_MARKER in cmd:
            return True
    return False


def install_hook() -> Path:
    """把 Stop 钩子装进用户级 settings.json（幂等）。"""
    path = _settings_path()
    data = _load_json(path, {})
    if not isinstance(data, dict):
        data = {}
    hooks = data.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        hooks = {}
        data["hooks"] = hooks
    stop = hooks.setdefault("Stop", [])
    if not isinstance(stop, list):
        stop = []
        hooks["Stop"] = stop

    # 先清掉旧的（可能路径变了）
    stop[:] = [e for e in stop if not (isinstance(e, dict) and _is_our_hook(e))]
    stop.append(
        {
            "hooks": [
                {
                    "type": "command",
                    "command": _hook_command(),
                    "timeout": 30,
                    "shell": "powershell",
                }
            ]
        }
    )
    _save_json(path, data)
    _log(f"hook installed -> {path}")
    return path


def remove_hook() -> Path:
    path = _settings_path()
    data = _load_json(path, {})
    if not isinstance(data, dict):
        return path
    hooks = data.get("hooks")
    if isinstance(hooks, dict):
        stop = hooks.get("Stop")
        if isinstance(stop, list):
            hooks["Stop"] = [e for e in stop if not (isinstance(e, dict) and _is_our_hook(e))]
            if not hooks["Stop"]:
                hooks.pop("Stop", None)
        if not hooks:
            data.pop("hooks", None)
    _save_json(path, data)
    _log(f"hook removed -> {path}")
    return path


# ---------------------------------------------------------------- 钩子主逻辑

def cmd_hook() -> int:
    """被 Stop 钩子调用。stdin 传入 hook 输入 JSON，stdout 输出决策 JSON。

    返回 0 并打印 {"decision":"block","reason":...} 表示：目标没完成，继续干。
    什么都不打印（或打印 {}）表示放行。
    """
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    payload = {}
    if raw.strip():
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {}

    session_id = payload.get("session_id") or payload.get("threadId") or ""

    state = _load_state()
    if not state or state.get("status") != "running":
        return 0  # 没有进行中的目标，放行

    # 按会话绑定：只拦启动目标模式的那个会话
    bound = state.get("session_id")
    if bound and session_id and bound != session_id:
        _log(f"session 不匹配（bound={bound[:8]} got={session_id[:8]}），放行")
        return 0

    # 完成信号：只要 agent 调用过 complete，状态就不是 running，已在上方放行。
    # 注意：不要因 stop_hook_active=true 就放行——那会让循环只重试一次就失效。
    # 死循环由下面的 max_rounds / max_hours 兜底。

    now = time.time()
    started = state.get("started_at_ts", now)
    rounds = int(state.get("rounds", 0)) + 1
    max_hours = float(state.get("max_hours", 12))
    max_rounds = int(state.get("max_rounds", 120))

    state["rounds"] = rounds
    state["last_hook_at"] = _now_iso()
    _save_state(state)

    # 上限兜底
    if rounds > max_rounds:
        state["status"] = "blocked"
        state["blocked_reason"] = f"达到轮数上限 {max_rounds}"
        _save_state(state)
        _log(f"rounds 超限 {rounds}>{max_rounds}，放行")
        print(json.dumps({
            "systemMessage": f"目标模式：已达轮数上限 {max_rounds}，停止继续执行。请按「部分完成」生成总结报告。",
        }, ensure_ascii=False))
        return 0
    if (now - started) > max_hours * 3600:
        state["status"] = "blocked"
        state["blocked_reason"] = f"达到时长上限 {max_hours} 小时"
        _save_state(state)
        _log(f"时长超限 {max_hours}h，放行")
        print(json.dumps({
            "systemMessage": f"目标模式：已达时长上限 {max_hours} 小时，停止继续执行。请按「部分完成」生成总结报告。",
        }, ensure_ascii=False))
        return 0

    objective = state.get("objective", "")
    decisions = state.get("decisions", [])
    dec_hint = ""
    if decisions:
        dec_hint = "\n\n你目前已记录的决策（继续遵守，不要重复纠结）：\n" + "\n".join(
            f"- 问题：{d.get('issue','')} → 处理：{d.get('solution','')}" for d in decisions[-8:]
        )

    reason = (
        "【目标模式】目标尚未完成，禁止结束回合，继续执行。\n\n"
        f"目标：{objective}\n"
        f"当前第 {rounds} 轮（上限 {max_rounds} 轮 / {max_hours:g} 小时）。\n"
        "要求：\n"
        "1. 遇到任何问题（缺信息/报错/歧义/方案选择）按最优解自行处理，不要问用户；\n"
        "2. 每次处理完用 goal_ctl.py decision 记录问题与方案；\n"
        "3. 全部完成后执行 goal_ctl.py complete 生成总结报告，才能结束。\n"
        "如果确实无法推进，记录受阻原因后跳过该项，继续做其余部分。"
        f"{dec_hint}"
    )
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- 子命令

def cmd_start(args) -> int:
    objective = args.objective.strip()
    if not objective:
        print("错误：目标不能为空", file=sys.stderr)
        return 2

    # 已有进行中的目标，先提示
    old = _load_state()
    if old.get("status") == "running":
        print(f"提示：已存在进行中的目标「{old.get('objective','')}」，将被覆盖。")

    settings_path = install_hook()
    now = datetime.now().astimezone()
    # 会话绑定：优先命令行参数，其次环境变量（技能说明书里会提示 agent 传入）
    session_id = (
        args.session_id
        or os.environ.get("CLAUDE_SESSION_ID", "")
        or os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    )
    state = {
        "objective": objective,
        "status": "running",
        "auto_skip": bool(args.auto_skip),
        "session_id": session_id,
        "started_at": now.isoformat(timespec="seconds"),
        "started_at_ts": now.timestamp(),
        "max_hours": args.max_hours,
        "max_rounds": args.max_rounds,
        "rounds": 0,
        "decisions": [],
    }
    _save_state(state)
    _log(f"start: {objective}")
    print(json.dumps({
        "ok": True,
        "objective": objective,
        "auto_skip": state["auto_skip"],
        "max_hours": state["max_hours"],
        "max_rounds": state["max_rounds"],
        "settings": str(settings_path),
        "state": str(STATE_FILE),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_decision(args) -> int:
    state = _load_state()
    if not state:
        print("错误：还没有启动目标模式，先执行 start", file=sys.stderr)
        return 2
    state.setdefault("decisions", []).append({
        "issue": args.issue,
        "solution": args.solution,
        "reason": args.reason,
        "at": _now_iso(),
    })
    _save_state(state)
    print(f"已记录决策 #{len(state['decisions'])}")
    return 0


def cmd_status(args) -> int:
    state = _load_state()
    if not state:
        print("当前没有目标。")
        return 0
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


def _write_report(state: dict, summary: str, partial: bool) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = REPORT_DIR / f"目标总结_{ts}.md"

    decisions = state.get("decisions", [])
    lines = []
    lines.append("# 目标模式 · 总结报告\n")
    lines.append(f"- 生成时间：{_now_iso()}")
    lines.append(f"- 目标：{state.get('objective','')}")
    lines.append(f"- 状态：{'部分完成（达到上限）' if partial else '已完成'}")
    lines.append(f"- 启动时间：{state.get('started_at','')}")
    lines.append(f"- 执行轮数：{state.get('rounds',0)}")
    lines.append(f"- 最优解自动化：{'开启' if state.get('auto_skip') else '关闭'}")
    lines.append("")
    lines.append("## 最终结果\n")
    lines.append(summary or "（未填写）")
    lines.append("")
    lines.append(f"## 所采用的最优解（共 {len(decisions)} 条）\n")
    if decisions:
        for i, d in enumerate(decisions, 1):
            lines.append(f"### {i}. {d.get('issue','')}\n")
            lines.append(f"- **处理方式**：{d.get('solution','')}")
            lines.append(f"- **为什么是最优解**：{d.get('reason','')}")
            lines.append(f"- 时间：{d.get('at','')}\n")
    else:
        lines.append("本次执行未记录额外决策（未遇到需要自行判断的问题）。\n")
    lines.append("## 需用户确认的事项\n")
    needs = [d for d in decisions if "需用户确认" in str(d.get("solution","")) or "需用户确认" in str(d.get("reason",""))]
    if needs:
        for d in needs:
            lines.append(f"- {d.get('issue','')}：{d.get('solution','')}")
    else:
        lines.append("- 无")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def cmd_complete(args) -> int:
    state = _load_state()
    if not state:
        print("错误：没有目标状态，无法完成", file=sys.stderr)
        return 2
    partial = bool(args.partial) or state.get("status") == "blocked"
    report = _write_report(state, args.summary, partial)
    state["status"] = "done" if not partial else "blocked_done"
    state["completed_at"] = _now_iso()
    state["report"] = str(report)
    _save_state(state)
    remove_hook()
    _log(f"complete -> {report}")
    print(json.dumps({
        "ok": True,
        "partial": partial,
        "report": str(report),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_clear(args) -> int:
    state = _load_state()
    if state:
        state["status"] = "cleared"
        state["cleared_at"] = _now_iso()
        _save_state(state)
    path = remove_hook()
    _log("clear")
    print(json.dumps({"ok": True, "settings": str(path)}, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="目标模式控制器")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("start", help="启动目标模式")
    p_start.add_argument("--objective", required=True, help="目标原文")
    p_start.add_argument("--auto-skip", action="store_true", help="按最优解自动跳过问题")
    p_start.add_argument("--max-hours", type=float, default=12.0)
    p_start.add_argument("--max-rounds", type=int, default=120)
    p_start.add_argument("--session-id", default="", help="绑定到指定会话")
    p_start.set_defaults(func=cmd_start)

    p_dec = sub.add_parser("decision", help="记录一次最优解决策")
    p_dec.add_argument("--issue", required=True)
    p_dec.add_argument("--solution", required=True)
    p_dec.add_argument("--reason", default="")
    p_dec.set_defaults(func=cmd_decision)

    p_stat = sub.add_parser("status", help="查看状态")
    p_stat.set_defaults(func=cmd_status)

    p_done = sub.add_parser("complete", help="标记完成并生成报告")
    p_done.add_argument("--summary", default="")
    p_done.add_argument("--partial", action="store_true", help="按部分完成处理")
    p_done.set_defaults(func=cmd_complete)

    p_clear = sub.add_parser("clear", help="关闭目标模式")
    p_clear.set_defaults(func=cmd_clear)

    p_hook = sub.add_parser("hook", help="Stop 钩子入口（内部使用）")
    p_hook.set_defaults(func=lambda a: cmd_hook())

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
