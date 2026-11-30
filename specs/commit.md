# 提交规范

使用 Conventional Commits，格式为 `type(scope): 中文描述`。scope 可省略，可用名称见 [cog.toml](../cog.toml)。例如 `chore(config): 配置 Godot 工程骨架`。

- 每个提交聚焦一项改动，描述改动内容。
- Git hooks 路径未设置时，`just init` 会启用 `.githooks/` 中的 hooks。`pre-commit` 运行 `just check pre-commit`，`commit-msg` 用 `cog verify` 校验提交消息。
- 暂存改动后运行 `just check affected` 执行受影响的检查。
