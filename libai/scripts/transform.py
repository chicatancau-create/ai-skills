#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AI 味文本改写 CLI（本地规则，不联网）。

支持整篇改写与分块续跑：超长文本用 `--chunk-chars` 按段切块，中断后 `--resume` 从断点继续。
"""
import argparse
import io
import json
import os
import re
import sys
import time
from pathlib import Path

_project_root = str(Path(__file__).resolve().parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from cli_utils import add_common_args, build_parser, read_input, validate_text
from rewrite import AIRewriter
from utils import write_file


def split_chunks(text, size):
    """按句末/换行边界切块，保证每块不超过 size；单句超长时硬切。"""
    if size <= 0:
        return [text]
    chunks = []
    buf = ""
    for unit in re.split(r"(?<=[。！？；\n])", text):
        if not unit:
            continue
        while len(unit) > size:
            room = size - len(buf)
            if room > 0:
                buf += unit[:room]
                unit = unit[room:]
                chunks.append(buf)
                buf = ""
            else:
                chunks.append(unit[:size])
                unit = unit[size:]
        if len(buf) + len(unit) > size:
            chunks.append(buf)
            buf = unit
        else:
            buf += unit
    if buf:
        chunks.append(buf)
    return [c for c in chunks if c]


def state_path_of(args):
    if args.state:
        return args.state
    base = args.output or ".libai-resume"
    return base + ".resume.json"


def load_state(path):
    if not os.path.isfile(path):
        return None
    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_state(path, data):
    tmp = path + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(data, ensure_ascii=False))
    os.replace(tmp, path)


def rewrite_in_chunks(args, text):
    """分块改写；每块完成即落状态，中断后可用 --resume 续跑。"""
    chunks = split_chunks(text, args.chunk_chars)
    spath = state_path_of(args)
    state = load_state(spath) if args.resume else None

    if state and state.get("total") == len(chunks):
        parts = state.get("parts", [])
        done = state.get("done", len(parts))
        seed = args.seed if args.seed is not None else state.get("seed")
        if not args.quiet:
            print("→ 续跑：已完成 {}/{} 块（状态 {}）".format(done, len(chunks), spath), file=sys.stderr)
    else:
        parts, done, seed = [], 0, args.seed
        if args.resume and not args.quiet:
            print("→ 未找到可用状态文件，从头开始（{}）".format(spath), file=sys.stderr)

    stop_at = len(chunks)
    if args.max_chunks:
        stop_at = min(stop_at, done + args.max_chunks)

    changes = []
    started = time.time()
    for i in range(done, stop_at):
        chunk_seed = None if seed is None else seed + i
        rewriter = AIRewriter(user_rules_path=args.rules, random_seed=chunk_seed)
        part, ch = rewriter.rewrite(chunks[i], aggressive=args.aggressive)
        parts.append(part)
        changes.extend(ch)
        save_state(spath, {"total": len(chunks), "done": i + 1, "parts": parts,
                           "seed": seed, "aggressive": args.aggressive})
        if not args.quiet:
            print("  [块 {}/{}] {} 字 → {} 字".format(i + 1, len(chunks), len(chunks[i]), len(part)),
                  file=sys.stderr)

    if len(parts) < len(chunks):
        print("→ 已处理 {}/{} 块，未完成（状态已保存：{}）。\n"
              "→ 继续：在原命令后加 `--resume`（参数保持一致）。".format(len(parts), len(chunks), spath),
              file=sys.stderr)
        return None, changes, time.time() - started

    rewritten = "".join(parts)
    if os.path.isfile(spath):
        os.remove(spath)
    return rewritten, changes, time.time() - started


def main():
    parser = build_parser("把 AI 味文本改写得更自然（本地规则，不联网）")
    add_common_args(parser, with_aggressive=True)
    parser.add_argument("--seed", type=int, default=None,
                        help="随机种子；固定后同一输入可复现同样的改写结果")
    parser.add_argument("--chunk-chars", type=int, default=0, metavar="N",
                        help="分块改写：每块最多 N 字（<= --max-chars），用于超长文本与断点续跑")
    parser.add_argument("--resume", action="store_true",
                        help="从上次中断处继续（读取状态文件，跳过已完成块）")
    parser.add_argument("--state", default=None, metavar="PATH",
                        help="状态文件路径（默认 <输出文件>.resume.json）")
    parser.add_argument("--max-chunks", type=int, default=0, metavar="N",
                        help="本次最多处理 N 块（试跑用；配合 --resume 可分批推进）")

    args = parser.parse_args()

    text, _ = read_input(args)
    if args.chunk_chars:
        if args.chunk_chars > args.max_chars:
            print("[参数冲突] --chunk-chars({}) 不能大于 --max-chars({})：单块上限须不大于整体上限。"
                  .format(args.chunk_chars, args.max_chars), file=sys.stderr)
            sys.exit(2)
        validate_text(text, args.max_chars, check_length=False)
        rewritten, changes, elapsed = rewrite_in_chunks(args, text)
    else:
        validate_text(text, args.max_chars)
        if args.seed is None and not args.quiet:
            print("→ 未指定 --seed：本次同义词替换为随机结果，重复运行会有差异；"
                  "需要可复现请加 `--seed 42`。", file=sys.stderr)
        started = time.time()
        rewriter = AIRewriter(user_rules_path=args.rules, random_seed=args.seed)
        rewritten, changes = rewriter.rewrite(text, aggressive=args.aggressive)
        elapsed = time.time() - started

    if rewritten is None:
        sys.exit(6)

    if not args.quiet and changes:
        print("改动 {} 处：".format(len(changes)), file=sys.stderr)
        for c in changes[:50]:
            print(" • {}".format(c), file=sys.stderr)
        if len(changes) > 50:
            print(" • ……另有 {} 处未列出".format(len(changes) - 50), file=sys.stderr)

    if args.output:
        write_file(args.output, rewritten)
        if not args.quiet:
            print("→ 已写入 {}".format(args.output), file=sys.stderr)
    else:
        print(rewritten)

    if not args.quiet:
        print("→ 用时 {:.2f}s（输入 {} 字，改动 {} 处）".format(elapsed, len(text), len(changes)),
              file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        print("[文件未找到] {}\n→ 建议：请检查文件路径是否正确，确认规则文件存在。".format(e), file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as e:
        print("[规则解析失败] JSON 格式错误：{}（位置 {}）\n→ 建议：请检查规则文件是否为合法 JSON。"
              .format(e.msg, e.pos), file=sys.stderr)
        sys.exit(3)
    except MemoryError:
        print("[内存不足] 输入文本过大，无法一次性处理。\n→ 建议：用 `--chunk-chars 3000` 分块处理。",
              file=sys.stderr)
        sys.exit(4)
    except KeyboardInterrupt:
        print("\n[已中断] 已完成的块已保存，重跑原命令加 `--resume` 可继续。", file=sys.stderr)
        sys.exit(6)
    except Exception as e:
        print("[未知错误] {}: {}\n→ 建议：请检查输入文本是否有效，或尝试使用 -a 开启激进模式重试。"
              .format(type(e).__name__, e), file=sys.stderr)
        sys.exit(99)
