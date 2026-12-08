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

启用 `lead` 后，当前会话优先异步派发，包括一次性调研和检查。[lead 技能](../.agents/skills/lead/SKILL.md)

- 有 Herdr Core 时用 `hc_subagent`。记下返回地址和送达状态，使用 `hc_send` 传递结果或后续指示。送达异常或需要诊断时用 `hc_read` 查看，工作结束后用 `hc_rm` 收尾。
- 仅有同步委派时用 `subagent`。任务涉及当前对话时用 `session: "fork"`，独立任务在任务描述中写齐上下文。
- 派发材料写明任务标识、交付物、基线 SHA、范围、可写路径、验收命令、证据类型和回报要求。调研列出待核实的问题和可能改变结论的证据。缺陷复现回报附基线、实际操作及原样输出。对外动作附适用的[授权来源](authorization.md#授权记录)。
- 对可能长时间运行的检查、Godot 和网络命令设置超时。超时后回报实际命令、时限及已得输出，核对残留进程后判断能否修复并重试。
- 按独立范围分配并行任务。同一文件交给一位 Agent，依赖前一项结果的任务顺序执行。需要独立修改时，用各自的 worktree。[Worktree 用法](../workflows/worktree.md)

### 工单角色的思考等级

`ticket` 默认以 `high` 启动。L2 和需要多条交付 PR 或多个实施步骤的 L1 用 `xhigh`，L0 和其余 L1 用 `high`。[复杂度等级](tickets.md#复杂度等级)

派发前能判级时，可用 `subagent` 或 `hc_subagent` 的 `thinking` 参数指定 `high` 或 `xhigh`。省略参数时，`ticket` 按默认等级启动，在判级后用 `thk_lv` 自调。该工具由 `@johnnywu/pi-config` 提供。工具不可用时，沿用启动等级。

## 验证与评审

1. `coder` 汇报基线、改动文件、实际运行的命令及结果，列明尚未验证的事项。Godot 单测用 `just check unit`，跨 worktree 单测用 `just wt test <name>`。交审暂存改动时附 `git write-tree` 返回的树 SHA，便于评审核对同一份改动。[检查与单测](../workflows/checks.md)
2. `reviewer` 核对改动范围、实现是否符合设计、关键行为是否有覆盖，以及已有断言是否被削弱。测试证据与评审版本不一致时，先补齐对应证据。[单元测试规范](coding.md#单元测试)
3. 评审从第 1 轮起计，退修后递增。每轮给出轮次、受审 SHA 和结论。必修项写明位置、影响和证据，限于正确性、仓库规范、验收或证据缺失。既有问题和待确认事项单列。候选应有的媒体须在交审时可核对。运行日志至少抽查一条，行为和数值结论用原命令复跑。按[合并风险评分](pr.md#合并风险评分)给出四项分档和依据，标明强制人验项。[G5 收敛失败](authorization.md#g5-收敛失败)

### 退修与复审

退修交接附评审原文的绝对路径、候选版本和必修项裁定。实现者逐项回应，附改动位置与复验证据。认为「不修」或「不适用」时附该判定在当前版本成立的依据。复审逐项核对同版证据。待裁定或未闭合的必修项阻塞通过。主 Agent 汇总自动验证和人工体验结论。

## PR 交接

向 `pr` 提供候选检出、源和目标分支、关联工单、验收步骤、各轮评审原文路径以及同版本的检查、日志和媒体证据。已有 PR 附 URL 与读回的 `headRefOid`，列明应替换与可沿用的证据。涉及单测变化时附用例计数和合理性结论。[研发 PR 交付](../workflows/pull-request.md)、[PR 正文写入](../workflows/pr-edit.md)、[PR 提交规范](pr.md)
