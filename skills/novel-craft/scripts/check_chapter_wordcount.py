#!/usr/bin/env python3
"""
小说章节字数验证脚本
用法：
  python check_chapter_wordcount.py <文件或目录> [--min MIN_CHARS] [--json]

功能：
  - 统计中文小说章节的字数（仅计算中文字符）
  - 支持单文件检查和批量目录检查
  - 自动跳过 Markdown 格式符号
"""

import sys
import os
import re
import json
import argparse
from pathlib import Path


def strip_markdown(text: str) -> str:
    """去除 Markdown 格式符号"""
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'_{1,2}(.+?)_{1,2}', r'\1', text)
    text = re.sub(r'~~(.+?)~~', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*>\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'---+', '', text)
    text = re.sub(r'\|.*\|', '', text)
    return text


def count_chinese_chars(text: str) -> int:
    """仅统计中文字符数量"""
    cleaned = strip_markdown(text)
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', cleaned)
    return len(chinese_chars)


def count_total_chars(text: str) -> int:
    """统计所有字符数量（去除 Markdown 后）"""
    cleaned = strip_markdown(text)
    cleaned = re.sub(r'\s+', '', cleaned)
    return len(cleaned)


def check_file(filepath: str, min_chars: int = 3000) -> dict:
    """检查单个文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return {
            'file': filepath,
            'status': 'error',
            'message': str(e)
        }

    chinese_count = count_chinese_chars(content)
    total_count = count_total_chars(content)

    status = 'pass' if chinese_count >= min_chars else 'fail'

    return {
        'file': os.path.basename(filepath),
        'path': filepath,
        'chinese_chars': chinese_count,
        'total_chars': total_count,
        'min_required': min_chars,
        'status': status,
        'deficit': max(0, min_chars - chinese_count)
    }


def check_directory(dirpath: str, min_chars: int = 3000) -> list:
    """批量检查目录中的章节文件"""
    results = []
    chapter_files = sorted([
        f for f in os.listdir(dirpath)
        if f.startswith('第') and f.endswith('.md')
    ])

    if not chapter_files:
        chapter_files = sorted([
            f for f in os.listdir(dirpath)
            if f.endswith('.md') and f != 'README.md'
        ])

    for filename in chapter_files:
        filepath = os.path.join(dirpath, filename)
        if os.path.isfile(filepath):
            result = check_file(filepath, min_chars)
            results.append(result)

    return results


def print_report(results: list, output_json: bool = False):
    """输出检查报告"""
    if output_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return

    if not results:
        print("没有找到章节文件。")
        return

    total = len(results)
    passed = sum(1 for r in results if r['status'] == 'pass')
    failed = sum(1 for r in results if r['status'] == 'fail')
    errors = sum(1 for r in results if r['status'] == 'error')

    print(f"\n{'='*60}")
    print(f"  章节字数检查报告")
    print(f"{'='*60}")
    print(f"  总章节数: {total}  |  通过: {passed}  |  未通过: {failed}  |  错误: {errors}")
    print(f"{'='*60}\n")

    for r in results:
        if r['status'] == 'error':
            print(f"  [错误] {r['file']}: {r['message']}")
        elif r['status'] == 'pass':
            print(f"  [通过] {r['file']}: {r['chinese_chars']} 字")
        else:
            print(f"  [未通过] {r['file']}: {r['chinese_chars']} 字 (差 {r['deficit']} 字)")

    print(f"\n{'='*60}")

    if failed > 0:
        print(f"  有 {failed} 个章节未达到最低字数要求。")
    else:
        print(f"  所有章节均达标！")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(description='小说章节字数验证工具')
    parser.add_argument('path', help='章节文件或目录路径')
    parser.add_argument('--min', type=int, default=3000, help='最低中文字数要求（默认 3000）')
    parser.add_argument('--json', action='store_true', help='以 JSON 格式输出')

    args = parser.parse_args()

    if os.path.isfile(args.path):
        results = [check_file(args.path, args.min)]
    elif os.path.isdir(args.path):
        results = check_directory(args.path, args.min)
    else:
        print(f"错误: 路径不存在 - {args.path}", file=sys.stderr)
        sys.exit(1)

    print_report(results, args.json)

    has_failure = any(r['status'] == 'fail' for r in results)
    sys.exit(1 if has_failure else 0)


if __name__ == '__main__':
    main()
