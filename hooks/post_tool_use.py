#!/usr/bin/env python3
"""PostToolUse hook：写入 docs 产物后，自动运行对应 Skill 的 evals 校验。

未通过 `/prompts:fitp-workflow` 显式启动流程时直接放行。
兼容 Claude Code 的 Write/Edit/MultiEdit（tool_input.file_path）与 Codex 的
apply_patch（tool_input.command 中的补丁信封）。校验结果以 additionalContext
回给模型；本 hook 不阻断工具调用。
`docs/data-struct-and-interface/` 下的产物按当前流程标记下唯一的
dev-context.md 推断开发序号；存在多个开发序号时退回产物格式校验。
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import _hooklib as lib

_MAX_REPORT_CHARS = 2000
_PATCH_FILE_PREFIXES = ("*** Add File: ", "*** Update File: ", "*** Delete File: ")
_PATCH_MOVE_PREFIX = "*** Move to: "
_DOC_IFACE_REL = Path("docs") / "data-struct-and-interface"


def _skill_for(relative: Path) -> str | None:
    """按产物相对开发序号目录的路径判断负责该产物的 Skill。"""
    name = relative.name
    parts = relative.parts

    if name.endswith("-requirement.md"):
        return "requirement-confirmer"
    if "task-list" in parts:
        return "task-planner"
    if "task-report" in parts:
        return "implementer"
    if "test-process" in parts:
        return "test-planner"
    if "test-report" in parts:
        return "test-runner"
    if "migration-info" in parts:
        return "dev-doc-writer"
    if name.endswith(("-dev-doc.md", "-flowchart.md", "-interface-contract.md")):
        return "dev-doc-writer"
    return None


def _paths_from_event(event: dict) -> list[str]:
    """取出本次写入的目标文件：Claude 用 file_path，Codex 用补丁信封。"""
    tool_input = event.get("tool_input") or {}
    file_path = str(tool_input.get("file_path") or "")
    if file_path:
        return [file_path]

    patch = str(tool_input.get("command") or "")
    if not patch:
        return []

    paths: list[str] = []
    moved: dict[str, str] = {}
    current: str | None = None
    for raw in patch.splitlines():
        line = raw.strip()
        for prefix in _PATCH_FILE_PREFIXES:
            if line.startswith(prefix):
                current = line[len(prefix) :].strip()
                if current:
                    paths.append(current)
                break
        else:
            if line.startswith(_PATCH_MOVE_PREFIX) and current:
                target = line[len(_PATCH_MOVE_PREFIX) :].strip()
                if target:
                    moved[current] = target

    return [moved.get(path, path) for path in paths]


def _locate(file_path: str, project_dir: Path) -> tuple[Path, str, str] | None:
    """把写入路径落到某个开发序号目录，并判断应跑哪个 Skill 的校验。"""
    path = Path(file_path)
    if not path.is_absolute():
        path = project_dir / path

    located = lib.dev_index_from_path(str(path))
    if not located:
        return None

    index_dir, seq = located
    try:
        relative = path.resolve().relative_to(index_dir)
    except ValueError:
        return None

    skill = _skill_for(relative)
    if not skill:
        return None
    return index_dir, seq, skill


def _is_doc_sync_target(file_path: str, project_dir: Path) -> bool:
    """判断写入目标是否落在 docs/data-struct-and-interface/ 下。"""
    path = Path(file_path)
    if not path.is_absolute():
        path = project_dir / path
    try:
        path.resolve().relative_to((project_dir / _DOC_IFACE_REL).resolve())
    except ValueError:
        return False
    return True


def _single_dev_index(project_dir: Path) -> tuple[Path, str] | None:
    """取流程标记下唯一带 dev-context.md 的开发序号目录；不存在或多个时返回 None。"""
    root = project_dir / lib.DEV_DOCS_REL
    if not root.is_dir():
        return None
    dirs = sorted(
        path
        for path in root.iterdir()
        if path.is_dir() and path.name != ".pending" and (path / lib.DEV_CONTEXT_FILE).is_file()
    )
    if len(dirs) != 1:
        return None
    return dirs[0], dirs[0].name


def _run_verify(script: Path, args: list[str], project_dir: Path) -> tuple[int | None, str]:
    """运行校验脚本，返回 (退出码, 合并输出)；无法执行时退出码为 None。"""
    try:
        completed = subprocess.run(
            [sys.executable, str(script), *args],
            cwd=str(project_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, str(exc)

    output = (completed.stdout + completed.stderr).strip()
    if len(output) > _MAX_REPORT_CHARS:
        output = output[:_MAX_REPORT_CHARS] + "\n…（输出过长已截断）"
    return completed.returncode, output


def _verify(index_dir: Path, seq: str, skill: str, project_dir: Path) -> str:
    """运行指定 Skill 的产物校验，返回给模型的反馈文本。"""
    script = lib.plugin_root() / "skills" / skill / "evals" / "verify_artifacts.py"
    if not script.is_file():
        return ""

    code, output = _run_verify(script, [str(index_dir)], project_dir)
    if code is None:
        return f"[产物校验] {skill} 校验未能执行：{output}"

    status = "通过" if code == 0 else "未通过"
    return f"[产物校验] 开发序号 {seq} / {skill} —— {status}\n{output}"


def _verify_doc_sync(project_dir: Path) -> str:
    """运行 project-doc-sync 的产物校验；有唯一开发序号时一并传入。"""
    script = (
        lib.plugin_root() / "skills" / "project-doc-sync" / "evals" / "verify_artifacts.py"
    )
    if not script.is_file():
        return ""

    located = _single_dev_index(project_dir)
    seq = located[1] if located else ""
    args = [str(project_dir)]
    if seq:
        args.append(seq)

    code, output = _run_verify(script, args, project_dir)
    if code is None:
        return f"[产物校验] project-doc-sync 校验未能执行：{output}"

    status = "通过" if code == 0 else "未通过"
    scope = f"开发序号 {seq}" if seq else "未关联开发序号"
    return f"[产物校验] {scope} / project-doc-sync —— {status}\n{output}"


def main() -> int:
    event = lib.read_event()
    project_dir = Path(event.get("cwd") or Path.cwd())
    if not lib.workflow_started(project_dir):
        return 0
    reports: list[str] = []
    seen: set[tuple[str, str]] = set()

    for file_path in _paths_from_event(event):
        target = Path(file_path)
        if not target.is_absolute():
            target = project_dir / target
        if not target.exists():
            # 删除或移动后目标已不存在，不对缺失文件运行产物校验。
            continue

        if _is_doc_sync_target(file_path, project_dir):
            key = ("doc-sync", "project-doc-sync")
            if key in seen:
                continue
            seen.add(key)

            report = _verify_doc_sync(project_dir)
            if report:
                reports.append(report)
            continue

        located = _locate(file_path, project_dir)
        if not located:
            continue

        index_dir, seq, skill = located
        key = (str(index_dir), skill)
        if key in seen:
            continue
        seen.add(key)

        report = _verify(index_dir, seq, skill, project_dir)
        if report:
            reports.append(report)

    if reports:
        lib.emit_context("PostToolUse", "\n\n".join(reports))
    return 0


if __name__ == "__main__":
    lib.configure_stdio()
    sys.exit(main())
