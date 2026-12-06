# From Issue To PR

From Issue To PR 是一个 Codex 插件：它把开发者手上模糊的需求，按固定阶段推进到可合并的 PR，解决「需求到代码之间缺少可追溯产物与统一判定标准」的问题。`spec-manager` 是不占阶段序号的管理角色，负责维护开发规范，并在流程启动时预分配开发序号、在需求确认后分配分支与开发工作区。`project-doc-sync` 为独立步骤，不在主链路中。

## 前置条件

| 依赖 | 用途 | 必需性 |
| --- | --- | --- |
| 支持插件的 Codex CLI（`codex plugin` 可用） | 安装与加载插件 | 必需 |
| Python 3.9+ | 运行 `hooks/` 下的 Hook 脚本与各 Skill 的 `evals/` 脚本 | 必需 |
| git | 分支、提交与 PR 流程 | 必需 |
| GitHub CLI（`gh`），已执行 `gh auth login` | 读取 / 创建 Issue、创建草稿 PR、查看 CI 与转为可评审 | `requirement-confirmer`（创建 Issue 时）、`issue-writer`、`ci-runner`、`pr-creator` 阶段必需 |
| Rust 工具链（`rust-script`） | 生成 rustdoc JSON 与 AST 事实 | 仅 `project-doc-sync` 阶段必需 |

本项目不使用数据库；需要连通的只有 GitHub（通过 `gh` 访问）。

`hooks/hooks.json` 默认以 `python` 调用脚本。若系统只有 `python3`，安装前需把该文件中的命令改为 `python3`。

## 安装

安装步骤由 Agent 按 [docs/install/codex.md](docs/install/codex.md) 执行。请先下载 [docs/install/codex.md](docs/install/codex.md)，然后将该文件与下面这句话一起发给 Agent：

```
请读取 docs/install/codex.md，按其中步骤为我安装 From Issue To PR 插件。
```

> **安装完成后还需要两步：**
>
> 1. **同意钩子**：插件安装不会自动信任 Hook。按 `docs/install/codex.md` 的指引运行 `/hooks`，逐条查看并信任 `from-issue-to-pr` 的 Hook 条目。
> 2. **重启应用**：重启安装本插件的应用，使插件与 Hook 重新加载后生效。

> **注：** 如需安装指定版本，请前往 [发行版页面](https://github.com/liuxiaokang39-ctrl/From-Issue-To-PR-Plugin/releases) 下载对应版本的 `codex.md` 文件，再按上述步骤执行安装。

## 快速启动

安装完成后，在对话框输入下面这行启动全流程：

```text
/prompts:fitp-workflow
```

插件先做启动检查，再确认开发序号并创建 `docs/dev-docs/<开发序号>/` 目录骨架，然后提示「请描述本次开发计划的需求」；描述后进入 A 阶段，由 `requirement-confirmer` 确认需求并把 A 需求文档直接写入序号目录，询问是否创建 Issue，再由 `issue-writer` 创建 Issue、`spec-manager` 分配分支与工作区并写 `dev-context.md`。编码完成后先由 `conformance-reviewer` 对代码变动做符合性审查（对照流程图、开发文档与公有接口契约，只审查不修改），通过后再进入测试流程。每个阶段结束时都会给出下一条可复制的命令：

```text
/prompts:fitp-workflow -devId=<开发序号> -stage=<下一阶段>
```

测试、CI 或代码符合性审查不通过时按回流目标使用 `-reStage=<implement|dev-doc|test-plan|test-run>` 回流。已有 Issue 时可直接续接：

```text
/prompts:fitp-workflow <Issue链接>
```

插件 Hook 仅在通过 `/prompts:fitp-workflow` 显式启动流程后生效；普通对话或单独调用阶段 Skill 不会触发 Hook。流程标记 24 小时内有效，每次调用命令自动刷新，`pr` 阶段完成时删除。

只想确认需求并创建 Issue，使用独立入口 `/prompts:fitp-issueWriter -devId=<开发序号>`；它只调用 `issue-writer`，读取序号目录下已确认的 A 需求文档创建远端 Issue，不调用 `spec-manager`、不分配开发序号，也不生成 Issue 本地留档。

也可按阶段单独执行，命令不带开发序号参数，由 Skill 从 `dev-context` 定位：

```text
/prompts:fitp-requirement   /prompts:fitp-dev-doc     /prompts:fitp-task
/prompts:fitp-implement     /prompts:fitp-review      /prompts:fitp-test-plan
/prompts:fitp-test-run      /prompts:fitp-ci          /prompts:fitp-pr
```

`project-doc-sync` 已移出主链路，需要同步项目文档时单独执行 `/prompts:fitp-doc-sync`，不要求测试报告已通过。

- 开发序号在流程启动时确认并创建目录骨架，分支与开发工作区由 `spec-manager` 分配与登记，无需手动提供。
- 阶段续跑命令可直接粘贴执行，从下一阶段继续；审查不通过并选择修复或改设计时，同样按统一提示继续。
- 阶段结束统一提示：如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段。

## 许可证

本项目采用 [Apache-2.0 许可证](LICENSE)。

## 它不做什么

- **不替代 Codex 的权限与沙箱**：插件不改变 Codex 的沙箱与审批设置，也不替代 Codex 自身的权限确认。
- **不自动信任 Hook**：Hook 必须由人工在 `/hooks` 中逐条审核并信任；插件升级导致 Hook 定义变化后需重新审核。
- **命令不在插件内直接生效**：Codex 不加载 `commands/`，安装时需把命令文件复制到 `~/.codex/prompts/`（以 `/prompts:xxx` 调用，见 [docs/install/codex.md](docs/install/codex.md)）。
- **不自动启动流程**：未通过 `/prompts:fitp-workflow` 显式启动时，Hook 不注入上下文、不拦截收尾、不干预工具调用；单独调用阶段 Skill 也不会激活 Hook。
- **不覆盖全部文件写入**：Hook 监听 Codex 的 `Bash` 与 `apply_patch`；通过其他工具或脚本写文件时不会触发产物校验。PreToolUse 只拦截不可逆的 git / gh 命令，不再依赖授权锁，也不再拦截管理产物写入。
- **管理产物只由 spec-manager 写入**：开发规范、`docs/dev-docs/<开发序号>/` 骨架、`dev-context.md` 与开发分支具有独占写入约束，其他 Skill 只读规范、只按登记值执行；该约束由各 `SKILL.md` 约束，不再由 Hook 强制。
- **不写本地 Issue / PR 副本与 CI 报告**：Issue 只存在远端；A 需求文档直接写入 `docs/dev-docs/<开发序号>/`；PR 只在远端维护；CI 结果只从 `gh pr checks` 读取。
- **不支持 Rust 以外的项目文档同步与开发规范生成**：`project-doc-sync` 与 `spec-manager` 本版本仅处理 Rust 项目，其他语言的对应能力不在范围内。
- **不合并 PR、不绕过 CI**：`ci-runner` 创建或复用同一个草稿 PR 并触发 / 监控 CI，只修复 CI / 依赖 / 流水线配置；`pr-creator` 补全标题正文并转为可评审，CI 未全部通过时不转为可评审；插件还会拦截 `gh pr merge --admin`、强制推送、`reset --hard` 等不可逆操作。
- **符合性审查只读、不改代码**：`conformance-reviewer` 只对照状态流转流程图、开发文档与公有接口契约审查业务实现代码变动（不含注释），不修改代码或设计，也不写审查报告；差异与结论只在对话中输出，不通过时由用户选择由 `implementer` 修复、由 `test-runner` 修复、修改设计或暂不处理。
