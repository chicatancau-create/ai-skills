#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Command-line interface for AI text detection."""

import argparse
import json
import sys
from pathlib import Path

_project_root = str(Path(__file__).resolve().parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from cli_utils import (
    add_common_args, build_parser, read_input, validate_text,
    DETECTION_CATEGORIES, PUNCTUATION_ITEMS,
)
from analyzer import AIDetector
from utils import write_file


LEVEL_CN = {"very high": "极高", "high": "高", "medium": "中", "low": "低"}

METRIC_DEFS = {
    "char_count": "去掉空格与换行后的字符数",
    "word_count": "中英文词块计数（中文按连续汉字块，英文按单词）",
    "ai_probability": "问题总数 ÷ (字数×0.5) × 100，上限 100；样本越短越敏感，长文会被稀释",
}


def print_report(report):
    """打印中文检测报告。"""
    icons = {"very high": "\U0001f534", "high": "\U0001f7e0",
             "medium": "\U0001f7e1", "low": "\U0001f7e2"}

    lines = []
    lines.append("")
    lines.append("=" * 60)
    lines.append("AI 痕迹检测报告")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"字数：{report.word_count}")
    lines.append(f"字符数（去空格换行）：{report.char_count}")
    lines.append(f"问题总数：{report.total_issues}")
    lines.append(
        f"AI 概率：{icons.get(report.ai_level, '')} "
        f"{report.ai_probability:.1f}%（等级：{LEVEL_CN.get(report.ai_level, report.ai_level)}）"
    )

    lines.append("")
    lines.append("-" * 60)
    lines.append("分类明细：")
    lines.append("-" * 60)

    for name, attr in DETECTION_CATEGORIES:
        count = getattr(report, attr)
        if count > 0:
            lines.append(f"  {name:<18} {count}")

    lines.append("")
    lines.append("-" * 60)
    lines.append("标点：")
    lines.append("-" * 60)
    for name, attr in PUNCTUATION_ITEMS:
        count = getattr(report, attr)
        if count > 0:
            lines.append(f"  {name:<18} {count}")

    if report.sentence_reports:
        high_risk = [s for s in report.sentence_reports if s.score > 0]
        if high_risk:
            lines.append("")
            lines.append("=" * 60)
            lines.append("可疑句（含问题）：")
            lines.append("=" * 60)
            for i, s in enumerate(high_risk[:10], 1):
                lines.append("")
                lines.append(f"{i}. [评分 {s.score}] {s.sentence[:100]}...")
                if s.reasons:
                    lines.append(f"   原因：{', '.join(s.reasons[:3])}")
            if len(high_risk) > 10:
                lines.append(f"\n……另有 {len(high_risk) - 10} 句未列出。")

    lines.append("")
    lines.append("-" * 60)
    lines.append("口径：字符数＝去掉空格与换行后的长度；字数＝中英文词块计数；")
    lines.append("      AI 概率＝问题总数 ÷ (字数×0.5) × 100（上限 100），短样本更敏感、长文会被稀释。")

    if report.char_count < 200:
        lines.append("")
        lines.append("样本提示：字符数 < 200，概率与等级波动较大，仅作方向参考；"
                     "需要判等级建议补到 300 字以上再测。")

    return "\n".join(lines)


def main():
    parser = build_parser("检测文本中的 AI 痕迹（只诊断，不改写）")
    add_common_args(parser, with_aggressive=False)
    parser.add_argument("-j", "--json", action="store_true",
                        help="以 JSON 格式输出（含指标口径字段 metric_defs）")
    parser.add_argument("-s", "--score-only", action="store_true",
                        help="只打印问题数与 AI 概率")
    parser.add_argument("--no-sentences", action="store_true",
                        help="不列出可疑句明细")

    args = parser.parse_args()

    text, _ = read_input(args)
    validate_text(text, args.max_chars)

    detector = AIDetector(user_rules_path=args.rules)
    report = detector.detect(text)

    if args.json:
        output = {
            "word_count": report.word_count,
            "char_count": report.char_count,
            "total_issues": report.total_issues,
            "ai_probability": report.ai_probability,
            "ai_level": report.ai_level,
            "categories": {attr: getattr(report, attr) for _, attr in DETECTION_CATEGORIES},
            "punctuation": {attr: getattr(report, attr) for _, attr in PUNCTUATION_ITEMS},
            "metric_defs": METRIC_DEFS,
        }
        if report.char_count < 200:
            output["sample_warning"] = "字符数 < 200，概率与等级波动较大，仅作方向参考"
        result = json.dumps(output, ensure_ascii=False, indent=2)
    elif args.score_only:
        result = (
            f"Issues: {report.total_issues} | "
            f"Words: {report.word_count} | "
            f"AI: {report.ai_probability:.1f}% ({report.ai_level})"
        )
    else:
        result = print_report(report)

    if args.output:
        write_file(args.output, result)
        if not args.quiet:
            print(f"\u2192 Saved to {args.output}", file=sys.stderr)
    else:
        print(result)


    # 差异化退出码：便于 CI/CD 流水线根据 AI 概率做出自动化决策
    level_map = {"low": 0, "medium": 1, "high": 2,
                 "very high": 3, "very_high": 3}
    sys.exit(level_map.get(report.ai_level, 0))


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        print(f"[文件未找到] {e}\n→ 建议：请检查文件路径是否正确，确认规则文件存在。", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as e:
        print(f"[规则解析失败] JSON 格式错误：{e.msg}（位置 {e.pos}）\n→ 建议：请检查规则文件是否为合法 JSON，可使用 jsonlint 验证。", file=sys.stderr)
        sys.exit(3)
    except MemoryError:
        print("[内存不足] 输入文本过大，无法一次性处理。\n→ 建议：将文本拆分为多个小文件分批处理。", file=sys.stderr)
        sys.exit(4)
    except Exception as e:
        print(f"[未知错误] {type(e).__name__}: {e}\n→ 建议：请检查输入文本是否有效，或尝试使用 --rules 指定规则文件路径。", file=sys.stderr)
        sys.exit(99)
