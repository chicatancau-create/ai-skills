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

# agent 无法执行工作区外的脚本，所以用「回复里写标记」的方式和钩子通信
GOAL_DONE_MARKER = "[[GOAL_DONE]]"
GOAL_DECISION_MARKER = "[[GOAL_DECISION]]"


def _extract_marker_body(text: str, marker: str) -> str:
    """取标记所在行（或其后内容）作为正文。"""
    idx = text.find(marker)
    if idx < 0:
        return ""
    body = text[idx + len(marker):].strip()
    # 只取第一段（到空行为止），避免把整篇回复都塞进摘要
    for sep in ("\n\n", "\r\n\r\n"):
        if sep in body:
            body = body.split(sep, 1)[0]
            break
    return body.strip()


def _parse_kv(line: str) -> dict:
    """解析 issue=... | solution=... | reason=... 形式。"""
    out = {}
    for part in line.split("|"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip().lower()] = v.strip()
    return out


def _harvest_decisions(state: dict, text: str) -> int:
    """从最后一条回复里抓取所有 GOAL_DECISION 标记行，去重入库。"""
    if not text or GOAL_DECISION_MARKER not in text:
        return 0
    decisions = state.setdefault("decisions", [])
    seen = {(d.get("issue", ""), d.get("solution", "")) for d in decisions}
    added = 0
    for line in text.splitlines():
        if GOAL_DECISION_MARKER not in line:
            continue
        kv = _parse_kv(line.split(GOAL_DECISION_MARKER, 1)[1])
        issue = kv.get("issue", "")
        solution = kv.get("solution", "")
        if not issue or not solution:
            continue
        if (issue, solution) in seen:
            continue
        decisions.append({
            "issue": issue,
            "solution": solution,
            "reason": kv.get("reason", ""),
            "at": _now_iso(),
        })
        seen.add((issue, solution))
        added += 1
    if added:
        _save_state(state)
        _log(f"抓取到 {added} 条决策")
    return added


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
    """钩子命令。

    用 .cmd 包装器而不是直接调 python：PowerShell 解析带引号+中文的复合命令时
    会把 `#` 之后当注释、并可能按 GBK 误解码，导致钩子报错。
    .cmd 由 cmd.exe 执行，参数和编码都稳定。
    """
    wrapper = HOOK_SCRIPT.with_name("goal-hook.cmd")
    # 本机 git bash 不可用，钩子默认由 PowerShell 执行；
    # PowerShell 里直接写带引号的路径只会打印字符串，必须用调用运算符 &
    return f'& "{wrapper}"'


def _is_our_hook(entry: dict) -> bool:
    for h in entry.get("hooks", []) or []:
        cmd = str(h.get("command", ""))
        if HOOK_MARKER in cmd or "goal-hook.cmd" in cmd or "goal_ctl.py" in cmd:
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
    # 钩子输出必须按 UTF-8 写出，否则客户端按系统代码页解码会乱码。
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    payload = {}
    if raw.strip():
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {}

    session_id = payload.get("session_id") or payload.get("threadId") or ""
    last_msg = payload.get("last_assistant_message") or ""

    state = _load_state()
    if not state or state.get("status") != "running":
        return 0  # 没有进行中的目标，放行

    # 按会话绑定：只拦启动目标模式的那个会话
    bound = state.get("session_id")
    if bound and session_id and bound != session_id:
        _log(f"session 不匹配（bound={bound[:8]} got={session_id[:8]}），放行")
        return 0

    # 完成信号：agent 无法执行 D 盘脚本（沙箱只允许工作区），
    # 所以改成让它在最后一条消息里输出标记，由钩子解析并自动收尾。
    if GOAL_DONE_MARKER in last_msg:
        summary = _extract_marker_body(last_msg, GOAL_DONE_MARKER)
        report = _write_report(state, summary, partial=False)
        state["status"] = "done"
        state["completed_at"] = _now_iso()
        state["report"] = str(report)
        state["summary"] = summary
        _save_state(state)
        _log(f"检测到完成标记，生成报告 -> {report}")
        print(json.dumps({
            "systemMessage": f"[GOAL MODE] Goal complete. Summary report written to: {report}",
        }, ensure_ascii=True))
        return 0

    # 决策标记：解析所有 [[GOAL_DECISION]] 行，自动入库（agent 无需执行命令）。
    _harvest_decisions(state, last_msg)

    # 不要因 stop_hook_active=true 就放行——那会让循环只重试一次就失效。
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
            "systemMessage": (
                f"[GOAL MODE] Reached the round limit ({max_rounds}). Stop looping now. "
                f'Run: "{PYTHON}" "{HOOK_SCRIPT}" complete --partial --summary "..." '
                "to write the partial summary report."
            ),
        }, ensure_ascii=True))
        return 0
    if (now - started) > max_hours * 3600:
        state["status"] = "blocked"
        state["blocked_reason"] = f"达到时长上限 {max_hours} 小时"
        _save_state(state)
        _log(f"时长超限 {max_hours}h，放行")
        print(json.dumps({
            "systemMessage": (
                f"[GOAL MODE] Reached the time limit ({max_hours:g}h). Stop looping now. "
                f'Run: "{PYTHON}" "{HOOK_SCRIPT}" complete --partial --summary "..." '
                "to write the partial summary report."
            ),
        }, ensure_ascii=True))
        return 0

    objective = state.get("objective", "")
    decisions = state.get("decisions", [])
    dec_hint = ""
    if decisions:
        dec_hint = "\nRecorded decisions (keep honoring these):\n" + "\n".join(
            f"- issue: {d.get('issue','')} -> handling: {d.get('solution','')}" for d in decisions[-8:]
        )

    reason = (
        "[GOAL MODE] The goal is NOT complete. Do NOT end the turn. Keep working.\n\n"
        f"Objective: {objective}\n"
        f"Round {rounds} (limit {max_rounds} rounds / {max_hours:g} hours).\n\n"
        "Rules:\n"
        "1. For ANY problem (missing info, error, ambiguity, multiple options), decide by the "
        "best available solution yourself. Do NOT ask the user.\n"
        "2. When you make such a decision, write ONE line in your reply (plain text, no tools):\n"
        f"   {GOAL_DECISION_MARKER} issue=... | solution=... | reason=...\n"
        "   (The hook reads this automatically. Do NOT try to run any goal_ctl.py command -\n"
        "   the sandbox may block paths outside the workspace.)\n"
        "3. Only when the objective is FULLY done, write ONE line in your reply:\n"
        f"   {GOAL_DONE_MARKER} <one-paragraph summary of the final result>\n"
        "   (The hook detects this, writes the summary report, and lets the turn end.)\n"
        "If a step is truly impossible, write a GOAL_DECISION line noting the blocker, skip it, "
        "and continue with the rest. Do not stop to ask.\n"
        f"{dec_hint}"
    )
    # 关键：用 ensure_ascii=True。钩子输出会被按系统代码页解码，
    # 直接输出中文会变成乱码，模型读不懂。
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=True))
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
