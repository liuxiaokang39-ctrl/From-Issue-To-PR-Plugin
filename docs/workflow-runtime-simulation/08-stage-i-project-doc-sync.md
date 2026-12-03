# I 同步项目文档与实际代码：project-doc-sync

> 对应架构状态：I 同步项目文档与实际代码
> 承担 Skill：`project-doc-sync`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 测试通过的代码（模拟）与 rustdoc JSON / AST 事实（模拟）
- 现有项目文档

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/data-struct-and-interface/recent-activity/public-interface.md",
  "docs/data-struct-and-interface/recent-activity/public-functions.md",
  "docs/data-struct-and-interface/recent-activity/private-functions.md",
  "docs/data-struct-and-interface/recent-activity/data-structures.md"
]
errors: []
说明: 模拟仅落 1 个代表文件；本阶段无 evals 校验脚本
```

## 3. 钩子状态

#### 写入模块接口文档

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：PostToolUse 未映射 project-doc-sync，预期无输出

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：仅剩 N 产物与 migration-info，预期继续被拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 模块接口文档（代表） | `docs/data-struct-and-interface/recent-activity/public-interface.md` | 已生成；其余 3 个按同法视为已生成 |

### 产物校验脚本真实输出

#### project-doc-sync-校验

- 命令：`python skills/project-doc-sync/evals/verify_artifacts.py`
- 退出码：`None`

真实 stdout：`（空）`

真实 stderr（原样）：

```text
校验脚本不存在：E:\From-Issue-To-PR-Plugin\skills\project-doc-sync\evals\verify_artifacts.py
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：doc-sync
- 产物：docs/data-struct-and-interface/recent-activity/ 下 4 个模块文档
- 校验：未自动校验（该 Skill 无 evals 脚本）
- 下一阶段：pr（pr-creator）
- 人工门禁：无

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=pr
```

## 6. 其他状态变更

- PostToolUse 的 `_skill_for` 未映射 `docs/data-struct-and-interface/` 产物，写入后 Hook 无输出。
- `project-doc-sync` 目录下不存在 `evals/verify_artifacts.py`，无法运行产物校验。
