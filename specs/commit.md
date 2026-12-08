# 提交规范

使用 Conventional Commits，格式为 `type(scope): 中文描述`。例如 `chore(game/config): 配置 Godot 工程骨架`。scope 可省略。填写时按 PR 的改动类型选一级或二级 scope，例如 `game` 或 `game/config`。`cog verify` 按白名单校验。[改动类型](pr.md#改动类型)、[cog.toml](../cog.toml)

- 每个提交聚焦一项改动，描述改动内容。
- Git hooks 路径未设置时，`just init` 会启用 `.githooks/` 中的 hooks。`pre-commit` 运行 `just check pre-commit`，`commit-msg` 用 `cog verify` 校验提交消息。
- 暂存改动后运行 `just check affected` 执行受影响的检查。
