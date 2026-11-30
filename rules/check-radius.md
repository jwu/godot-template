# 检查影响范围配置规范

在 `check-radius.json` 中维护 Just 检查命令和变更路径的映射。[配置文件](../check-radius.json)

## 书写格式

- 顶层是规则数组。每条规则先写 `checks`，再写 `files`，两者都是非空数组。
- 使用两个空格缩进。每个数组项单独占一行，只有一项时也换行。
- `checks` 按完整命令排序，`files` 按完整路径或 glob 排序。两者都使用区分大小写的字典序升序。

## 检查命令

`checks` 的每一项都是以 `just` 开头的完整命令，可带参数。命令按规则的排列顺序执行，拆分后参数相同的命令只执行一次。含空格的参数可用引号括起来。

| `checks` | 执行内容 |
| --- | --- |
| `just check fmt` | 检查 GDScript 格式和声明顺序。 |
| `just check lint` | 检查 GDScript 代码风格。 |
| `just check unit` | 运行 `game/tests/unit/` 下的全部 gdUnit4 套件。 |

## 文件匹配

`files` 使用相对于仓库根目录的正斜杠路径。可以写完整文件路径，也可以写类似 `rg -g` 的 glob。`*` 匹配单层路径中的任意字符，`**/` 匹配零层或多层目录。`game/**/*.gd` 因此同时匹配 `game/main.gd` 和 `game/entities/player/player.gd`。末尾的 `/` 也表示递归目录匹配，`game/assets/` 等同于 `game/assets/**`。

以 `!` 开头的 glob 从同一规则的匹配结果中排除路径。每条规则至少要有一个包含模式。

```json
[
  {
    "checks": [
      "just check fmt",
      "just check lint"
    ],
    "files": [
      "!game/.godot/**",
      "!game/addons/**",
      "game/**/*.gd"
    ]
  }
]
```

暂存改动后运行 `just check affected --dry-run`，检查命中的命令和触发路径。[开发工作流](../WORKFLOW.md#按变更运行检查)
