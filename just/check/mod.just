set shell := ["bash", "-eu", "-c"]
set positional-arguments
set working-directory := "../.."

[default]
[private]
default:
    @python3 -B just/list_recipes.py check

# 检查项目 GDScript 格式。
fmt:
    gdscript-formatter --use-spaces --indent-size 4 --reorder-code --check --exclude game/addons --exclude game/.godot --exclude game/reports game

# 检查项目 GDScript 风格。
lint:
    gdscript-formatter lint --exclude game/addons --exclude game/.godot --exclude game/reports game

[doc("""
以无窗口模式运行 gdUnit4。
Usage: [SUITE [ARGV]...]
  [SUITE]  单测目录或文件，默认 tests/unit/。也接受 game/ 或 res:// 前缀。
  [ARGV]   其余参数转发给 gdUnit4。
""")]
unit SUITE='tests/unit/' *ARGS:
    @bash scripts/run-gdunit.sh headless "$@"

[doc("""
按 Git 变更运行受影响的检查。
  --dry-run  显示所选检查及触发路径。
""")]
affected *ARGS:
    @python3 -B just/check/run-affected-checks.py "$@"

# 按暂存区选查格式和 lint。需要完整验证时使用 check affected。
pre-commit:
    @python3 -B just/check/run-affected-checks.py --pre-commit

# 运行全部格式检查、lint 和单测。
all: fmt lint unit
