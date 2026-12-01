#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""detect / transform / compare / rewrite 共用的命令行工具。

统一参数解析、输入读取、错误提示与公共常量，避免各 CLI 各写一套。
"""
import sys
from typing import Tuple, Optional

from utils import read_file


# 单次输入上限（字符，去空格换行口径由调用方报告）。与文档「1 万字」一致。
MAX_CHARS = 10000


# ---------- 统一的检测类别列表 ----------
# 用于 detect.py / compare.py 展示；与 DetectionReport 字段对齐
DETECTION_CATEGORIES = [
    ("AI 套话",             "ai_jargon_count"),
    ("夸大表述",            "puffery_count"),
    ("营销腔",              "marketing_count"),
    ("模糊引用",            "vague_count"),
    ("骑墙含糊",            "hedging_count"),
    ("聊天机器人痕迹",      "chatbot_count"),
    ("引用格式错误",        "citation_count"),
    ("知识截止声明",        "cutoff_count"),
    ("Markdown 残留",       "markdown_count"),
    ("否定式排比",          "negative_parallel_count"),
    ("浮夸动词",            "superficial_verb_count"),
    ("填充短语",            "filler_count"),
    ("三连排比",            "rule_of_three_count"),
    ("句首套路",            "sentence_starter_count"),
    ("修辞问句",            "rhetorical_count"),
    ("列表标记",            "list_marker_count"),
]

PUNCTUATION_ITEMS = [
    ("破折号（——）",       "em_dash_count"),
    ("弯引号",              "curly_quote_count"),
    ("感叹号",              "exclamation_count"),
    ("问号",                "question_count"),
]


# ---------- 公共 CLI 参数 ----------
def build_parser(description: str):
    """构造中文提示的 ArgumentParser（参数分组标题与 -h 说明本地化）。"""
    import argparse

    parser = argparse.ArgumentParser(description=description, add_help=False)
    parser._positionals.title = "位置参数"
    parser._optionals.title = "可选参数"
    parser.add_argument("-h", "--help", action="help", help="显示本帮助并退出")
    return parser



def add_common_args(parser, *, with_output: bool = True,
                    with_aggressive: bool = False,
                    with_quiet: bool = True) -> None:
    """向 argparse.ArgumentParser 添加公共参数（中文提示）。

    :param parser: argparse.ArgumentParser 实例
    :param with_output: 是否添加 -o/--output 参数
    :param with_aggressive: 是否添加 -a/--aggressive 参数
    :param with_quiet: 是否添加 -q/--quiet 参数
    """
    parser.add_argument(
        "input", nargs="?",
        help="输入文件路径（省略则从标准输入读取）"
    )
    parser.add_argument(
        "-r", "--rules",
        help="自定义规则 JSON 文件路径"
    )
    if with_output:
        parser.add_argument(
            "-o", "--output",
            help="结果写入文件（默认输出到标准输出）"
        )
    if with_aggressive:
        parser.add_argument(
            "-a", "--aggressive", action="store_true",
            help="启用激进改写模式（改动更多，风险也更高）"
        )
    if with_quiet:
        parser.add_argument(
            "-q", "--quiet", action="store_true",
            help="静默模式：不打印改动清单与耗时"
        )
    parser.add_argument(
        "--max-chars", type=int, default=MAX_CHARS, metavar="N",
        help="单次输入字符上限，默认 {}；超出直接拒绝并提示分段".format(MAX_CHARS)
    )


# ---------- 统一输入读取 ----------
def read_input(args) -> Tuple[str, Optional[str]]:
    """从命令行参数读取输入文本。

    :returns: (text, input_path_or_None)
    """
    if args.input:
        try:
            text = read_file(args.input)
            return text, args.input
        except FileNotFoundError:
            print(
                "[文件未找到] 无法读取输入文件：{}。\n"
                "→ 建议：请检查文件路径是否正确，确认文件存在且未被占用。".format(args.input),
                file=sys.stderr
            )
            sys.exit(1)
        except PermissionError:
            print(
                "[权限不足] 没有读取权限：{}。\n"
                "→ 建议：请检查文件权限设置，或尝试以管理员身份运行。".format(args.input),
                file=sys.stderr
            )
            sys.exit(1)
        except UnicodeDecodeError:
            print(
                "[编码错误] 文件编码不兼容：{}。\n"
                "→ 建议：请确认文件为 UTF-8 编码，或将文本粘贴到标准输入。".format(args.input),
                file=sys.stderr
            )
            sys.exit(1)
    else:
        text = sys.stdin.read()
        return text, None


def validate_text(text: str, limit: int = MAX_CHARS, check_length: bool = True) -> None:
    """验证输入非空且不超过单次上限；不满足则中文提示并退出。

    :param check_length: 分块模式传 False（总长不设限，改由单块上限约束）。
    退出码：1=空输入；5=超长。
    """
    if not text:
        print(
            "[输入为空] 没有收到任何文本内容。\n"
            "→ 建议：请提供待检测/改写的文本，或指定文件路径（如 `python detect.py mytext.txt`），"
            "也可通过管道输入（`echo 文本 | python detect.py`）。",
            file=sys.stderr
        )
        sys.exit(1)

    if check_length and limit and len(text) > limit:
        print(
            "[输入过大] 本次文本 {} 字，超过单次上限 {} 字。\n"
            "→ 建议：按自然章节拆成多个文件分别处理再合并；确需一次处理可加 `--max-chars {}` "
            "提高上限（长文本耗时会线性增加）。".format(len(text), limit, len(text)),
            file=sys.stderr
        )
        sys.exit(5)
