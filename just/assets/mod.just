set shell := ["bash", "-eu", "-c"]
set positional-arguments
set working-directory := "../.."
set no-exit-message

[default]
[private]
default:
    @exec just help assets

[doc("从本地资产仓按当前锁恢复原件。")]
[metadata("option", "--dry-run", "验证交付及本地路径，只显示将写入的原件。")]
[metadata("example", "GODOT_ASSETS_DIR=/path/to/art just assets sync")]
sync *ARGS:
    @case "${1:-}" in -h|--help) exec just help assets sync ;; esac; \
      exec python3 -B scripts/assets.py sync "$@"

[doc("校验当前 worktree 中锁定原件的字节。")]
verify *ARGS:
    @case "${1:-}" in -h|--help) exec just help assets verify ;; esac; \
      exec python3 -B scripts/assets.py verify "$@"

[doc("校验已锁定的原件，再运行工程的 Godot 导入。")]
import *ARGS:
    @case "${1:-}" in -h|--help) exec just help assets import ;; esac; \
      exec python3 -B scripts/assets.py import "$@"

[doc("从本地资产仓验证候选交付并切换原件和资产锁。")]
[metadata("usage", "<LOCK>")]
[metadata("argument", "<LOCK>", "候选资产锁 JSON 文件。")]
[metadata("option", "--dry-run", "验证交付及本地路径，只显示切换计划。")]
[metadata("example", "just assets checkout /path/to/candidate.json --dry-run")]
checkout *ARGS:
    @case "${1:-}" in -h|--help) exec just help assets checkout ;; esac; \
      exec python3 -B scripts/assets.py checkout "$@"

[private]
alias upgrade := checkout
