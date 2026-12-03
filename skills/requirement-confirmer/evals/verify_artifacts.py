#!/usr/bin/env python3
"""校验 requirement-confirmer 执行后是否在约定位置生成 A 需求文档。

用法：
    python evals/verify_artifacts.py <需求文档所在目录>

示例：
    python evals/verify_artifacts.py docs/dev-docs/.pending
    python evals/verify_artifacts.py docs/dev-docs/001

约定产物为目录下的 `<title>-requirement.md`，`<title>` 为英文 kebab-case
（全小写、不含中文），文件须存在且内容非空。

退出码：全部通过为 0；有缺失或不符合约定为 1；参数错误为 2。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

_SUFFIX = "-requirement.md"
_TITLE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _is_non_empty(path: Path) -> bool:
    try:
        return bool(path.read_text(encoding="utf-8", errors="replace").strip())
    except OSError:
        return False


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("用法：python evals/verify_artifacts.py <需求文档所在目录>", file=sys.stderr)
        return 2

    root = Path(argv[1])
    if not root.is_dir():
        print(f"目录不存在：{root}", file=sys.stderr)
        return 2

    print(f"[产物校验] requirement-confirmer —— {root}")
    failures = 0

    matches = sorted(
        path for path in root.iterdir() if path.is_file() and path.name.endswith(_SUFFIX)
    )
    if not matches:
        print(f"  ✗ 缺少 A 需求文档：<title>{_SUFFIX}")
        failures += 1

    for path in matches:
        title = path.name[: -len(_SUFFIX)]
        if not title or not _TITLE_RE.match(title):
            print(f"  ✗ 需求文档标题须为英文 kebab-case：{path.name}")
            failures += 1
        elif not _is_non_empty(path):
            print(f"  ✗ 需求文档内容为空：{path}")
            failures += 1
        else:
            print(f"  ✓ A 需求文档：{path}")

    print()
    if failures:
        print(f"结果：失败（{failures} 项）")
        return 1
    print("结果：通过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
