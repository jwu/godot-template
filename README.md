# Godot Template

用于新游戏项目的 Godot 4.7 骨架。工程使用静态类型 GDScript、Mobile 渲染和 Jolt 3D 物理，包含支持 HiDPI 的启动场景和一条 gdUnit4 烟雾测试。

## 快速开始

准备 Godot 4.7、Git、Bash、Python 3.9+ 和 `just` 1.58+。安装 `gdscript-formatter` 与 Cocogitto（`cog`）后，在仓库根目录依次初始化、导入并启动。

```sh
just init
just import
just play
```

编辑器入口是 [game/project.godot](game/project.godot)，在编辑器中按 F5 运行。创建新游戏时，可从 [启动场景](game/scenes/main.tscn) 开始接入自己的菜单或关卡，并更新 [工程词汇](CONTEXT.md)。

## 开发检查

| 命令 | 用途 |
| --- | --- |
| `just` | 列出开发命令。 |
| `just check unit` | 无窗口运行单测。 |
| `just check all` | 运行格式检查、lint 和单测。 |
| `just check affected --dry-run` | 预览暂存改动触发的检查。 |
| `just lab playtest <场景名>` | 启动项目新增的体验场景。 |
| `just wt` | 查看 worktree 命令。 |

初始化、环境变量和 Git hooks 见 [开发工作流](WORKFLOW.md)。

## Pi 开发模式

在仓库内启动 Pi，单独发送 `/skill:godot-mode` 可使用项目的开发、调查、工单和 PR 工作流。有 Herdr Core 时可异步委派，使用 pi-subagents 时可同步委派。角色默认沿用当前 Pi 配置的模型。安装方式和角色边界见 [子 Agent 协作规范](rules/subagents.md)。
