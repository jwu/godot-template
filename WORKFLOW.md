# 开发工作流

## 开发循环

- [日常开发](workflows/daily.md)涵盖初始化、修改、验证和交付。
- [检查与单测](workflows/checks.md)涵盖受影响检查、Godot 单测和 Playtest。
- [准备和清理 Worktree](workflows/worktree.md)适用于平行实现或按版本验证候选。

## 按任务

- [调研](workflows/investigate.md)用于解释、查状态或准备方案。
- [修复缺陷](workflows/fix.md)用于复现、修正和复验已有行为。
- [开发与重构](workflows/develop.md)用于交付新功能或保持行为的重构。
- [原型验证](workflows/prototype.md)用于实跑比较方案。
- [性能](workflows/performance.md)用于定位热点和验证优化。

## 工单与交付

- [拆票](workflows/split-requirement.md)用于准备可独立验收的交付工单。
- [工单交付](workflows/deliver.md)用于核对依赖、推进实现和结案。
- [研发 PR 交付](workflows/pull-request.md)用于准备或更新受审草稿及验收证据。
- [研发 PR 合入](workflows/merge.md)用于候选核对、合入复验和回填。

## 同步 DWBonk 的通用设计

[同步流程](workflows/sync-dwbonk.md)用于审核 DWBonk 的 `main` 并适配骨架。

## 检查与单测

[验证步骤](workflows/checks.md)与[选查方式](specs/check-radius.md#选查方式)。

## 按变更运行检查

[选查方式](specs/check-radius.md#选查方式)包含暂存、CI 和 PR 比较基准。

## Worktree

[准备和清理 Worktree](workflows/worktree.md)和[命令参数](specs/worktree.md#命令和路径)。
