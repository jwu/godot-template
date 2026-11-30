# 开发工作流

## 初始化

1. 按 [README](README.md#快速开始) 准备工具，在仓库根目录运行 `just init`。它会检查命令与 hooks 的可执行权限，并在 Git 尚未配置 hooks 路径时启用 `.githooks/`。
2. 运行 `just import` 建立资源和脚本类缓存，或用 Godot 编辑器打开 `game/project.godot`。
3. 运行 `just play` 启动项目。附加参数会传给 Godot，例如 `just play --headless --quit-after 5`。

工具支持根目录的本地 `.env`，进程环境优先。可用 `GODOT_BIN` 指定 Godot 命令名或可执行文件绝对路径。

## 检查与单测

```sh
just fmt                                          # 格式化项目 GDScript
just check fmt                                    # 检查格式
just check lint                                   # 检查代码风格
just check unit                                   # 无窗口运行全部单测
just check unit game/tests/unit/main_test.gd      # 执行单个套件
just lab window                                   # 有窗口地运行单测
just check all                                    # 格式、lint 和单测
```

单测运行器会刷新 Godot 导入缓存。测试放在 `game/tests/unit/`，报告生成在 `game/reports/`。脚本与对应的 `.uid` 文件一起提交。[编码规范](rules/coding.md#单元测试)

需要观察视觉或操作手感时，在 `game/playtests/` 添加独立的 `<场景名>_playtest.tscn`，再用 `just lab playtest <场景名>` 运行。体验场景可以独立打开和退出。

## 按变更运行检查

暂存改动后运行 `just check affected`。加 `--dry-run` 可查看命令及触发路径。映射规则维护在 [check-radius.json](check-radius.json)。[检查影响范围配置规范](rules/check-radius.md)

在 CI 中将 `GODOT_CHECK_BASE` 设为可解析的基准提交。选查基准与 `HEAD` 之间的路径。PR 可使用目标分支与当前分支的共同祖先，分支推送可使用推送前的提交。

提交前 hook 根据暂存路径选查工作区中的格式与 lint。存在部分暂存时，使用干净检出验证准备交付的版本。提交消息由 Cocogitto 校验，使用 Conventional Commits，描述用中文。经授权的 PR 使用仓库的目标分支与工单约定。[工单与 PR](rules/delivery.md)

## Worktree

```sh
just wt add <name> [branch]
just wt list
just wt path <name>
just wt test <name> [suite]
just wt remove <name>
```

默认将检出放在主检出旁的 `<主检出名称>-worktrees/`，可通过 `GODOT_WORKTREE_DIR` 改写。相对路径以运行命令的检出根目录为准。省略分支名时使用 `<name>`，分支尚未存在时从当前 `HEAD` 创建。创建后会在新检出运行 `just init`。

`just wt remove` 要求检出无改动、未锁定，且 detached HEAD 提交在移除后仍有引用。命令会保留分支。移除前备份有用的存档、测试报告和其他 Git 忽略文件。
