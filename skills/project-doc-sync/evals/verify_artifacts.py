#!/usr/bin/env python3
"""校验 project-doc-sync 执行后是否在约定位置生成模块接口与数据结构文档。

用法：
    python evals/verify_artifacts.py <项目根> [开发序号]

示例：
    python evals/verify_artifacts.py .
    python evals/verify_artifacts.py . 12

约定产物：
- docs/data-struct-and-interface/<模块名>/ 目录，模块名取 Rust 模块路径去掉 crate 根
  （crate 根写 crate/，crate::foo::bar 写 foo/bar/），每一级目录名为合法标识符；
- 每个模块目录固定包含 public-interface.md、public-functions.md、private-functions.md、
  data-structures.md 四个文件，且内容均非空；
- 根目录下不得直接放置 Markdown 文件，模块文档必须落在模块目录内；
- 提供开发序号时，额外校验 docs/dev-docs/<开发序号>/dev-context.md 存在且非空。

退出码：全部通过为 0；有缺失或不符合约定为 1；参数错误为 2。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

_DOCS_ROOT = Path("docs") / "data-struct-and-interface"
_DEV_DOCS_DIR = Path("docs") / "dev-docs"
_CONTEXT_FILE = "dev-context.md"
_MODULE_FILES = (
    "public-interface.md",
    "public-functions.md",
    "private-functions.md",
    "data-structures.md",
)
_SEGMENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _is_non_empty(path: Path) -> bool:
    try:
        return bool(path.read_text(encoding="utf-8", errors="replace").strip())
    except OSError:
        return False


def _module_dirs(root: Path) -> list[Path]:
    """取出包含文件的模块目录（不含根目录自身）。"""
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_dir() and any(child.is_file() for child in path.iterdir())
    )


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

    print(f"[产物校验] project-doc-sync —— {project_root} / 开发序号 {seq or '未关联'}")
    failures = 0

    if seq:
        context_path = project_root / _DEV_DOCS_DIR / seq / _CONTEXT_FILE
        if not context_path.is_file():
            print(f"  ✗ 缺少开发上下文登记文件：{_DEV_DOCS_DIR / seq / _CONTEXT_FILE}")
            failures += 1
        elif not _is_non_empty(context_path):
            print(f"  ✗ 开发上下文登记文件内容为空：{context_path}")
            failures += 1
        else:
            print(f"  ✓ 开发上下文登记文件：{_DEV_DOCS_DIR / seq / _CONTEXT_FILE}")

    root = project_root / _DOCS_ROOT
    if not root.is_dir():
        print(f"  ✗ 缺少模块文档根目录：{_DOCS_ROOT}")
        print()
        print(f"结果：失败（{failures + 1} 项）")
        return 1

    stray_files = sorted(path for path in root.iterdir() if path.is_file())
    if stray_files:
        names = "、".join(path.name for path in stray_files)
        print(f"  ✗ 根目录下存在未归档文件，须放入模块目录：{names}")
        failures += 1

    modules = _module_dirs(root)
    if not modules:
        print(f"  ✗ 未找到任何模块目录：{_DOCS_ROOT}")
        failures += 1

    for module in modules:
        relative = module.relative_to(root)
        segments = relative.parts
        if not all(_SEGMENT_RE.match(segment) for segment in segments):
            print(f"  ✗ 模块目录须对应 Rust 模块路径（标识符层级）：{_DOCS_ROOT / relative}")
            failures += 1
            continue

        print(f"  ✓ 模块目录：{_DOCS_ROOT / relative}")
        for name in _MODULE_FILES:
            path = module / name
            if not path.is_file():
                print(f"    ✗ 缺少产物：{relative / name}")
                failures += 1
            elif not _is_non_empty(path):
                print(f"    ✗ 产物内容为空：{relative / name}")
                failures += 1
            else:
                print(f"    ✓ 产物：{relative / name}")

        unexpected = sorted(
            child.name
            for child in module.iterdir()
            if child.is_file() and child.suffix == ".md" and child.name not in _MODULE_FILES
        )
        if unexpected:
            print(f"    ✗ 存在约定之外的 Markdown 产物：{'、'.join(unexpected)}")
            failures += 1

    print()
    if failures:
        print(f"结果：失败（{failures} 项）")
        return 1
    print("结果：通过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
