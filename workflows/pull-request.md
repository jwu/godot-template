# 研发 PR 交付

适用于准备、新建或跟进研发草稿 PR。

1. **核对候选**。核对工单、源和目标分支，按[检查与单测](checks.md)检查完整差异。交 `reviewer` 核对同版及[运行记录](../specs/pr.md#运行记录)所需证据。
2. **准备正文**。交 `pr` 按[正文规范](../specs/pr.md#正文)填写，核对[评审记录](../specs/pr.md#评审记录)及适用的人工验收项。
3. **按授权写入**。由 `pr` 在[授权范围](../specs/authorization.md#须经授权的操作)内提交和推送受审候选、创建或更新草稿。正文用 `--body-file`，已有 PR 沿用读回的正文及[历史记录](../specs/pr.md#正文更新与附件)。
4. **读回交付**。用 `gh pr view <编号> --json url,title,baseRefName,headRefName,headRefOid,isDraft,body` 核对候选、分支、草稿状态及正文，向用户汇报验收入口。需合入时转[合入流程](merge.md)。
