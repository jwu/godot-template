# 子 Agent 协作规范

主 Agent 负责核对需求、安排任务、核对结果和交付。角色定义位于 [.pi/agents/](../.pi/agents/)，默认沿用 Pi 的模型配置。

| 角色 | 职责 |
| --- | --- |
| [scout](../.pi/agents/scout.md) | 只读调研，定位场景、代码、证据和待确认项。 |
| [worker](../.pi/agents/worker.md) | 执行验证、文档修改等范围明确的工作。 |
| [coder](../.pi/agents/coder.md) | 实现改动并给出可复跑的验证结果。 |
| [reviewer](../.pi/agents/reviewer.md) | 独立核对实现、回归风险与测试证据。 |
| [ticket](../.pi/agents/ticket.md) | 起草工程工单，记录依赖和验收。 |
| [pr](../.pi/agents/pr.md) | 准备 PR 正文，获授权后创建或更新草稿。 |

## 启用

在具备 Herdr Core 的 Pi 中，通过 `pi install npm:@johnnywu/pi-herdr-agents` 安装异步委派扩展。同步委派使用 `pi install npm:@johnnywu/pi-subagents`。扩展是可选的，常规工程命令独立运行。

## 委派与核验

- 写明目标、基线、允许改动的路径、验收命令和已授权操作。独立写入任务可使用各自的 [worktree](../WORKFLOW.md#worktree)，同一文件由一个 Agent 修改。
- 一次性委派可用 `subagent`。Herdr 中用 `hc_subagent` 启动任务，记下子会话地址并核对送达状态。让子 Agent 完成或受阻时通过 `hc_send` 回报。送达异常时用 `hc_read` 诊断。
- 实现者回报基线、改动文件、实际命令及结果。评审核对同一版本，若交付物是提交或暂存树则记录对应 SHA。必修项写明位置和影响，修复后复跑相关验证。
- 收到异步回报后推进已就绪的检查、修复和交接。用 `hc_rm` 关闭已结束且无需续用的子会话。
