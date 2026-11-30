set shell := ["bash", "-eu", "-c"]
set positional-arguments
set dotenv-load

# 格式检查、lint、单元测试和按变更选查。
mod check 'just/check'
# 启动体验场景和有窗口的单测。
mod lab 'just/lab'
# 创建、查询和验证 Git worktree。
mod wt 'just/wt'

[default]
[private]
default:
    @python3 -B just/list_recipes.py

# 显示命令总览或单条命令的用法。
help *COMMAND:
    @python3 -B just/list_recipes.py "$@"

# 检查开发工具并启用仓库 Git hooks。
init:
    @bash scripts/init.sh

# 建立 Godot 资源和脚本类缓存。
import:
    "${GODOT_BIN:-godot}" --headless --path game --import

# 启动项目。可把 Godot 参数放在命令末尾。
play *ARGS:
    "${GODOT_BIN:-godot}" --path game "$@"

# 格式化项目 GDScript。
fmt:
    gdscript-formatter --use-spaces --indent-size 4 --reorder-code --exclude game/addons --exclude game/.godot --exclude game/reports game
