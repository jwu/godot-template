# 子 Agent 协作规范

主 Agent 根据任务选用子 Agent，并负责整合结果、核对验证证据和向用户汇报。范围小、改动紧密相关的任务可由主 Agent 直接处理。

## 角色

角色定义位于 [.pi/agents/](../.pi/agents/)。按当前会话可用的角色和工具派发，在任务说明里写明本仓的验证和试玩入口。[开发工作流](../WORKFLOW.md)

| 角色 | 职责 |
| --- | --- |
| [`scout`](../.pi/agents/scout.md) | 只读调研。定位文档、代码和场景入口，报告文件路径、行号和待确认项。 |
| [`worker`](../.pi/agents/worker.md) | 执行边界明确的任务，如运行检查、核对差异和更新指定文档。 |
| [`coder`](../.pi/agents/coder.md) | 独立分析并实现代码改动，按约定验证后交审。 |
| [`reviewer`](../.pi/agents/reviewer.md) | 由未参与实现的 Agent 担任，只读审查改动范围、实现和测试证据。 |
| [`pr`](../.pi/agents/pr.md) | 拟写 PR 标题和正文，获授权后创建 draft PR 并回报链接。 |
| [`ticket`](../.pi/agents/ticket.md) | 核对需求和依赖，起草主任务及所需的子工单，写清验收标准和试玩入口。 |

## 启用

有 Herdr Core 的 Pi 可通过 `pi install npm:@johnnywu/pi-herdr-agents` 安装异步委派扩展。同步委派用 `pi install npm:@johnnywu/pi-subagents`。角色沿用当前 Pi 配置的模型。

## 委派与交接

在 [godot-mode](../.agents/skills/godot-mode/SKILL.md) 中，lead 按技能规定优先异步派发，包括一次性调研和检查。

- 有 Herdr Core 时用 `hc_subagent`。记下返回地址和送达状态，使用 `hc_send` 传递结果或后续指示。送达异常或需要诊断时用 `hc_read` 查看，工作结束后用 `hc_rm` 收尾。
- 仅有同步委派时用 `subagent`。任务涉及当前对话时用 `session: "fork"`，独立任务在任务描述中写齐上下文。
- 派发时写明目标、基线、允许改动的范围、验收方式和回报要求。向 `ticket` 派发时，附需求链接和适用的设计版本，并写清草稿交付位置。派发沿用已经取得的授权，外部操作由授权范围决定。
- 按独立范围分配并行任务。同一文件交给一位 Agent，依赖前一项结果的任务顺序执行。需要独立修改时，用各自的 worktree。[Worktree 用法](../WORKFLOW.md#worktree)

## 验证与评审

1. `coder` 汇报基线、改动文件、实际运行的命令及结果，列明尚未验证的事项。Godot 单测用 `just check unit`，跨 worktree 单测用 `just wt test <name>`。交审暂存改动时附 `git write-tree` 返回的树 SHA，便于评审核对同一份改动。[检查与单测](../WORKFLOW.md#检查与单测)
2. `reviewer` 核对改动范围、实现是否符合设计、关键行为是否有覆盖，以及已有断言是否被削弱。测试证据与评审版本不一致时，先补齐对应证据。[单元测试规范](coding.md#单元测试)
3. 评审给出带位置和影响的必修项。实现者修复并复跑相关检查，评审按需复核。主 Agent 汇总自动验证和人工体验各自的结论。

## PR 交接

向 `pr` 提供源分支、目标分支、相关工单和验证结果。按 [PR 提交规范](pr.md) 准备正文、提交草稿和核对远端内容。
