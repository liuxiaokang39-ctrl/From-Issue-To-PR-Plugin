#!/usr/bin/env python3
"""把本插件的命令安装到 Codex 的 prompts 约定目录。

commands/  → ~/.codex/prompts/*.md，Codex 以 /prompts:xxx 暴露为入口。
本插件不再安装 Agent，也不改动 config.toml。

用法：
    python scripts/install_codex.py                      # 默认写入 ~/.codex/prompts
    python scripts/install_codex.py --prompts-dir <目录> # 覆盖 prompts 目录
    python scripts/install_codex.py --dry-run            # 只打印将要执行的复制
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_COMMAND_COUNT = 12


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="安装 Codex 命令提示词")
    parser.add_argument("--prompts-dir", help="覆盖 prompts 目录（默认 ~/.codex/prompts）")
    parser.add_argument("--dry-run", action="store_true", help="只打印计划，不写入")
    return parser.parse_args()


def resolve_prompts_dir(args: argparse.Namespace) -> Path:
    """返回 prompts 目录，默认 ~/.codex/prompts。"""
    if args.prompts_dir:
        return Path(args.prompts_dir).expanduser()
    return Path.home() / ".codex" / "prompts"


def copy_files(files: list[Path], target: Path, dry_run: bool) -> list[Path]:
    copied: list[Path] = []
    for src in files:
        dest = target / src.name
        copied.append(dest)
        if dry_run:
            continue
        target.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    return copied


def main() -> int:
    args = parse_args()
    prompts_dir = resolve_prompts_dir(args)
    command_files = sorted((PLUGIN_ROOT / "commands").glob("*.md"))

    if len(command_files) != EXPECTED_COMMAND_COUNT:
        print(
            f"commands/ 下命令数为 {len(command_files)}，期望 {EXPECTED_COMMAND_COUNT}"
            "（fitp-workflow、fitp-issueWriter 与 10 个阶段独立命令）；请检查命令文件后重试。",
            file=sys.stderr,
        )
        return 1

    print(f"插件目录：{PLUGIN_ROOT}")
    print(f"prompts 目录：{prompts_dir}")

    copied_commands = copy_files(command_files, prompts_dir, args.dry_run)

    print("\n安装结果：")
    print(f"- 命令提示词 {len(copied_commands)} 个（期望 {EXPECTED_COMMAND_COUNT}）：")
    for dest in copied_commands:
        print(f"    {dest}")

    if args.dry_run:
        print("\n[dry-run] 未写入任何文件")
    else:
        print("\n完成。重启 Codex 后生效：命令用 /prompts:xxx 调用。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
