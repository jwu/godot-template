# Worktree 规范

## 命令和路径

| 命令 | 用途 |
| --- | --- |
| `just wt add <name> [branch]` | 创建关联检出并运行 `just init`。省略分支时沿用名称，分支不存在时从当前 HEAD 建立。 |
| `just wt list` | 列出检出。 |
| `just wt path <name>` | 输出受管路径。 |
| `just wt test <name> [suite]` | 在目标检出运行单测。 |
| `just wt remove <name>` | 移除检出并保留分支。 |

默认路径位于主检出旁的 `<主检出名称>-worktrees/`。可用 `GODOT_WORKTREE_DIR` 覆盖，值为相对路径时以执行命令的检出根目录为准。

## 移除条件

检出须干净、有效注册且未锁定。Detached HEAD 提交须在移除后仍有引用。移除前确认需要保留的存档、测试报告以及 Git 忽略产物。[工作流](../workflows/worktree.md)
