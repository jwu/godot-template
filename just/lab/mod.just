set shell := ["bash", "-eu", "-c"]
set positional-arguments
set working-directory := "../.."

[default]
[private]
default:
    @python3 -B just/list_recipes.py lab

[doc("启动指定的 Playtest 场景。")]
[metadata("usage", "<scene> [ARGV]...")]
[metadata("argument", "<scene>", "game/playtests/ 下的场景名，省略 _playtest.tscn。")]
[metadata("argument", "[ARGV]...", "其余参数转发给 Godot。")]
playtest SCENE *ARGS:
    #!/usr/bin/env bash
    set -eu
    case "$#:$1" in 1:-h|1:--help) exec just help lab playtest ;; esac
    scene="playtests/${1}_playtest.tscn"
    shift
    if [[ ! -f "game/$scene" ]]; then
        printf '找不到体验场景：%s\n' "$scene" >&2
        exit 1
    fi
    exec "${GODOT_BIN:-godot}" --path game "res://$scene" "$@"

# 在有显示环境时运行 gdUnit4，参数同 just check unit。
[metadata("usage", "[SUITE [ARGV]...]")]
[metadata("argument", "[SUITE]", "单测目录或文件，默认 tests/unit/。")]
[metadata("argument", "[ARGV]...", "其余参数转发给 gdUnit4。")]
window SUITE='tests/unit/' *ARGS:
    @case "$#:${1:-}" in 1:-h|1:--help) exec just help lab window ;; esac; \
      exec bash scripts/run-gdunit.sh window "$@"
