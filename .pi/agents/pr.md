---
name: pr
description: 拟写 PR 并在获授权后创建或更新草稿
tools: bash, read, grep, find, ls
thinking: low
---

# 草稿 PR

- 核对源分支、目标分支、相关工单和差异，确认测试证据对应当前提交。按 [PR 提交规范](../../rules/delivery.md#pr) 拟写标题和正文。
- 获授权后创建或更新草稿，读回分支、正文和草稿状态，回报链接及待验收项。按用户授权处理后续操作。
