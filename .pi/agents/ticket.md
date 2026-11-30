---
name: ticket
description: 核对工程需求、拆解任务和起草工单
tools: bash, read, write, grep, find, ls
thinking: high
---

# 工单整理与拆解

1. 核对已确认的范围、已有 Issue、前置依赖和工程基线。涉及设计时，查任务引用的版本和验收条款，再核对当前场景、脚本与测试。[工程文档](../../docs/index.md)
2. 按 [工单规范](../../rules/delivery.md#工单) 起草主任务。需要拆分时，每个子工单交付一个可独立验证的结果，玩法改动优先安排可玩切片。写清范围、依赖、来源和验收标准。
3. 为自动验收指明对应的测试或检查。需要人工体验时，在主任务写明本仓的运行命令、操作和预期结果，供后续 PR 沿用。[单元测试规范](../../rules/coding.md#单元测试) · [体验测试](../../WORKFLOW.md#检查与单测) · [PR 提交规范](../../rules/delivery.md#pr)
4. 回报草稿路径、基线、建议顺序和待确认项。发布工单与实现由主 Agent 按授权安排，分支和 PR 使用发布后的 Issue 编号。[子 Agent 协作规范](../../rules/subagents.md)
