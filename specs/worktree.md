# Worktree 规范

## 初始化与配置

在检出根目录运行 `just init`，检查开发工具和 Git hooks。可用进程环境或检出根目录下的 `.env` 设置 `GODOT_BIN` 和 `GODOT_WORKTREE_DIR`，进程环境优先。新检出使用本地资源时，按需用 `just import` 建立缓存。[环境准备](../README.md#环境准备)

## 创建与使用

创建前核对目标提交、分支和 `just wt list` 的注册状态。为独立写入使用未在其他检出检出的分支。`just wt add` 在分支不存在时以命令所在检出的 `HEAD` 为基线。指定其他基线时，先从该提交建立分支，再将分支名传给 `just wt add`。目标路径须可用且未注册。[分支职责](release.md#分支职责)

只读复验可将已核对的提交 SHA 检出为 detached HEAD。核对 PR 时，读取 `origin` 对应 GitHub 仓库的 `headRefOid`。本地缺少该提交时，用 `git fetch origin refs/pull/<N>/head` 获取，再用 `git rev-parse FETCH_HEAD` 核对完整 SHA。SHA 与 `headRefOid` 不一致时，重新读取 PR 版本。需要保留提交时，用 `git update-ref refs/godot-template/pr/<N>/<SHA> <SHA>` 建立本地引用。用 `just wt path <name>` 解析受管路径，再用 `git -c core.hooksPath=/dev/null worktree add --detach -- <路径> <SHA>` 检出已核对的提交。

分支检出由 `just wt add` 自动运行 `just init`。初始化失败会保留已创建的检出和分支，修正报错后到目标检出重试 `just init`。手动创建的检出按需在目标目录初始化，运行外部候选的工具前先审阅其代码。

## 命令和路径

| 命令 | 用途 |
| --- | --- |
| `just wt add <name> [branch]` | 创建关联检出并运行 `just init`。省略分支时沿用名称，分支不存在时从当前 HEAD 建立。 |
| `just wt list` | 列出检出。 |
| `just wt path <name>` | 输出受管路径。 |
| `just wt test <name> [SUITE [ARGV]...]` | 在目标检出运行 `just check unit`，后续参数原样转发。 |
| `just wt remove <name>` | 移除检出并保留分支。 |

默认路径位于主检出旁的 `<主检出名称>-worktrees/`。可用 `GODOT_WORKTREE_DIR` 覆盖，值为相对路径时以执行命令的检出根目录为准。

## 移除条件

检出须干净、有效注册且未锁定。Detached HEAD 提交须在移除后仍有引用。移除前确认需要保留的存档、测试报告以及 Git 忽略产物。

已有 PR head 保留引用时，用 `git for-each-ref refs/godot-template/pr/<N>/` 列出引用。确认无检出依赖该引用且获准移除后，用 `git update-ref -d refs/godot-template/pr/<N>/<SHA> <SHA>` 删除。多个检出可以共用一个保留引用。[移除任务检出](../workflows/branch-cleanup.md#移除任务检出)
