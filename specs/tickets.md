# 工单规范

GitHub Issue 记录交付目标、依赖、验收和决策。临时草稿放在 `tickets/`。[需求拆解工作流](../workflows/split-requirement.md)

## 工单类型

| 类型 | 适用范围 | 模板 |
| --- | --- | --- |
| `type:bug` | 已有行为不符合预期 | [缺陷](../.github/ISSUE_TEMPLATE/bug.md) |
| `type:feature` | 新增或改变外部行为 | [功能](../.github/ISSUE_TEMPLATE/feature.md) |
| `type:refactor` | 保持行为的结构调整 | [重构](../.github/ISSUE_TEMPLATE/refactor.md) |
| `type:tooling` | 工具、验证或协作流程变化 | [工具与工作流](../.github/ISSUE_TEMPLATE/tooling.md) |

项目已配置对应标签时使用一项。多交付结果的母单用[母单模板](../.github/ISSUE_TEMPLATE/parent.md)，按总体目标归类。

## 复杂度等级

- **L0**。范围小，用户请求或已有来源给出验收判据，可直接交付。
- **L1**。一个独立交付结果，由一张工单写清范围、取舍和验收。
- **L2**。多项交付需要分别排序或验收。母单写共同目标、顺序和整体验收，子单写各自结果。用 GitHub 原生 sub-issue 和依赖关系记录。

## 正文写法

标题写交付结果，缺陷标题写可观察症状。使用类型模板，保留适用小节。验收给出可执行命令、操作及预期结果。原始日志、详细计划和长期证据用链接引用。[文风](writing/style.md)、[评论规范](comments.md)

设计任务写明来源链接、锁定版本或章节、批准范围和依赖。工程任务写明用户要求或已有依据。记录影响范围或验收的取舍。草稿编号用于本地，分支、提交和 PR 使用发布后的实际 Issue 编号。

## 流转与结案

工单可记录 `draft`、`ready`、`in-progress`、`in-review`、`acceptance` 和 `done`。用户明确的当前本地任务可依据对话开工。对已发布并走工单审阅的任务，批准须对应具体正文和验收范围。变更实质范围后核对既有批准。[版本绑定](authorization.md#版本绑定)

### 结案条件

子单须达到验收判据、完成对应检查、评审和适用合入。母单另核对所需子单、整体验收及实际交付。记录实际交付版本、复验结果和人工结论。适用条件未满足时保持开放。取消时说明原因和替代工单，用 `not planned` 关闭。已关闭任务回归时按证据决定关联新工单或重开。[记录触发](comments.md#记录触发)
