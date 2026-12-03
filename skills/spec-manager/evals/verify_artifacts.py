#!/usr/bin/env python3
"""校验 spec-manager 执行后是否在约定位置生成产物。

用法：
    python evals/verify_artifacts.py <项目根>             # 启动检查模式
    python evals/verify_artifacts.py <项目根> <开发序号>  # 开发信息分配模式

示例：
    python evals/verify_artifacts.py .
    python evals/verify_artifacts.py . 4

约定产物：
- docs/dev-standards/rust-coding-standards.md（存在且内容非空）；
- docs/dev-standards/project-architecture-standards.md（存在且内容非空）；
- docs/dev-standards/migration-info/（目录存在）；
- 开发信息分配模式下额外校验：
  - docs/dev-docs/<开发序号>/ 及其下的 task-list/、test-process/、
    task-report/、test-report/ 四个子目录；
  - docs/dev-docs/<开发序号>/ 下存在已迁移的 <title>-requirement.md，
    且 docs/dev-docs/.pending/ 下无残留需求文档；
  - docs/dev-docs/<开发序号>/dev-context.md，登记值（开发序号、分支名、
    项目根目录）齐全且非占位，工作区表格（名称 / 类型 / 目录）至少一条「读写」，
    且目录为项目根相对路径并存在于项目根下。

开发分支不由本脚本校验，由 Agent 依据 `git branch` 复核。

退出码：全部通过为 0；有缺失或内容为空为 1；参数错误为 2。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

_SPEC_DOCS = (
    Path("docs") / "dev-standards" / "rust-coding-standards.md",
    Path("docs") / "dev-standards" / "project-architecture-standards.md",
)
_MIGRATION_DIR = Path("docs") / "dev-standards" / "migration-info"
_DEV_DOCS_DIR = Path("docs") / "dev-docs"
_PENDING_DIR = _DEV_DOCS_DIR / ".pending"
_CONTEXT_FILE = "dev-context.md"
_SKELETON_DIRS = ("task-list", "test-process", "task-report", "test-report")
_CONTEXT_FIELDS = ("开发序号", "分支名", "项目根目录")
_CONTEXT_RE = re.compile(r"^\s*[-*]\s*(开发序号|分支名|项目根目录)\s*[:：]\s*(.+?)\s*$")
_WORKSPACE_TYPES = ("只读", "读写")
_REQUIREMENT_SUFFIX = "-requirement.md"


def _is_non_empty(path: Path) -> bool:
    try:
        return bool(path.read_text(encoding="utf-8", errors="replace").strip())
    except OSError:
        return False


def _context_values(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return values
    for line in text.splitlines():
        match = _CONTEXT_RE.match(line)
        if match:
            values[match.group(1)] = match.group(2).strip()
    return values


def _workspace_rows(path: Path) -> list[tuple[str, str, str]]:
    """读取登记文件中的工作区表格，返回 [(名称, 类型, 目录)]。"""
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return []
    rows: list[tuple[str, str, str]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) != 3:
            continue
        name, kind, directory = cells
        if kind in _WORKSPACE_TYPES:
            rows.append((name, kind, directory))
    return rows


def _is_placeholder(value: str) -> bool:
    return not value or value.startswith("<")


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print("用法：python evals/verify_artifacts.py <项目根> [开发序号]", file=sys.stderr)
        return 2

    project_root = Path(argv[1])
    if not project_root.is_dir():
        print(f"项目根不存在：{project_root}", file=sys.stderr)
        return 2

    seq = argv[2].strip() if len(argv) == 3 else ""
    if len(argv) == 3 and not seq:
        print("开发序号不能为空", file=sys.stderr)
        return 2

    mode = "开发信息分配" if seq else "启动检查"
    print(f"[产物校验] spec-manager —— {project_root} / 模式 {mode} / 开发序号 {seq or '未分配'}")
    failures = 0

    for relative in _SPEC_DOCS:
        path = project_root / relative
        if not path.is_file():
            print(f"  ✗ 缺少规范文档：{relative}")
            failures += 1
        elif not _is_non_empty(path):
            print(f"  ✗ 规范文档内容为空：{relative}")
            failures += 1
        else:
            print(f"  ✓ 规范文档：{relative}")

    migration_dir = project_root / _MIGRATION_DIR
    if migration_dir.is_dir():
        print(f"  ✓ 迁移信息目录：{_MIGRATION_DIR}")
    else:
        print(f"  ✗ 缺少迁移信息目录：{_MIGRATION_DIR}")
        failures += 1

    if seq:
        index_dir = project_root / _DEV_DOCS_DIR / seq
        if not index_dir.is_dir():
            print(f"  ✗ 缺少开发序号目录：{_DEV_DOCS_DIR / seq}")
            failures += 1
        else:
            print(f"  ✓ 开发序号目录：{_DEV_DOCS_DIR / seq}")
            for name in _SKELETON_DIRS:
                if (index_dir / name).is_dir():
                    print(f"  ✓ 目录骨架：{(_DEV_DOCS_DIR / seq / name)}")
                else:
                    print(f"  ✗ 缺少目录骨架：{(_DEV_DOCS_DIR / seq / name)}")
                    failures += 1

            requirement_docs = sorted(
                path
                for path in index_dir.iterdir()
                if path.is_file() and path.name.endswith(_REQUIREMENT_SUFFIX)
            )
            if not requirement_docs:
                print(f"  ✗ 缺少已迁移的 A 需求文档：<title>{_REQUIREMENT_SUFFIX}")
                failures += 1
            else:
                for path in requirement_docs:
                    print(f"  ✓ A 需求文档：{path}")

            pending_dir = project_root / _PENDING_DIR
            if pending_dir.is_dir():
                residues = sorted(
                    path
                    for path in pending_dir.iterdir()
                    if path.is_file() and path.name.endswith(_REQUIREMENT_SUFFIX)
                )
                if residues:
                    names = "、".join(path.name for path in residues)
                    print(f"  ✗ .pending 下仍有未迁移的需求文档：{names}")
                    failures += 1

            context_path = index_dir / _CONTEXT_FILE
            values = _context_values(context_path)
            if not context_path.is_file():
                print(f"  ✗ 缺少开发上下文登记文件：{(_DEV_DOCS_DIR / seq / _CONTEXT_FILE)}")
                failures += 1
            else:
                for field in _CONTEXT_FIELDS:
                    value = values.get(field, "")
                    if _is_placeholder(value):
                        print(f"  ✗ 登记文件缺少有效值：{field}")
                        failures += 1
                    else:
                        print(f"  ✓ 登记值：{field} = {value}")

                rows = _workspace_rows(context_path)
                if not rows:
                    print("  ✗ 登记文件缺少工作区表格（名称 / 类型 / 目录）")
                    failures += 1
                else:
                    for name, kind, directory in rows:
                        if _is_placeholder(name) or _is_placeholder(directory):
                            print(f"  ✗ 工作区条目缺少有效值：{name or '（空名称）'}")
                            failures += 1
                            continue
                        target = project_root / directory
                        if Path(directory).is_absolute() or not target.is_dir():
                            print(f"  ✗ 工作区目录不存在于项目根下：{name} → {directory}")
                            failures += 1
                        else:
                            print(f"  ✓ 工作区：{name}（{kind}）→ {directory}")
                    if not any(kind == "读写" for _, kind, _ in rows):
                        print("  ✗ 工作区表格中没有「读写」工作区")
                        failures += 1

    print()
    if failures:
        print(f"结果：失败（{failures} 项）")
        return 1
    print("结果：通过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
