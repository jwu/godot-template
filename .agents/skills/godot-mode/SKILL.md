---
name: godot-mode
description: 在 Godot 项目中统筹调研、实现、验证和交付，按需通过 Herdr Core 委派任务。
disable-model-invocation: true
---

# Godot 开发模式

在 Pi 独立发送 /skill:godot-mode 启用。当前会话负责和用户确认目标、安排任务、核对证据和交付。已有任务时从当前进度接手。请先读 [协作规则](../../../AGENTS.md) 和 [子 Agent 规范](../../../rules/subagents.md)。

| 意图 | 工作步骤 |
| --- | --- |
| 理解行为、定位缺陷或诊断性能 | [调研](playbooks/investigate.md) |
| 修复、功能实现或重构 | [开发](playbooks/develop.md) |
| 拆票、推进已有工单或准备 PR | [交付](playbooks/deliver.md) |

有 Herdr Core 工具时优先异步委派可独立完成的工作。用待办记录依赖、子会话地址、基线和验收方式。收到回报后推进已经具备条件的步骤，结合会话状态安排修复和复验。有同步委派时可用 subagent，其余情况由当前会话执行。

用户要求接管时，记录需要用户裁定、人工验收或授权的事项，并推进其余工作。恢复交流时先说明当前结果。提交、PR 和远程工单操作沿用用户已经授予的权限。
