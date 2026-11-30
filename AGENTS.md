# AGENTS.md

本仓库是可用于启动新游戏的 Godot 4.7 骨架，默认使用中文协作。修改前先读 [开发工作流](WORKFLOW.md)。

## 入口

- [Godot 工程](game/project.godot) · [启动场景](game/scenes/main.tscn)
- [快速开始](README.md) · [工程文档索引](docs/index.md)
- [开发命令](justfile) · [子 Agent 协作规范](rules/subagents.md)

## 技术栈和目录

- 静态类型 GDScript、Mobile 渲染、Jolt 3D 物理、gdUnit4 6.0.0。
- 设计视口为 1280×720，启动场景按屏幕缩放配置窗口。
- `game/scenes/` 放启动场景。玩法资产按职责放在 `game/assets/`、`game/entities/`、`game/levels/`、`game/shared/` 和 `game/systems/`。
- `game/playtests/` 放独立体验场景，`game/tests/unit/` 放单测，`game/tools/` 放由 Godot 执行的开发工具。第三方 Godot 插件放在 `game/addons/`。
- `just/` 放 Just 分组，`scripts/` 放仓库级工具，`.githooks/` 放提交检查。Pi 角色在 `.pi/agents/`，开发模式在 `.agents/skills/godot-mode/`。

## 编辑与验证

- 编辑场景前读取现有节点和脚本。场景与同名脚本同目录。按 [GDScript 规范](rules/coding.md) 使用静态类型和中文注释，保留脚本的 `.uid`。
- 命名美术资产遵循 [资产规范](rules/assets.md)。修改检查映射时遵循 [选查规范](rules/check-radius.md)。
- 用 `just check unit` 验证核心行为，用 `just lab playtest <场景名>` 验证视觉和手感。暂存后可用 `just check affected` 复核相关检查。
- 查玩法语义时从 [工程词汇](CONTEXT.md) 和相关架构决策开始。术语使用「中文（English）」格式。Markdown 嵌套列表用四空格缩进，目录用行内代码引用。
- Godot API 优先查本地 `~/docs/godot-docs/`，涉及引擎内部行为时查 `~/src/godot@godotengine/`。

## 协作与提交

- 工单使用 GitHub Issues，标题与正文默认用中文。[Issue tracker](docs/agents/issue-tracker.md) · [Triage labels](docs/agents/triage-labels.md)
- Git 提交使用 `type(scope): 中文描述`。完成 Issue 时在直接交付的提交或 PR 中写对应的 `Closes #N`，逐行列出。按实际合入方式选择关闭位置。
- 经用户授权后执行提交、推送、发布工单或修改远程状态。删除文件、大规模移动或覆盖、新增目录体系、批量重构、安装 Godot 插件和修改 `game/project.godot` 或 `game/.godot/` 前先确认。
- 保留 `rules/` 的目录结构。按 [工单与 PR](rules/delivery.md) 记录验收与交付。
